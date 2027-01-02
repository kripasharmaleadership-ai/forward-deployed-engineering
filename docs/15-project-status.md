# Project status — update after every milestone

Last update: 2 January 2027.
Current state: M0 TO M4 AND M6 BUILT AND TESTED LOCALLY, IN MOCK MODE. M7 REHEARSED LOCALLY, WITH CHECKS STILL OPEN. M8 MATERIAL BUILT FOR CHAPTERS 10 TO 12. M8 IS NOT COMPLETE: NO TRIAL OR HANDOFF WITH PEOPLE.

## What exists

A Markdown instruction pack aligned to the approved book contents and the first two drafted chapters. Requirements, fictional fixtures, architecture, acceptance criteria and implementation milestones are specified. The pack's Markdown links and required file inventory were checked during preparation.

The Chapter 1 exercise is in `chapters/ch01`, with an issue form in `.github/ISSUE_TEMPLATE`. No reader has tried it yet. See the [author handoff](author-handoffs/ch01.md).

The Chapter 2 discovery exercise is in `chapters/ch02`. It has invented case notes, a timing log, templates, and a worked example. No reader has tried it yet. See the [author handoff](author-handoffs/ch02.md).

The Chapter 3 scoping exercise is in `chapters/ch03`. It has a charter, backlog, proposed policy decision, demonstration plan, and a paper demo in one HTML file. The demo has fixed, invented content and is not part of the application. No reader has tried the exercise yet. See the [author handoff](author-handoffs/ch03.md).

The Chapter 4 exercise is in `chapters/ch04`. It has a source contract, data checks, decisions, and the first runnable part of the project. No reader has tried it yet. See the [author handoff](author-handoffs/ch04.md).

The Chapter 5 exercise is in `chapters/ch05`. It has the Friday outcome, workflow checks, a comparison plan, and the evidence for M2 and M3. No reader has tried it yet. See the [author handoff](author-handoffs/ch05.md).

The Chapter 6 exercise is in `chapters/ch06`. It has an action brief, tool contracts, approval rules, an evaluation plan, and the evidence for M6. No reader has tried it yet. See the [author handoff](author-handoffs/ch06.md).

The Chapter 7 exercise is in `chapters/ch07`. It has an evaluation plan, a results report, a failure log, and materials for people to test the application. **No person has used those materials yet.** See the [author handoff](author-handoffs/ch07.md).

The Chapter 8 exercise is in `chapters/ch08`. It has a trust map, a permission matrix, a data register, a responsibility map, a decision log, security evidence, and a review record. **The review record is blank, because nobody has reviewed the project.** No reader has tried the exercise yet. See the [author handoff](author-handoffs/ch08.md).

The Chapter 9 exercise is in `chapters/ch09`. It has a release manifest, a deployment map, a checklist, a telemetry contract, a load test plan, measurements, a runbook, a rehearsal report, and recovery evidence. **Nobody except the builders has followed the runbook.** See the [author handoff](author-handoffs/ch09.md).

The Chapter 10 exercise is in `chapters/ch10`. It has an adoption experiment, a teaching guide, a friction log, a measurement dictionary, an outcome review, and three proposed changes. **The outcome review says NOT RUN, because nobody has taken part.** Invented examples are in separate files that say so. See the [author handoff](author-handoffs/ch10.md).

The Chapter 11 exercise is in `chapters/ch11`. It has a task sheet for a maintainer, a separate guide for the observer, a maintenance register, a reuse decision on paper, and a list of open risks. **Nobody has accepted the project, and no independent person has done the exercise.** See the [author handoff](author-handoffs/ch11.md).

The Chapter 12 exercise is in `chapters/ch12`. It has an evidence register, a case study with an empty part for the reader, interview practice, and a plan for the first 90 days. No reader has tried it yet. See the [author handoff](author-handoffs/ch12.md).

The code in `src/asteria` can import invented documents from a synthetic service, choose a policy version, and show the evidence and gaps for a request. An analyst can prepare, submit, and correct a packet, and a reviewer can return it or finish the review. This works in the browser and through an API on one computer. A fixed template writes the drafts.

An analyst can also prepare a follow-up for a gap, approve its exact text, and record it in a local queue. This is a simulation and sends nothing.

