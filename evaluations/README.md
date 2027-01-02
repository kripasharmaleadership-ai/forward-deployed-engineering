# Evaluation

Tests ask, "Does the code follow our rules?" An evaluation asks, "Does the result match what a careful person expected?" We need both. In the [first run](reports/m4-first-run.md), all 175 tests passed and seven labelled examples still failed.

## Run it

You need the [Chapter 4 setup](../chapters/ch04/README.md#set-it-up) and the Chapter 5 packages.

```bash
python evaluations/run.py --name my-run
```

This takes about a minute. It uses a temporary database, so your practice packets are safe. The scorecard is written to `evaluations/reports/`. No AI model is used.

## What is here

| File | What it is |
|---|---|
| [cases/development.json](cases/development.json) | Invented cases, with the expected result for each |
| [cases/workflow.json](cases/workflow.json) | Invented workflows: delays, repeats, lost permission, and recovery. Each has an expected result and a reason |
| [cases/bad-drafts.json](cases/bad-drafts.json) | Drafts that must be refused, and wrong drafts that the checks cannot find |
| [workflow.py](workflow.py) | Performs the workflow cases through the public API |
| [criteria.json](criteria.json) | Which tests show each requirement |
| [heldout-template.json](heldout-template.json) | A blank form for cases that the developers have not seen |
| [outcomes.py](outcomes.py) | Counts a small task sheet for [Chapter 10](../chapters/ch10/README.md). It is not part of the scorecard |
| [rubric.md](rubric.md) | Questions for a person who reviews packets |
| [reports/m4-first-run.md](reports/m4-first-run.md) | The first scorecard, before any correction |
| [reports/m4-second-run.md](reports/m4-second-run.md) | The scorecard after the corrections |
| [reports/m6-run.md](reports/m6-run.md) | The scorecard after the simulated follow-up was added |
| [reports/ch07-first-run.md](reports/ch07-first-run.md) | The first run with workflow cases. Three of 25 did not match |
| [reports/ch07-second-run.md](reports/ch07-second-run.md) | The scorecard after the corrections |
| [reports/ch08-first-run.md](reports/ch08-first-run.md) | Two new cases about access, before any change to the code. One did not match. The tests were not part of this run |
| [reports/ch08-second-run.md](reports/ch08-second-run.md) | The scorecard after the corrections, with SEC01 to SEC07 |
| [reports/ch09-run.md](reports/ch09-run.md) | The scorecard for the rehearsed release, with OPS01 to OPS05 |
| [reports/ch12-clone.md](reports/ch12-clone.md) | The same checks from a fresh copy of commit `8f17949`, after Chapter 10 |
| [reports/release-recommendation.md](reports/release-recommendation.md) | What the results allow us to do next |

## What it cannot tell you

A scorecard covers one question: is the application correct for these cases? It says nothing about whether people understand it, or whether it saves effort. [Chapter 7](../chapters/ch07/README.md) has a worksheet and a protocol for those questions. Nobody has used them yet.

## Rules for a fair result

- Write the expected result from the requirements **before** you run the case.
- If a case fails, find out why. Do not change the label to make it pass. If the label was wrong, say so in the report.
- Keep the first scorecard. It shows what the tests missed.
- A case that led to a correction can no longer prove that the correction works in general. Use held-out cases for that.

## Add held-out cases

Ask someone who did not build the application. They copy the template, write the cases, and keep the file outside this repository. Coding assistants can read everything in a repository.

```bash
python evaluations/run.py --name heldout-run --heldout ../my-heldout-cases.json
```

The scorecard says **NOT RUN** until someone does this.
