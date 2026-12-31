# Results report: the project's own evaluation

*The records are invented, but these results are real. They come from running the code in this repository.*

## Summary

| Question | Answer today |
|---|---|
| **Is it correct?** | Yes, for every development case and test that we ran. Held-out cases were **NOT RUN** |
| **Is it usable?** | **NOT RUN.** No person has done the tasks |
| **Is it useful?** | **NOT MEASURED.** No person has compared it with work by hand |

**Recommendation:** continue with invented data on one computer, and do the human tasks next. Do not start a pilot. This recommendation comes from the assistant that built the application. **Nobody has approved it.**

## What was run

| Item | First run | Second run |
|---|---|---|
| Scorecard | [ch07-first-run](../../../evaluations/reports/ch07-first-run.md) | [ch07-second-run](../../../evaluations/reports/ch07-second-run.md) |
| Application code | Commit `303fef2`, unchanged. Code `b802a5ef2399b024` | `303fef2` plus the two corrections below. Code `56790d35e136bc27` |
| Cases | Not committed yet. Cases `e7cb2302cbf7c1a3` | Not committed yet. Cases `af0b687b05291bc6` |
| Date | 31 December 2026 | 31 December 2026 |

The scorecards say "changes that were not committed". In the first run, those changes were only the new cases and the tool that runs them. The code number is made from the files, so you can check it after a commit.

- **Computer:** Windows 11, PostgreSQL 17.5
- **Python:** 3.13.1 for the scorecards. The tests also ran on 3.12.5
- **Draft provider:** mock, template version `template-1`. No AI model

```bash
python evaluations/run.py --name ch07-first-run
python evaluations/run.py --name ch07-second-run
pytest
ruff check .
mypy
```

## Results

| Evidence | First run | Second run |
|---|---|---|
| Automatic tests | 228 of 228 | 230 of 230, on both Python versions |
| Packet cases (DEV) | 17 of 17 | 17 of 17 |
| Workflow cases (WF) | **22 of 25** | 25 of 25 |
| Bad drafts refused (BAD) | 12 of 12 | 12 of 12 |
| Wrong drafts that the checks cannot find | 2 | 2 |
| Gates | One failed: **REVISE** | All passed: **PROCEED** |
| Held-out cases | NOT RUN | NOT RUN |

"PROCEED" is the automatic result of the gates. It covers the first question only.

## The three failed cases

| Case | What happened | Decision |
|---|---|---|
| WF-08 | New evidence arrived after a review. Nothing changed in the packet, which is right. Nina was only told to reload | Application corrected, in part. See F-10 |
| WF-12 | A colleague cancelled a follow-up. Nothing was recorded, which is right. Nina was told to approve it | Application corrected. See F-09 |
| WF-22 | The step was refused because the case used a key that was too short | Case corrected. See E-01 |

Details are in the [failure log](failure-analysis.md).

## Do the workflow cases notice a mistake?

We broke one rule at a time in a separate copy. Each time, at least one case failed.

| Rule we broke | Cases that failed |
|---|---|
| Ignore a repeated action key | WF-13, WF-15, WF-21 |
| Ignore the 24-hour limit | WF-11 |
| Do not check the approver again | WF-18 |
| Ignore changed evidence for a follow-up | WF-07 |
| Allow two follow-ups for one gap | WF-16 |
| Accept a change from an old page | WF-25 |
| Do not check roles | WF-18, WF-20 |
| Approve without comparing the text | WF-10 |

## Limits

- The same assistant wrote the application, the cases, and the corrections. It had read the code before it wrote the cases.
- The cases that led to corrections can no longer show that the corrections work in general.
- Forty-two cases are examples. They do not give a failure rate.
- The advice checks look for words. They cannot tell whether a person understands them.
- To test the time limit, the evaluation uses its own clock. To test a stop during saving, it forces an error at that moment. It does not switch off a computer.
- Cases run one after another. Actions at the same moment are covered only by the tests.

## Not run

| Check | Why |
|---|---|
| Held-out cases | Nobody else has written them |
| Tasks with people | Nobody has taken part |
| Work by hand compared with the application | Nobody has taken part |
| Human rubric for packets | No reviewer has used it |
| AI model or agent | None is connected |
| Independent review | Nobody has done one |
| Speed under load, containers, macOS, Linux, screen readers | Not part of this work |
