# Approved chapter map and companion checkpoints

Source of titles: approved opening pages and contents Word document, read on 30 December 2026. These titles supersede earlier discussion outlines. Section details remain in the manuscript; this file maps practical outputs, not a replacement index.

| Chapter | Exact chapter title and subtitle | Companion output | Proposed tag after verification |
|---|---|---|---|
| 1 | Your First Day — What an FDE Really Does | Role map, boundaries, workspace introduction | book-v1-ch01 |
| 2 | Before You Build — Find the Problem Worth Solving | Discovery brief, current workflow, evidence note, three journeys | book-v1-ch02 |
| 3 | Make a Promise You Can Keep — Scope the First Release | Charter, acceptance criteria, backlog, architecture decisions | book-v1-ch03 |
| 4 | The Data Is Not Ready — Work with Enterprise Reality | Synthetic source connector, version and access checks | book-v1-ch04 |
| 5 | The First Useful Version — Build the Whole Workflow | Runnable UI/API, mock generation, citations, actionable failures | book-v1-ch05 |
| 6 | When AI Can Act — Set Limits on Agents | Optional bounded action simulation, approval and duplicate prevention | book-v1-ch06 |
| 7 | A Good Demo Is Not Enough — Prove the System Works | Evaluation fixtures, runner, scorecard, release recommendation | book-v1-ch07 |
| 8 | Trust Has Boundaries — Security, Compliance, and Human Control | Permission tests, threat model, review evidence | book-v1-ch08 |
| 9 | The First Production Incident — Deploy, Observe, and Recover | Local release rehearsal, traces, load tests, recovery runbook | book-v1-ch09 |
| 10 | Nobody Uses It — Turn Delivery into Adoption | Invented task sheet with an eligible-use denominator, teaching guide, friction log, outcome review | book-v1-ch10 |
| 11 | Leave Without Leaving a Dependency — Handoff and Reuse | Maintainer rehearsal, backup/restore, regression and ownership records | book-v1-ch11 |
| 12 | Your Next Engagement — Demonstrate Your Readiness | Truthful portfolio guide and first-engagement plan | book-v1-ch12 |

Tags above are proposed names, not existing releases. The [checkpoint list](16-chapter-checkpoints.md) has the commits. Create only after the matching code and docs are tested. Do not fabricate a historical sequence from a finished codebase. A docs-only checkpoint is appropriate for Chapters 1–3. Each tag must have prerequisites, actual setup commands, fixture version, expected output, known limits, and a commit identifier.

## Chapter 2 section alignment

2.1 Prepare for discovery and learn the domain.
2.2 Observe routine, difficult, and unfinished work.
2.3 Map users, sponsors, data owners, and operators.
2.4 Separate symptoms, causes, and missing authority.
2.5 Measure effort, waiting, rework, and consequences.
2.6 Write the problem statement and critical user journeys.

Its outputs are learning artefacts, not a validated customer baseline. The chapter's illustrative timings are not application benchmarks.

## Suggested chapter folders

Create chapters/ch01 through chapters/ch12. Each README should explain the learning goal, prerequisite checkpoint, files used, steps, expected output, failure exercise, and next checkpoint. Keep a single application; avoid twelve diverging copies. Generate a chapter-evidence table linking requirements, tests, diagrams, and release tags. Never mark a row tested merely because the file exists.
