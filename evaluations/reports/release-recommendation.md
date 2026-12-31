# Release recommendation after M4

- **Date:** 31 December 2026
- **Based on:** the [first](m4-first-run.md) and [second](m4-second-run.md) scorecards, and the [threat model](../../docs/threat-model.md)
- **Prepared by:** the coding assistant that built the application, so this is not an independent opinion
- **Approved by:** nobody yet

| Next step | Recommendation | Why |
|---|---|---|
| Build the simulated follow-up queue on one computer (M6) | **PROCEED** | Every gate passed, and nothing will leave the computer |
| Compare a live model | **STOP for now** | Data, cost, and the result that is good enough are not agreed. Nobody has used the rubric |
| Pilot or shared use | **STOP** | No sign-in, no real source, and no independent security review |

## What the first run found

All 175 automatic tests passed. Seven of 31 labelled examples failed.

| Finding | Why it mattered | Correction |
|---|---|---|
| A request and its confirmation showed different service dates, and the packet was "complete" | A reviewer could trust the wrong policy version | The date becomes disputed and no policy is chosen |
| An impossible date in a record stopped every draft | The analyst got an error and no useful next step | The packet is partial and names who can help |
| Three wrong dates passed because of how they were written | A received date could look like a service date | More forms are read. Unclear forms are refused |
| "The claim should be approved" and "not eligible" passed | A packet must never state a decision | Decision words are refused |

## After M6

The simulated queue has been built. The [M6 scorecard](m6-run.md) repeats all the cases and adds ACT01 to ACT09. The recommendation for a live model, a pilot, and shared use has **not** changed. A real message is also **STOP**: no channel, recipient, or use of the data has been approved.

## What still limits these results

- The cases that led to the corrections cannot prove that they work in general. Held-out cases were **NOT RUN**.
- The same assistant wrote the application, the cases, and the corrections.
- Seventeen cases and fourteen bad drafts are examples. They do not give a failure rate.
- Two kinds of wrong statement still pass the automatic checks. A reviewer must find them.
- Only the mock was tested.
