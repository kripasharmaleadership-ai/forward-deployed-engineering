# Connector evidence: the project's own run

*The records are invented, but these results are real. They come from running the code in this repository.*

- **Date:** 30 December 2026
- **Code version:** the first version of the connector, before it was committed. It was built on commit `f6d1b2f`
- **Computer:** Windows 11, Python 3.13.1, PostgreSQL 17.5

The commands ran in a clean copy of the project, following the [setup steps](../README.md#set-it-up) with an existing PostgreSQL server.

| Check | Command | Expected | What happened | Result |
|---|---|---|---|---|
| Import | `asteria sync` | Every document stored once | 4 pages, 20 added | PASS |
| Follow one record | `asteria evidence REQ-104 --as nina` | POL-EVID v1. REC-403 left out. No gap | As expected | PASS |
| Wrong and unknown requests | `asteria evidence REQ-103 --as nina` | REC-302 and REC-501 left out. The date stays unknown | As expected | PASS |
| Repeated pages | `asteria sync --simulate repeated-page --from-start` | No copies | 8 pages, 0 added, 40 already stored | PASS |
| Outage | `asteria sync --simulate outage` | Limited retries, then a clear error | `SOURCE_UNAVAILABLE`. Stored evidence was safe | PASS |
| Outage with an empty database | `asteria evidence REQ-104 --as nina` | "Not checked", not "missing" | Three gaps marked `NOT_CHECKED` | PASS |
| Refused access | `asteria sync --simulate denied` | No retry | `SOURCE_DENIED` | PASS |
| Missing field | `asteria sync --simulate missing-field --from-start` | Page refused, and the field named | `SOURCE_RESPONSE_INVALID` | PASS |
| Changed content, same version | `asteria sync --simulate changed-content --from-start` | Import stops and keeps the first copy | `SOURCE_CONTENT_CONFLICT` | PASS |
| New version | `asteria sync --simulate new-version`, then `asteria passage REC-402 1 p2 --request REQ-104 --as nina` | Old text kept, with a note | "version 2 exists. This older text was kept" | PASS |
| Request from another team | `asteria evidence REQ-201 --as nina` | Same answer as a request that does not exist | `NOT_FOUND` for both | PASS |
| All automatic checks | `pytest` | All pass | 93 passed | PASS |
| Database in a container | `docker compose up -d --wait` | Database starts | No container engine was available | **NOT RUN** |
| macOS and Linux setup | Setup steps | Same results | No such computer was available | **NOT RUN** |

The tests also passed on Python 3.12.

## Do the tests notice a mistake?

We broke one rule at a time in a separate copy. Each time, at least one test failed.

| Rule we broke | Tests that failed |
|---|---|
| Removed the team check on documents | 2 |
| Used the received date to choose a policy | 9 |
| Ignored changed content | 1 |
| Reported an outage as a missing record | 2 |
| Used a record with an unknown request | 3 |

## What this proves

With invented data, the code follows one record from the synthetic service to a named passage. It handles the situations in the table as expected.

## What this does not prove

- That Asteria's document service uses these fields, or will allow access
- That `request_id` is correct at the source. The code trusts it
- That a deleted document would be noticed
- How the import behaves with many documents or many users
- Anything about an AI model, because none is used