Nobody can review a packet that they submitted. The history names each follow-up and its version, and refused attempts are recorded without content.

Chapter 4 settled the partial-packet question: a reviewer accepts a packet with visible gaps after the analyst confirms them.

## What does not yet exist

No sign-in, AI model, agent, real message, connection to a real source, release tag, or hosted demo exists. The performance measurements describe one computer and invented work. No alert, regular backup, or support arrangement exists. The history of actions can be changed by anyone with database access. No independent reader has followed the setup. One fault is known and open: a normal import can say `checked` while the source is still broken. See [R1](../chapters/ch11/worked-example/open-risks-and-exit.md#r1-checked-can-hide-a-source-that-is-still-broken).

## Milestone ledger

| Milestone | Status | Evidence |
|---|---|---|
| M0 Foundation | DONE | Clean install from the lock file on Python 3.12 and 3.13; lint, type checks and tests pass |
| M1 Sources | DONE, except the container setup, which was NOT RUN | [Connector evidence](../chapters/ch04/worked-example/connector-evidence.md) |
| M2 Workflow | DONE | [Implementation evidence](../chapters/ch05/worked-example/implementation-evidence.md) |
| M3 Mock application | DONE | [Implementation evidence](../chapters/ch05/worked-example/implementation-evidence.md) |
| M4 Evaluation/boundaries | DONE for the mock. Held-out cases, human review, and an independent security review were NOT RUN | [Scorecard](../evaluations/reports/m4-second-run.md), [recommendation](../evaluations/reports/release-recommendation.md), [threat model](threat-model.md) |
| M5 Optional live adapter | NOT STARTED | Needs explicit live trial authorisation |
| M6 Simulated actions | DONE for the local simulation. No agent has been compared with it | [Action evidence](../chapters/ch06/worked-example/action-evidence.md), [scorecard](../evaluations/reports/m6-run.md) |
| M7 Operations rehearsal | PARTLY DONE. Containers, health, timing records, load, outages, rollback of source code, and restore were rehearsed with Podman on Windows. The [first GitHub Actions run](https://github.com/kripasharmaleadership-ai/forward-deployed-engineering/actions/runs/53167656921) passed on commit `1879120`, with Docker on Linux. NOT RUN: rollback between two images, macOS, a second person following the runbook | [Rehearsal report](../chapters/ch09/worked-example/rehearsal-report.md), [recovery evidence](../chapters/ch09/worked-example/recovery-evidence.md), [performance report](../chapters/ch09/worked-example/performance-report.md), [scorecard](../evaluations/reports/ch09-run.md) |
| M8 Adoption/handoff | PARTLY DONE. The material for Chapters 10 to 12 and the [checkpoint list](16-chapter-checkpoints.md) exist. NOT RUN: teaching, comparison, or trial with people; the maintainer exercise by another person. So "another operator can follow instructions" is not shown | [Outcome review, NOT RUN](../chapters/ch10/worked-example/outcome-review.md), [acceptance, NOT RUN](../chapters/ch11/worked-example/handoff-acceptance.md), [open risks](../chapters/ch11/worked-example/open-risks-and-exit.md), [evidence register](../chapters/ch12/worked-example/evidence-register.md) |

## Scenarios and acceptance criteria covered

| | Covered | Partly covered | Not started |
|---|---|---|---|
| Scenarios | SYN-001 to SYN-008, SYN-010 to SYN-015, SYN-017, SYN-018 | SYN-009 (text is shown safely, but no live model has read it) | SYN-016 |
| Criteria | AC01 to AC08, AC10 to AC12, AC14, AC15 | AC09 (same reason) | AC13 |
| Follow-up criteria | ACT01 to ACT09 | None | None |
| Access and history criteria | SEC01 to SEC07 | None | None |
| Operations criteria | OPS01 to OPS05 | None | None |

"Covered" means that a test in this repository passes. The [scorecard](../evaluations/reports/ch09-run.md) checks them together.

## Differences from the specification

- Source availability is stored for the whole service, not for each document.
- Requests have no version field, because the application never changes a request. A submission compares the evidence instead.
- Source text is stored as numbered passages. Each packet revision keeps its own copy, so there is no evidence-link table.
- A provider does not return gaps. They come only from the rules.
- The API differs in a few places. See [API and interface](06-api-and-ui.md#what-was-built-and-why-it-differs).
- A reviewed packet cannot be opened again, even if missing evidence arrives later. The requirements do not say what should happen. In the Chapter 6 draft, the operations manager and the reviewer choose a new, linked review cycle. It has a [decision record](decisions/0014-a-new-linked-review-cycle.md) but has not been built.
- A follow-up stores a code that identifies its evidence, not a full copy.

## Owner decisions

Repository: https://github.com/kripasharmaleadership-ai/forward-deployed-engineering (configured as `origin`).

Licence: MIT for all code, documentation and synthetic data in this repository. The book manuscript is not covered.

Decided on 31 December 2026: nobody reviews a packet that they submitted; the change that is saved first wins when access is removed; refused attempts are recorded without content. See decisions [0015](decisions/0015-another-person-reviews.md) to [0017](decisions/0017-record-refusals-without-content.md).

Not decided: the security reviewer; the owner and period for each copy of the data, including timing records and backups; the database log setting; who watches the service and answers; how much work may be lost and how long recovery may take; how old a check of the source may be; who maintains the project, and who is the backup; whether to create Git tags.

Deferred: live provider budget/model, hosted infrastructure and identity, external reporting contact. Local mock milestones can proceed without these.

## Defaults to preserve

Fictional evidence-preparation workflow; no claims/clinical decisions; Python/FastAPI/PostgreSQL; offline mock first; server-side permissions; source-backed claims; explicit partial packets; review history; controlled releases. See CLAUDE.md and detailed specs.

## Session log

**30 December 2026, M0 and M1.** Windows 11, Python 3.13.1 and 3.12, PostgreSQL 17.5. Commands and results are in the [connector evidence](../chapters/ch04/worked-example/connector-evidence.md). Design records 0001 to 0005 added. NOT RUN: `compose.yaml`, because no container engine was available; macOS and Linux. Next: M2, after Chapter 5 is drafted.

**31 December 2026, M2 and M3.** Windows 11, Python 3.13.1 and 3.12, PostgreSQL 17.5, Microsoft Edge. Migration 0002 added. FastAPI, Uvicorn, Jinja, python-multipart, and httpx added to the lock file. Design records 0006 to 0010 added. Commands and results are in the [implementation evidence](../chapters/ch05/worked-example/implementation-evidence.md). NOT RUN: `compose.yaml`, macOS, Linux, screen readers. Next: Chapter 6 needs M4 before M6.

**31 December 2026, M4.** Windows 11, Python 3.13.1, PostgreSQL 17.5. The first evaluation run failed 7 of 31 labelled examples while all 175 tests passed. The causes were corrected, and 201 tests now pass. Commands: `python evaluations/run.py --name m4-first-run` and `--name m4-second-run`. Design record 0011 added. NOT RUN: held-out cases, human rubric, independent security review, live model, containers, macOS, Linux. See the [author handoff](author-handoffs/m4.md). Next: M6, the simulated follow-up queue for Chapter 6.

**31 December 2026, M6.** Windows 11, Python 3.13.1 and 3.12.5, PostgreSQL 17.5, Microsoft Edge. Migration 0003 and a second invented analyst added, so existing databases need `asteria setup`. No new packages. 228 tests pass. Commands and results are in the [action evidence](../chapters/ch06/worked-example/action-evidence.md). Design records 0012 to 0014 added. NOT RUN: live model or agent, held-out cases, independent security review, containers, macOS, Linux, screen readers. See the [author handoff](author-handoffs/ch06.md). Next: the owner chooses between the linked review cycle (0014) and Chapter 7.

**31 December 2026, Chapter 7 evaluation.** Built on commit `303fef2`. Windows 11, Python 3.13.1 and 3.12.5, PostgreSQL 17.5. Twenty-five workflow cases added to the evaluation. In the first run, all 228 tests passed and three cases did not match: two application messages gave advice that did not help, and one case was wrong. All were corrected, and 230 tests now pass. Results are in the [results report](../chapters/ch07/worked-example/results-report.md). NOT RUN: tasks with people, comparison with work by hand, held-out cases, human rubric, independent review, live model. The Promptfoo integration in `docs/10` was not added, because no model is connected. See the [author handoff](author-handoffs/ch07.md). Next: people do the human tasks, and the owner answers four [open questions](../chapters/ch07/worked-example/evaluation-plan.md#questions-for-the-owner).

**31 December 2026, Chapter 8 boundaries.** Built on commit `bb503c1`. Windows 11, Python 3.13.1 and 3.12.5, PostgreSQL 17.5, Microsoft Edge. New tests were run before the code was changed: 9 of 16 failed. The causes were a gap in timing, a review of one's own packet, a history without follow-up IDs, and refusals that nobody recorded. All were corrected, and 251 tests now pass. Migration 0004 added, so existing databases need `asteria setup`. No new packages. Design records 0015 to 0017 added. One finding is open: PostgreSQL's own log can include a refused row. Results are in the [security evidence](../chapters/ch08/worked-example/security-evidence.md). NOT RUN: independent security review, held-out cases, tasks with people, live model, load, containers, macOS, Linux, screen readers. See the [author handoff](author-handoffs/ch08.md). Next: name a security reviewer, and prepare Chapter 9.

**1 January 2027, Chapter 9 operations rehearsal (M7).** Built on commit `8a3df74`. Windows 11, Python 3.13.1 and 3.12.5, PostgreSQL 17.5, Podman 5.8.5, k6 2.4.0, Microsoft Edge. The container setup ran for the first time. New packages: `opentelemetry-sdk` and `opentelemetry-semantic-conventions`. No migration. Before the code was changed, a database restart made 5 of 8 requests fail while `/health/ready` was green. It was corrected, and 274 tests now pass. Design records 0018 to 0021 added. The database log finding is still open. NOT RUN: GitHub Actions, Docker Engine, rollback between images, a second person following the runbook, independent security review, live model, macOS, Linux. See the [author handoff](author-handoffs/ch09.md). Next: commit and see the first GitHub Actions run, name owners for the open decisions, and prepare Chapter 10.

**2 January 2027, Chapter 10 adoption material (M8 started).** Built on commit `1879120`. Windows 11, Python 3.13.1 and 3.12.5, PostgreSQL 17.5. No change to the application, no migration, and no new packages. Added `evaluations/outcomes.py`, which counts a task sheet, and 20 tests for it. 294 tests pass on 3.13, and the new ones also on 3.12. The builders followed the four teaching tasks and found three things, for example that a reviewer cannot see that a draft exists. Three changes are [proposed](../chapters/ch10/worked-example/proposed-changes.md), and none is built. The first GitHub Actions run on `1879120` passed, so the Chapter 9 pages were corrected. NOT RUN: teaching, comparison, or trial with people, because there are no participants; macOS; screen readers. See the [author handoff](author-handoffs/ch10.md). Next: name the workflow owner, and run the Chapter 7 comparison with four people.

**2 January 2027, Chapters 11 and 12 (M8 material).** Built on commit `8f17949`. Windows 11, Python 3.13.1, PostgreSQL 17.5. No change to the application, no migration, and no new packages. A fresh copy of `8f17949` was installed and evaluated: PROCEED, 294 tests, see the [scorecard](../evaluations/reports/ch12-clone.md). GitHub Actions also passed for that commit. The builders tried three source failures for the maintainer exercise, and found [R1](../chapters/ch11/worked-example/open-risks-and-exit.md#r1-checked-can-hide-a-source-that-is-still-broken). It is not corrected. The Chapter 9 runbook now has the missing error code. NOT RUN: every exercise that needs another person, the purchasing cases, the small change P2, rollback between images, macOS. Reason: no participants, and no agreed scope for a change. See the handoffs for [Chapter 11](author-handoffs/ch11.md) and [Chapter 12](author-handoffs/ch12.md). Next: one person who did not build the application does the maintainer exercise.

## Session log template

Date; requested milestone; environment; files changed; actual commands/results; acceptance IDs checked; tests not run and why; decisions/ADRs; deviations; known defects; next step; author handoff path; commit ID if available.

## Book continuity

All twelve chapters are drafted in the authoring conversation. The newest corrections are in the handoffs for [Chapter 11](author-handoffs/ch11.md) and [Chapter 12](author-handoffs/ch12.md). Preserve chapter titles and the story's distinction between observations, hypotheses and demonstrated outcomes. Code generation does not authorise manuscript rewrites.
