# Chapter 9 author and implementation handoff

**Chapter:** The First Production Incident — Deploy, Observe, and Recover  
**Date:** 1 January 2027  
**Reviewed baseline:** `8a3df742bf41411598488cb9b74d3f159113477f`  
**Purpose:** Build and report the local M7 operations rehearsal that will supply evidence for the manuscript. This brief is not a report of completed M7 work.

## Read and preserve

Read repository instructions, the current HEAD, `docs/02-chapter-map.md`, `docs/09-build-plan.md`, `docs/11-deployment-and-operations.md`, `docs/15-project-status.md`, and the Chapter 8 handoff and evidence. Preserve unrelated changes. Maintain one application and the existing workflow.

Keep the six approved sections:

1. 9.1 Choose deployment around customer constraints
2. 9.2 Version dependencies and control rollout and rollback
3. 9.3 Design timeouts, fallback, retries, and recovery
4. 9.4 Observe execution while protecting sensitive data
5. 9.5 Measure p95 and p99 latency, capacity, and task cost
6. 9.6 Communicate, recover, and learn from an incident

The manuscript’s conversations are fictional teaching scenes. Its arithmetic example is invented: 960 one-second requests, 30 four-second requests, and 10 twelve-second requests give mean 1.2 seconds, nearest-rank p95 1 second and p99 4 seconds. Never copy these numbers into an observed-results report.

## Baseline verified by source inspection

- M7 is NOT STARTED. No hosted application, real sign-in, live model, external message, performance measurement, or release tag is reported.
- Chapter 8 reports 251 passing tests, 19 boundary tests and 27 matching workflow cases. Tests ran on base `bb503c1` with then-uncommitted changes; code identifier `7120d895e7dadd7c`, cases identifier `769b7b6a1a06c2bf`. The author did not rerun them.
- `compose.yaml` defines PostgreSQL only and its use is unverified. It is not an application-container deployment.
- `Settings.database_url` accepts only local database hosts. An app container cannot simply use service name `db` without an explicit configuration design. Preserve the no-shared-hosting boundary while solving local container connectivity.
- `/health/live` returns process responsiveness. `/health/ready` queries packet, queue and refusal tables; it does not check successful source import or task completion.
- `trace.py` supplies a request identifier, exposed through `X-Trace-Id`. It is not yet a complete timed OpenTelemetry trace.
- Source import already supports `outage`, `short-outage`, repeated pages and other simulations. It preserves completed pages and progress together. Availability state is service-wide.
- Import retries apply only to `SourceUnavailableError`; defaults are three attempts and at most five seconds of accumulated retry waits. This does not cap the duration inside `fetch_page` or establish a network timeout.
- Follow-up recovery must retain existing approval, current-access, expiry and duplicate-prevention rules. Decision 0016 uses local access-row locks; do not widen its claim to remote identity or delivery.
- Database-log content exposure remains OPEN. A temporary lower-verbosity experiment is not a deployed fix. Independent review remains absent.

## Scope

Implement the smallest complete local M7 rehearsal with invented data. Do not connect a live model, expose a server publicly, provision cloud infrastructure, send messages, or introduce real records. No model API key is needed.

Keep localhost exposure controls. A container-internal bind may differ from a host bind; explicitly test what is reachable from the host and preserve restrictions on host-published ports. Do not blanket-disable validation merely to make Compose start.

Use the existing platform where possible. Add and lock dependencies only for a concrete need. Inspect existing CI before changing it. Record any unrun environment honestly.

## Proposed artifacts

Create `chapters/ch09/README.md` plus blank templates and worked examples for:

- `release-manifest.md`: exact code, dependencies, runtime, database, migration, fixtures, mock configuration, built artifact identifier and evaluation evidence. No secret values.
- `deployment-map.md`: runtime processes, network paths, storage, identity shortcut, diagnostics and owners. Mark existing versus newly demonstrated parts.
- `release-checklist.md`: prerequisites, installation, migration, positive/negative smoke tests, stop conditions, rollback compatibility and release authority.
- `telemetry-contract.md`: signals, definitions, allowed attributes, excluded content, access, retention and exporter-failure behaviour.
- `load-test-plan.md`: local target, bounded rate/duration, workload mix, warm-up, fixtures, hardware, measurement boundaries, percentile method, thresholds and stop conditions.
- `performance-report.md`: actual sample counts, offered and completed work, dropped work, errors, latency distribution, repeated-run variation and limitations. Separate ordinary and injected-delay runs.
- `incident-runbook.md`: source outage first, with separate database, failed-migration and invalid-draft conditions; symptom, impact, owner, diagnosis, safe action, recovery checks and escalation.
- `rehearsal-report.md`: timeline, expected/observed results, state before/after, traces, screenshots, failed checks, fixes and evidence links.
- `recovery-evidence.md`: application rollback compatibility and isolated restore results, or NOT RUN/BLOCKED with a reason.

