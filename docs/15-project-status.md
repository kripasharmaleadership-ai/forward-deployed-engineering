# Project status — update after every milestone

Last specification update: 31 December 2026.
Current state: M0 TO M4 BUILT AND TESTED LOCALLY, IN MOCK MODE.

## What exists

A Markdown instruction pack aligned to the approved book contents and the first two drafted chapters. Requirements, fictional fixtures, architecture, acceptance criteria and implementation milestones are specified. The pack's Markdown links and required file inventory were checked during preparation.

The Chapter 1 exercise is in `chapters/ch01`, with an issue form in `.github/ISSUE_TEMPLATE`. No reader has tried it yet. See the [author handoff](author-handoffs/ch01.md).

The Chapter 2 discovery exercise is in `chapters/ch02`. It has invented case notes, a timing log, templates, and a worked example. No reader has tried it yet. See the [author handoff](author-handoffs/ch02.md).

The Chapter 3 scoping exercise is in `chapters/ch03`. It has a charter, backlog, proposed policy decision, demonstration plan, and a paper demo in one HTML file. The demo has fixed, invented content and is not part of the application. No reader has tried the exercise yet. See the [author handoff](author-handoffs/ch03.md).

The Chapter 4 exercise is in `chapters/ch04`. It has a source contract, data checks, decisions, and the first runnable part of the project. No reader has tried it yet. See the [author handoff](author-handoffs/ch04.md).

The Chapter 5 exercise is in `chapters/ch05`. It has the Friday outcome, workflow checks, a comparison plan, and the evidence for M2 and M3. No reader has tried it yet. See the [author handoff](author-handoffs/ch05.md).

The code in `src/asteria` can import invented documents from a synthetic service, choose a policy version, and show the evidence and gaps for a request. An analyst can prepare, submit, and correct a packet, and a reviewer can return it or finish the review. This works in the browser and through an API on one computer. A fixed template writes the drafts.

Chapter 4 settled the partial-packet question: a reviewer accepts a packet with visible gaps after the analyst confirms them.

## What does not yet exist

No sign-in, AI model, connection to a real source, release tag, hosted demo or performance measurement exists. The history of actions can be changed by anyone with database access. No independent reader has followed the setup.

## Milestone ledger

| Milestone | Status | Evidence |
|---|---|---|
| M0 Foundation | DONE | Clean install from the lock file on Python 3.12 and 3.13; lint, type checks and tests pass |
| M1 Sources | DONE, except the container setup, which was NOT RUN | [Connector evidence](../chapters/ch04/worked-example/connector-evidence.md) |
| M2 Workflow | DONE | [Implementation evidence](../chapters/ch05/worked-example/implementation-evidence.md) |
| M3 Mock application | DONE | [Implementation evidence](../chapters/ch05/worked-example/implementation-evidence.md) |
| M4 Evaluation/boundaries | DONE for the mock. Held-out cases, human review, and an independent security review were NOT RUN | [Scorecard](../evaluations/reports/m4-second-run.md), [recommendation](../evaluations/reports/release-recommendation.md), [threat model](threat-model.md) |
| M5 Optional live adapter | NOT STARTED | Needs explicit live trial authorisation |
| M6 Simulated actions | NOT STARTED | None |
| M7 Operations rehearsal | NOT STARTED | None |
| M8 Adoption/handoff | NOT STARTED | None |

## Scenarios and acceptance criteria covered

| | Covered | Partly covered | Not started |
|---|---|---|---|
| Scenarios | SYN-001 to SYN-008, SYN-010 to SYN-015, SYN-017, SYN-018 | SYN-009 (text is shown safely, but no live model has read it) | SYN-016 |
| Criteria | AC01 to AC08, AC10 to AC12, AC14, AC15 | AC09 (same reason) | AC13 |

"Covered" means that a test in this repository passes. The [scorecard](../evaluations/reports/m4-second-run.md) checks them together.

## Differences from the specification

- Source availability is stored for the whole service, not for each document.
- Requests have no version field, because the application never changes a request. A submission compares the evidence instead.
- Source text is stored as numbered passages. Each packet revision keeps its own copy, so there is no evidence-link table.
- A provider does not return gaps. They come only from the rules.
- The API differs in a few places. See [API and interface](06-api-and-ui.md#what-was-built-and-why-it-differs).
- A reviewed packet cannot be opened again, even if missing evidence arrives later. The requirements do not say what should happen. In the Chapter 6 draft, the operations manager and the reviewer choose a new, linked review cycle. It has not been built.

## Owner decisions

Repository: https://github.com/kripasharmaleadership-ai/forward-deployed-engineering (configured as `origin`).

Licence: MIT for all code, documentation and synthetic data in this repository. The book manuscript is not covered.

Deferred: live provider budget/model, hosted infrastructure and identity, external reporting contact. Local mock milestones can proceed without these.

## Defaults to preserve

Fictional evidence-preparation workflow; no claims/clinical decisions; Python/FastAPI/PostgreSQL; offline mock first; server-side permissions; source-backed claims; explicit partial packets; review history; controlled releases. See CLAUDE.md and detailed specs.

## Session log

**30 December 2026, M0 and M1.** Windows 11, Python 3.13.1 and 3.12, PostgreSQL 17.5. Commands and results are in the [connector evidence](../chapters/ch04/worked-example/connector-evidence.md). Design records 0001 to 0005 added. NOT RUN: `compose.yaml`, because no container engine was available; macOS and Linux. Next: M2, after Chapter 5 is drafted.

**31 December 2026, M2 and M3.** Windows 11, Python 3.13.1 and 3.12, PostgreSQL 17.5, Microsoft Edge. Migration 0002 added. FastAPI, Uvicorn, Jinja, python-multipart, and httpx added to the lock file. Design records 0006 to 0010 added. Commands and results are in the [implementation evidence](../chapters/ch05/worked-example/implementation-evidence.md). NOT RUN: `compose.yaml`, macOS, Linux, screen readers. Next: Chapter 6 needs M4 before M6.

**31 December 2026, M4.** Windows 11, Python 3.13.1, PostgreSQL 17.5. The first evaluation run failed 7 of 31 labelled examples while all 175 tests passed. The causes were corrected, and 201 tests now pass. Commands: `python evaluations/run.py --name m4-first-run` and `--name m4-second-run`. Design record 0011 added. NOT RUN: held-out cases, human rubric, independent security review, live model, containers, macOS, Linux. See the [author handoff](author-handoffs/m4.md). Next: M6, the simulated follow-up queue for Chapter 6.

## Session log template

Date; requested milestone; environment; files changed; actual commands/results; acceptance IDs checked; tests not run and why; decisions/ADRs; deviations; known defects; next step; author handoff path; commit ID if available.

## Book continuity

Chapters 1 to 5 are drafted in the authoring conversation. Chapters 6–12 will be written later against verified implementation evidence. Preserve chapter titles and the story's distinction between observations, hypotheses and demonstrated outcomes. Code generation does not authorise manuscript rewrites.
