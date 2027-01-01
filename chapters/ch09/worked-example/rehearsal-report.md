# Rehearsal report

*The failures were caused on purpose, with invented data. The times and results are real. No user was affected, and nothing here happened in production.*

- **Release:** 0.4.0, in Podman on Windows 11. See the [manifest](release-manifest.md)
- **Date:** 1 January 2027. All times are in UTC
- **People:** the builders did every job. Nobody else took part
- **The task:** Nina wants to prepare a packet, and to know if her earlier work is still there

## Timeline: the source stops

| Time | What happened | Seen in |
|---|---|---|
| 16:08:07 | Known state: documents checked, one draft with a note, one submitted packet, one follow-up | `status`, `compare.py` |
| 16:08:14 | We start an import, and the source does not respond | `sync --simulate outage` |
| 16:08:18 | The import has stopped after three attempts, in 1.1 seconds. `status` says `NOT CHECKED` | Trace `5dce109c...`, four steps |
| | `/health/ready` is still green. The journey fails at "the documents were checked" | |
| | 18 of 19 tables are unchanged. Only the state of the import is different | `compare.py` |
| 16:08:29 | We import again, without the simulation | `sync` |
| 16:08:35 | `status` says `checked`, and the journey passes | |

The time between the steps includes our own commands, so it does not measure how fast a person would notice.

![REQ-104 during the outage. The page says that the last check did not finish](screens/source-not-checked.png)

## Timeline: the source is too slow

We asked a source that answers after 30 seconds. Each of three attempts stopped after 2.0 seconds, and the import ended after 7.2 seconds with `SOURCE_TIMEOUT`. Nothing was stored. The simulation `outage` could not show this, because it fails at once.

## Timeline: the database stops

| Time | What happened |
|---|---|
| 16:09:04 | The database is stopped. `/health/live` is green and `/health/ready` is red |
| | A page says "The database did not answer", and to check what was saved |
| About 32 seconds later | The container is marked "unhealthy". Nothing warned anyone |
| 16:09:38 | The database is started, and it answers two seconds later |
| 16:09:46 | The journey has passed. The work is unchanged, and the application was not restarted |

![The message while the database is stopped](screens/database-stopped.png)

## Before, during, and after the source outage

| | Before | During | After |
|---|---|---|---|
| Documents | Checked at 16:03 | Not checked. Last complete check at 16:03 | Checked at 16:08 |
| REQ-103 draft and note | Saved | Saved | Saved |
| Follow-up | One | One | One |
| Team B | Refused | Refused | Refused |

## The green light was wrong

This is the most useful thing that we found, and it was in our own code.

Before we changed anything, we restarted the database under the Chapter 8 version. Then we sent eight requests. **Five failed. At the same time, `/health/ready` was green.**

The application keeps connections open so that it can use them again. The restart had closed them, but the application did not know. Each request that picked an old connection failed. The health check picked a new one.

It was hard to notice for three reasons. All 251 tests passed, because no test restarted the database. The check was correct, but it answered a smaller question. And the message said "Something went wrong. Try again", which is bad advice for a person who was saving.

We wrote a test first, and it failed. Now each connection is tested before it is used, and the message tells people to look before they repeat. See [decision 0021](../../../docs/decisions/0021-a-database-stop-is-not-an-unknown-error.md).

## Other surprises

| What we saw | What we did |
|---|---|
| A new release was "healthy" when it had no documents at all | The journey check is part of the release |
| Our first journey check expected the wrong name for the 2025 policy, so it failed when the application was right | We corrected the check. An alarm can be wrong too |
| During the outage we could submit REQ-103. Its gaps were already known, and do not depend on the source | It follows [decision 0007](../../../docs/decisions/0007-confirmed-gaps-belong-to-the-evidence.md). The owner should confirm that this is wanted |
| The first backup made no file | See [recovery evidence](recovery-evidence.md) |
| Our new tests missed two of 13 rules that we broke on purpose | We added the two checks, and now all 13 are noticed |

## Improvements

| Improvement | Owner | Done when | State |
|---|---|---|---|
| A database restart costs nobody a request | Builders | A test closes the connections, and the next request works | **Done.** OPS02 |
| Separate the documents from the database in the status | Builders | `asteria status` shows both | **Done.** OPS03 |
| Someone is told when the documents are not checked | **Not named** | A person receives a message, and a rehearsal shows it | Open |
| Someone else follows the runbook | **Not named** | They finish without help | Open. Chapter 11 |
| Decide about the database log | Database administrator, **not named** | See the [telemetry contract](telemetry-contract.md#the-database-log) | Open |