Do not create a second competing status framework. Link these into the existing chapter evidence map, project status and build plan.

## Implementation and acceptance priorities

### 1. Reproducible local release

Package the application and database using the smallest supported design. Test clean setup and upgrade using disposable synthetic state. Preserve drafts, submitted revisions, queue items and relevant history. Review base-image pinning, non-root application execution, persistent volume behaviour, secret handling and migration ordering.

Record exact commands only after testing them. Do not call a successful image build a successful deployment. If Docker or a required platform is unavailable, finish useful native checks and mark container acceptance NOT RUN.

For CI, use narrow permissions and reviewed immutable dependency references. Do not grant deployment credentials to untrusted contributions. Record actual workflow run evidence separately from locally run commands.

### 2. Health and journey checks

Document what each check means and what a failed check should cause. Preserve existing routes unless a change is justified. Add a representative authorised journey and a denied counterpart. Verify source-freshness behaviour independently of database readiness. Do not make a shared dependency outage cause pointless restart loops.

### 3. Telemetry without content leakage

Add minimal timing spans and low-cardinality measurements using OpenTelemetry where justified. Keep request correlation separate from metric labels. Use route templates and bounded codes, not raw URLs, records, prompts, notes or user identifiers in metric dimensions.

Check actual export content using harmless markers. Include exception paths and database logs. Inspect instrumentation defaults. Document exporter failure and bounded buffering. Keep protected business history distinct from optional diagnostic telemetry.

The database administrator must choose the logging policy. Present alternatives and diagnostic trade-offs. Implement an agreed local setting only within the owner’s authorization. Keep the finding open until a repeatable marker test and configuration evidence support closure; do not claim a single setting covers every log path.

### 4. Bounded performance exercise

Use k6 or an explicitly justified equivalent against the local application only. State the rate/concurrency model and upper bounds before running. Do not aim for uncontrolled exhaustion. Use intended workflow operations, not only health checks. Validate results so fast refusals cannot masquerade as successful work.

Report failures and timeouts, offered/completed/dropped work, warm-up policy, sample size and the percentile method. Do not average percentile summaries. Avoid a p99 conclusion from a handful of requests. A delayed mock illustrates timeout/tail behaviour; it is not a provider benchmark.

No customer SLO, support hours, capacity promise or live-model budget has been agreed. Label temporary exercise criteria as such. Report model API charges as absent in mock mode, not total service cost as zero.

### 5. Failure, rollback and recovery

Start with a known successful import and saved work. Exercise `asteria sync --simulate outage`; inspect source status, warnings and preserved state. Recover with normal `asteria sync`; verify the intended versions and journey. Capture actual results, including failures, rather than imposing the manuscript’s hoped-for outcome.

Test delayed execution separately. Existing synthetic failures are immediate exceptions; they do not prove actual deadline enforcement. Evaluate per-attempt limits, end-to-end deadline and what happens to work after a caller stops waiting. Avoid retries at multiple layers multiplying work.

Rehearse a compatible application rollback in an isolated environment. If compatibility is not demonstrated, report it as blocked and explain forward repair versus restore. Migration 0004 upgrade evidence is not downgrade evidence.

Perform any backup/restore exercise into a separate database with synthetic data. Verify content, workflow state, histories and permission behaviour. Record actual recovery duration only for that environment. Do not overwrite the sole practice database or call reset a recovery strategy. Chapter 11 will reuse this evidence for a second-maintainer exercise.

## Owner decisions and unresolved limits

Carry forward the database-log decision, telemetry/refusal retention, monitoring ownership, independent security reviewer and residual-risk authority. Keep draft/note-contributor review eligibility, service-confirmation meaning, usability/value targets and linked review cycle separate; M7 does not silently settle them.

Before any external deployment, obtain the target platform/account/region, budget, real identity, network/TLS rules, secret storage, retention, backup destination and support ownership. This brief authorises no external deployment or release publication.

## Return to the author

Create `docs/author-handoffs/ch09.md` with:

- Exact code and fixture identities, including uncommitted-state identifiers if necessary; only real existing tags.
- What works, what is mocked, what is proposed and what remains absent.
- Exact commands, environment, results, timing methodology and failed evidence.
- Section-by-section manuscript corrections tied to files and tests.
- One actual local learning incident, without invented user quotations or production impact.
- Open decisions, unrun checks and a bounded recommendation for the next milestone.

Do not change the approved index or write the manuscript. Do not report M7 complete when an acceptance criterion is unverified. Passing tests do not establish production approval, independent review, customer value or regulatory compliance.
