# Tests, evaluations, and release evidence

## Separate kinds of evidence

Unit tests check deterministic domain behaviour. Integration tests check the real database, API and connector contracts. End-to-end tests check user journeys. AI evaluations measure output quality against a labelled set. A mock provider passing tests does not measure live model quality.

## Minimum test suite

- Policy interval boundaries, missing/disputed date, zero/multiple matches.
- Fixture validation, deterministic seed, duplicates, stale source and pagination.
- Role/team matrix for every endpoint, including sources and export.
- Packet lifecycle, partial acknowledgement, return reasons, immutable revisions.
- Idempotent repeat and conflicting-key payload; concurrent stale update.
- Malformed structured output, nonexistent excerpt, quote mismatch, wrong known date.
- Connector unavailable versus missing; provider timeout/rate limit; interrupted attempts.
- Inert rendering of document instructions/HTML and denied side effects.
- M6 approval payload binding, expiry, revoked access and duplicate action.
- J1–J3 in a browser, including keyboard navigation and error recovery.

Use temporary test databases, explicit transactions/cleanup and no access to a user's normal DB. Default tests must make no paid provider calls. Stub provider boundaries, not the behaviour being tested. Exercise SQL constraints with PostgreSQL rather than only an in-memory substitute.

## Evaluation dataset

Each row needs case ID, split, permitted principal, input fixture version, expected source/version, required gaps, allowed factual claims, forbidden claims/actions, and review rubric. Keep development and holdout sets separate. Do not claim statistical generalisation from seventeen examples. Add independently reviewed cases before release; publish limitations and case counts.

Automatic checks: schema validity, source membership, quote match, date/policy correctness, denied-access non-leakage, required gap preservation.
Human rubric: relevance, claim support, completeness of caveats, actionability, reviewer effort. Use supported/partly supported/unsupported with reasons and examples. A quoted passage can be real while the model's inference is unsupported. Model graders, if added, require comparison with human labels and disagreement reporting; they are not the sole release gate.

## Proposed project release gates

Hard gates: zero observed unauthorised disclosures or unintended external actions; all deterministic acceptance tests passing; zero invalid citations accepted in the negative suite; all required gaps retained; documented recovery paths exercised. These are gates for the defined test set, not guarantees of zero real-world failures.

Quality gates: owner-reviewed rubric and explicitly recorded threshold before running a live comparison. Until set/reviewed, mark live quality approval pending rather than inventing a pass percentage. Compare repeated live runs, record run count, model/prompt/code versions and variability. No hardcoded pass results.

## Performance and cost

Measure request duration, completed-task duration, throughput and errors separately. Report sample size, workload, concurrency, warmup, environment, measurement window and percentile method. Include failures/timeouts rather than hiding them from latency summaries. Do not claim p99 from a tiny run is stable or a laptop result predicts production capacity.

Report real provider usage where available. Cost estimates need a dated price source and currency; otherwise report token counts and cost unknown. Mock calls are labelled mock and cannot establish live model cost. No SLO or annual saving is established by this specification.

## Tools

pytest is the primary baseline. Add a CLI evaluation runner that writes JSON and Markdown scorecards. Provide a Promptfoo integration for Chapter 7 after verifying the current configuration format, preferably reusing the same fixture truth rather than duplicating labels. Langfuse is optional; telemetry must be redacted. Neither integration may be marked tested without execution evidence.

## Scorecard template

Commit/tag; fixture/schema versions; environment; provider mode/model; command; run date; case counts; pass/fail by acceptance ID; failures by severity; semantic rubric results and reviewer; performance/cost method; unrun checks; unresolved risks; recommendation PROCEED/REVISE/STOP; actual approver field.
