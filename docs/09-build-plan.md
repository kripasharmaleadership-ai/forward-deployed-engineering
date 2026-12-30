# Build plan — one reviewable milestone at a time

See [project status](15-project-status.md) for what is already built. Claude Code should build, test, and report each milestone. The initial START_HERE prompt authorises M0–M1; later prompts advance the work. This gives the author useful checkpoints rather than one opaque code dump.

| Milestone | Build | Completion evidence |
|---|---|---|
| M0 — Foundation | Inspect environment; create package layout, lockfile, safe config, lint/type/test tooling, README commands, ADRs; preserve pack | Fresh environment can install pinned dependencies; tests collect; no secrets tracked |
| M1 — Sources | PostgreSQL migrations, synthetic seeds, entities, deterministic policy selector, source connector; docs-only Ch1–3 artefacts | Seed twice without duplicates; boundary/missing/conflict cases pass; source hashes stable |
| M2 — Workflow | Auth-scoped service/API, packet/revision lifecycle, gap rules, review return, audit, concurrency/idempotency | AC02–04, AC07–08, AC10–11, AC15 verified against real test DB |
| M3 — Useful mock app | Deterministic provider, validation, accessible UI, citations, export, errors | J1–J3 demonstrated end-to-end; mock mode has no provider calls; AC01,05–06,12,14 |
| M4 — Evaluation and boundaries | Full negative suite, held-out variant runner, scorecard, threat model, screenshot/diagram evidence | All hard gates pass; evidence files tied to actual commit/config; no fabricated semantic scores |
| M5 — Optional live adapter | Verified SDK/model config, budgets/timeouts, opt-in live runner, clear mode labels | Mock remains passing; live contract tests; live trial only if authorised; AC13 and SYN-016 failure fixture |
| M6 — Bounded action exercise | Local simulated queue, approval binding, expiry, recheck, repeat prevention | No external messages; duplicate and modified-approval tests pass |
| M7 — Operation rehearsal | Container/compose, CI, health, OpenTelemetry, load script, injected outage, rollback and restore exercise | Clean local deployment works; recovery and percentile report reproduce; no hosted-production claim |
| M8 — Adoption and handoff | Synthetic event definitions, outcome report, maintainer exercise, chapter docs, portfolio, release checklist | Another operator can follow instructions; remaining approvals explicit; chapter evidence map complete |

## Per-milestone working loop

1. Read the milestone, related specs, and current status. Inspect existing implementation.
2. Record a short implementation plan and relevant risks/unknowns.
3. Implement the smallest complete increment.
4. Run meaningful positive and negative tests. Use independent expected values from the fixture specification.
5. Update actual commands, decision records, docs, and status.
6. Report changed files, observed results, unresolved issues and next step. Stop at the requested milestone boundary.

A blocked optional live integration must not prevent completing mock-mode operations and handoff. Never install a cloud dependency just to satisfy an optional toolkit mention.

## Required author artefacts

At M1: discovery brief, role map, source manifest, charter draft with explicit teaching assumptions.
At M3: runnable walkthrough and screenshots from the actual app.
At M4: evaluated failures and release recommendation.
At M7: deployment and incident runbook with actual timings labelled test-environment measurements.
At M8: chapter checkpoint manifest and maintainer handoff.

## Definition of done

A milestone is done only when its criteria have recorded evidence, reader commands match the implementation, no new unauthorised side effects exist, and limitations are stated. If a test cannot run, mark the affected criterion unverified. Passing static checks alone does not prove end-to-end operation.
