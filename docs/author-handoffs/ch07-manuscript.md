# Chapter 7 manuscript handoff

Chapter: A Good Demo Is Not Enough — Prove the System Works.
Date: 31 December 2026.

## What the manuscript does

Preserves all six approved numbered section headings. Uses the cancelled-follow-up message as the opening rather than inventing an observed outdated-policy incident. Nina and Arjun's dialogue is fictional; software findings are attributed to the repository reports. The authoring review did not independently run the tests.

Explains correctness, usability, and value; development versus held-out cases; layer and journey checks; code, human, and model graders; calibration; repeated trials; severity, latency, cost; failure investigation; and a scoped release recommendation.

Official references: OpenAI evaluation best practices, Anthropic agent evaluation guidance, Microsoft Azure workload testing, AWS human-evaluation instructions, Google rubric evaluation, Promptfoo introduction, and Langfuse evaluation overview. Guidance is attributed; none is described as an endorsement or mandatory shared standard. Promptfoo and Langfuse are future options, not implemented integrations.

## Repository evidence used

Read main on 31 December 2026: Chapter 7 README; docs/author-handoffs/ch07.md; worked-example evaluation plan, results report, failure analysis and comparison protocol; human-review worksheet; evaluations README and second scorecard; project status; M4 release recommendation.

Recorded first run: 228 passing tests, 22/25 workflow cases. Two misleading messages and one invalid evaluation input explain the mismatches. Second run: 230 tests, 25/25 workflow cases, 17/17 packet cases, 12/12 rejection cases. BAD-13 and BAD-14 remain semantic limits. No human sessions, value comparison, held-out cases, or live model run.

The reports identify base commit 303fef2 plus uncommitted changes at run time. Second-run code identifier: 56790d35e136bc27; cases identifier: af0b687b05291bc6. Do not label base commit alone as the final evaluated contents. Pin the matching committed snapshot for publication. The manuscript does not claim a release tag exists.

## Continuity

M4 and M6 local mock work precedes this chapter. Queue exists and sends nothing. No model or agent is used. Reviewed packets remain immutable. New linked review cycle is not built. Changed messages do not prove user comprehension.

Four owner questions remain: self-review after role change; meaning of service confirmation reference; acceptable usability/value outcomes; linked review cycle. The story does not invent answers.

## Next actions

- Agree session criteria before observing results.
- Run human tasks and comparison only with actual participants and invented records; keep results NOT RUN until completed.
- Seek independently prepared held-out cases; the existing form covers packet content, not follow-up workflows.
- Preserve initial scorecards and provenance. Keep known limits beside green gate results.
- Before broader use, address identity, access, specialist review, and environment limitations in Chapter 8 onward.
- Earlier Chapter 5 and Chapter 6 status corrections remain separate editorial work; this turn did not modify those manuscripts.

No repository files were changed during manuscript creation. This handoff does not authorise publication, deployment, external messaging, or live-model use.
