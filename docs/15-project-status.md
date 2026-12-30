# Project status — update after every milestone

Last specification update: 30 December 2026.
Current state: M0 AND M1 BUILT AND TESTED LOCALLY; NO WEB APPLICATION YET.

## What exists

A Markdown instruction pack aligned to the approved book contents and the first two drafted chapters. Requirements, fictional fixtures, architecture, acceptance criteria and implementation milestones are specified. The pack's Markdown links and required file inventory were checked during preparation.

The Chapter 1 exercise is in `chapters/ch01`, with an issue form in `.github/ISSUE_TEMPLATE`. No reader has tried it yet. See the [author handoff](author-handoffs/ch01.md).

The Chapter 2 discovery exercise is in `chapters/ch02`. It has invented case notes, a timing log, templates, and a worked example. No reader has tried it yet. See the [author handoff](author-handoffs/ch02.md).

The Chapter 3 scoping exercise is in `chapters/ch03`. It has a charter, backlog, proposed policy decision, demonstration plan, and a paper demo in one HTML file. The demo has fixed, invented content and is not part of the application. No reader has tried the exercise yet. See the [author handoff](author-handoffs/ch03.md).

The Chapter 4 exercise is in `chapters/ch04`. It has a source contract, data checks, decisions, and the first runnable part of the project. No reader has tried it yet. See the [author handoff](author-handoffs/ch04.md).

The code in `src/asteria` can create the database, import invented documents from a synthetic service, choose a policy version, and show the evidence and gaps for a request. It is used from the command line.

Chapter 4 settled the partial-packet question: a reviewer accepts a packet with visible gaps after the analyst confirms them.

## What does not yet exist

No API, web page, packet, review step, export, audit log, sign-in, AI provider, connection to a real source, release tag, hosted demo or performance measurement exists. No independent reader has followed the setup.

## Milestone ledger

| Milestone | Status | Evidence |
|---|---|---|
| M0 Foundation | DONE | Clean install from the lock file on Python 3.12 and 3.13; lint, type checks and tests pass |
| M1 Sources | DONE, except the container setup, which was NOT RUN | [Connector evidence](../chapters/ch04/worked-example/connector-evidence.md) |
| M2 Workflow | NOT STARTED | None |
| M3 Mock application | NOT STARTED | None |
| M4 Evaluation/boundaries | NOT STARTED | None |
| M5 Optional live adapter | NOT STARTED | Needs explicit live trial authorisation |
| M6 Simulated actions | NOT STARTED | None |
| M7 Operations rehearsal | NOT STARTED | None |
| M8 Adoption/handoff | NOT STARTED | None |

## Scenarios covered by M1

| Covered | Partly covered | Not started |
|---|---|---|
| SYN-001 to SYN-005, SYN-007, SYN-017 | SYN-006 and SYN-008 (no drafts or exports yet), SYN-015 (no packets yet) | SYN-009 to SYN-014, SYN-016, SYN-018 |

No acceptance criterion (AC01 to AC15) is complete, because each one needs a packet, an API, or a screen.

## Differences from the specification

- FastAPI is not installed yet. It will be added with the API in M2.
- Source availability is stored for the whole service, not for each document.
- The version field on requests will be added in M2, when requests can change.
- Source text is stored as numbered passages. There is no separate evidence-link table until packets exist.

## Owner decisions

Repository: https://github.com/kripasharmaleadership-ai/forward-deployed-engineering (configured as `origin`).

Licence: MIT for all code, documentation and synthetic data in this repository. The book manuscript is not covered.

Deferred: live provider budget/model, hosted infrastructure and identity, external reporting contact. Local mock milestones can proceed without these.

## Defaults to preserve

Fictional evidence-preparation workflow; no claims/clinical decisions; Python/FastAPI/PostgreSQL; offline mock first; server-side permissions; source-backed claims; explicit partial packets; review history; controlled releases. See CLAUDE.md and detailed specs.

## Session log

**30 December 2026, M0 and M1.** Windows 11, Python 3.13.1 and 3.12, PostgreSQL 17.5. Commands and results are in the [connector evidence](../chapters/ch04/worked-example/connector-evidence.md). Design records 0001 to 0005 added. NOT RUN: `compose.yaml`, because no container engine was available; macOS and Linux. Next: M2, after Chapter 5 is drafted.

## Session log template

Date; requested milestone; environment; files changed; actual commands/results; acceptance IDs checked; tests not run and why; decisions/ADRs; deviations; known defects; next step; author handoff path; commit ID if available.

## Book continuity

Chapters 1 to 4 are drafted in the authoring conversation. Chapters 5–12 will be written later against verified implementation evidence. Preserve chapter titles and the story's distinction between observations, hypotheses and demonstrated outcomes. Code generation does not authorise manuscript rewrites.
