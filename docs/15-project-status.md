# Project status — update after every milestone

Last specification update: 30 December 2026.
Current state: SPECIFICATION READY; APPLICATION NOT IMPLEMENTED.

## What exists

A Markdown instruction pack aligned to the approved book contents and the first two drafted chapters. Requirements, fictional fixtures, architecture, acceptance criteria and implementation milestones are specified. The pack's Markdown links and required file inventory were checked during preparation.

The Chapter 1 exercise is in `chapters/ch01`, with an issue form in `.github/ISSUE_TEMPLATE`. No reader has tried it yet. See the [author handoff](author-handoffs/ch01.md).

The Chapter 2 discovery exercise is in `chapters/ch02`. It has invented case notes, a timing log, templates, and a worked example. No reader has tried it yet. See the [author handoff](author-handoffs/ch02.md).

The Chapter 3 scoping exercise is in `chapters/ch03`. It has a charter, backlog, proposed policy decision, demonstration plan, and a paper demo in one HTML file. The demo has fixed, invented content and is not part of the application. No reader has tried the exercise yet. See the [author handoff](author-handoffs/ch03.md).

Open story question: nobody has agreed yet that a reviewer accepts a packet with a visible gap. The requirements already allow it. Settle this before M2.

The specification now covers excluded records and request matching (AC15, SYN-017 and SYN-018), based on Chapters 1 and 2. This is not implemented.

## What does not yet exist

No application source, tested dependency lock, seeded database, passing application tests, live provider integration, release tag, hosted demo or measured performance is supplied by this pack.

## Milestone ledger

| Milestone | Status | Evidence |
|---|---|---|
| M0 Foundation | NOT STARTED | None |
| M1 Sources | NOT STARTED | None |
| M2 Workflow | NOT STARTED | None |
| M3 Mock application | NOT STARTED | None |
| M4 Evaluation/boundaries | NOT STARTED | None |
| M5 Optional live adapter | NOT STARTED | Needs explicit live trial authorisation |
| M6 Simulated actions | NOT STARTED | None |
| M7 Operations rehearsal | NOT STARTED | None |
| M8 Adoption/handoff | NOT STARTED | None |

## Owner decisions

Repository: https://github.com/kripasharmaleadership-ai/forward-deployed-engineering (configured as `origin`).

Licence: MIT for all code, documentation and synthetic data in this repository. The book manuscript is not covered.

Deferred: live provider budget/model, hosted infrastructure and identity, external reporting contact. Local mock milestones can proceed without these.

## Defaults to preserve

Fictional evidence-preparation workflow; no claims/clinical decisions; Python/FastAPI/PostgreSQL; offline mock first; server-side permissions; source-backed claims; explicit partial packets; review history; controlled releases. See CLAUDE.md and detailed specs.

## Session log template

Date; requested milestone; environment; files changed; actual commands/results; acceptance IDs checked; tests not run and why; decisions/ADRs; deviations; known defects; next step; author handoff path; commit ID if available.

## Book continuity

Chapters 1 and 2 are drafted in the authoring conversation. Chapters 3–12 will be written later against verified implementation evidence. Preserve chapter titles and the story's distinction between observations, hypotheses and demonstrated outcomes. Code generation does not authorise manuscript rewrites.
