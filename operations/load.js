// A small, bounded load test for a practice copy of the application on this computer.
// It starts a fixed number of actions each second, whether or not earlier ones have finished.
//
// Settings: RATE (actions per second, at most 50), SECONDS (at most 120), BASE.

import http from 'k6/http';
import { Counter, Rate } from 'k6/metrics';

const BASE = __ENV.BASE || 'http://127.0.0.1:8000';
const RATE = Math.min(Number(__ENV.RATE || 20), 50);
const SECONDS = Math.min(Number(__ENV.SECONDS || 40), 120);
if (!/^http:\/\/(127\.0\.0\.1|localhost):\d+$/.test(BASE)) {
  throw new Error('This test may only be used on your own computer.');
}

const REQUESTS = ['REQ-101', 'REQ-102', 'REQ-103', 'REQ-104', 'REQ-105', 'REQ-106'];
const API = `${BASE}/api/v1`;
const useful = new Counter('useful_answers');
const conflicts = new Counter('conflicts');
const wrong = new Rate('wrong_answers');

// Refusals and conflicts are correct answers, so k6 must not count them as failed.
http.setResponseCallback(http.expectedStatuses(200, 201, 404, 409));

export const options = {
  scenarios: {
    warmup: {
      executor: 'constant-arrival-rate', rate: 5, timeUnit: '1s', duration: '5s',
      preAllocatedVUs: 10, maxVUs: 20, tags: { phase: 'warmup' },
    },
    main: {
      executor: 'constant-arrival-rate', rate: RATE, timeUnit: '1s', duration: `${SECONDS}s`,
      startTime: '6s', preAllocatedVUs: 50, maxVUs: 100, tags: { phase: 'main' },
    },
  },
  thresholds: {
    // Stop early if more than 1 in 20 answers is wrong. This is an exercise limit, not a promise.
    wrong_answers: [{ threshold: 'rate<0.05', abortOnFail: true, delayAbortEval: '5s' }],
    'dropped_iterations{phase:main}': ['count<1'],
  },
};

function ask(user, method, path, body, op) {
  const headers = {
    'X-Practice-User': user,
    'Content-Type': 'application/json',
    'Idempotency-Key': `load-${Date.now()}-${Math.random()}`,
  };
  return http.request(method, `${API}${path}`, body ? JSON.stringify(body) : null, {
    headers, timeout: '15s', tags: { op, name: op },
  });
}

// An answer counts only if it contains what the person needed.
function judge(ok) {
  wrong.add(!ok);
  if (ok) useful.add(1);
}

export function setup() {
  const packets = {};
  for (const id of REQUESTS) {
    ask('nina', 'POST', `/requests/${id}/drafts`, {}, 'setup');
    packets[id] = ask('nina', 'GET', `/requests/${id}`, null, 'setup').json('packet_id');
    if (!packets[id]) throw new Error('Start with an empty practice database, then run sync.');
  }
  return packets;
}

export default function (packets) {
  const id = REQUESTS[Math.floor(Math.random() * REQUESTS.length)];
  const packet = packets[id];
  const choice = Math.random();
  if (choice < 0.5) {
    const r = ask('nina', 'GET', `/requests/${id}`, null, 'open_request');
    judge(r.status === 200 && r.json('request_id') === id && r.json('source_checked') === true);
  } else if (choice < 0.75) {
    const r = ask('nina', 'GET', `/packets/${packet}/revisions/1`, null, 'open_packet');
    judge(r.status === 200 && r.json('packet_id') === packet);
  } else if (choice < 0.9) {
    const now = ask('nina', 'GET', `/packets/${packet}/revisions/1`, null, 'open_packet');
    if (now.status !== 200) return judge(false);
    const body = { expected_change: now.json('change') };
    const r = ask('nina', 'POST', `/requests/${id}/drafts`, body, 'prepare_draft');
    if (r.status === 409) {
      conflicts.add(1); // Someone else changed this packet first, and nothing was overwritten.
      return;
    }
    judge(r.status === 201 && r.json('packet_id') === packet);
  } else {
    const r = ask('analyst-b', 'GET', `/requests/${id}`, null, 'refused');
    judge(r.status === 404 && !r.body.includes('REC-'));
  }
}
