# Evidence register: the companion project

*This page collects results that the project has recorded. **It is not your experience.** The builders are the project owner and an AI coding assistant, Claude Code. No independent person has checked these results.*

All results are for invented data and a fixed draft template. Each link leads to the record, with its version and computer. Nothing here describes a customer.

## Claims with evidence

| # | Claim | State | Source | What it does not show |
|---|---|---|---|---|
| 1 | The application follows its rules in the labelled cases, and 294 automatic tests pass | REPORTED by the builders. Repeated by them from a fresh copy of commit `8f17949` on 2 January 2027 | [Scorecard](../../../evaluations/reports/ch12-clone.md) | That it is useful, or correct for cases that nobody wrote |
| 2 | The same checks pass on another computer, with Docker on Linux | REPORTED: GitHub Actions, commit `8f17949`, 2 January 2027 | [The run](https://github.com/kripasharmaleadership-ai/forward-deployed-engineering/actions/runs/53265704099) | That it runs in production |
| 3 | Another team's request is refused without details, and the refusal is recorded | REPORTED by the builders, by tests and by hand | [Security evidence](../../ch08/worked-example/security-evidence.md) | That it is secure. There is no sign-in, and **no independent review** |
| 4 | A changed text needs a new approval | REPORTED by the builders, as criterion ACT01 | [Scorecard](../../../evaluations/reports/ch12-clone.md#acceptance-criteria) | Anything about a real message. The queue sends nothing |
| 5 | After a database restart, five of eight requests failed while the health check was green. This was corrected | REPORTED by the builders, 1 January 2027 | [Rehearsal report](../../ch09/worked-example/rehearsal-report.md#the-green-light-was-wrong) | That every failure of this kind is now found |
| 6 | A backup was restored into a separate database, and all 19 tables were the same | REPORTED by the builders. The first attempt failed | [Recovery evidence](../../ch09/worked-example/recovery-evidence.md#restoring-into-a-separate-database) | A backup service, or that another person can do it |
| 7 | 95% of 2,076 requests were answered within 71 milliseconds | REPORTED by the builders, on one computer | [Performance report](../../ch09/worked-example/performance-report.md) | Time saved for an analyst, the number of possible users, or the speed of a model |
| 8 | A reviewer cannot see that a draft exists | REPORTED by the builders, commit `1879120` | [Friction log F1](../../ch10/worked-example/friction-log.md#f1-the-reviewer-cannot-see-that-work-has-started) | That this is a problem for real reviewers |
| 9 | `checked` can appear while the source is still broken | REPORTED by the builders, commit `8f17949`. **Not corrected** | [Risk R1](../../ch11/worked-example/open-risks-and-exit.md#r1-checked-can-hide-a-source-that-is-still-broken) | How often it would happen |

## Claims without evidence

| # | Somebody may want to say | State | Source |
|---|---|---|---|
| 10 | People understand it | **NOT RUN** | [Worksheet](../../ch07/templates/human-review-worksheet.md) |
| 11 | It is faster than work by hand | **NOT RUN** | [Protocol](../../ch07/worked-example/comparison-protocol.md) |
| 12 | People use it, and it saves money | **NOT RUN** | [Outcome review](../../ch10/worked-example/outcome-review.md) |
| 13 | Another person can maintain it | **NOT RUN** | [Maintainer exercise](../../ch11/worked-example/maintainer-exercise.md) |
| 14 | A purchasing team can reuse it | PROPOSED, on paper | [Reuse decision](../../ch11/worked-example/reuse-decision.md) |
| 15 | It works with an AI model or an agent | **Not built** | [Project status](../../../docs/15-project-status.md) |

## Details for claim 1

- **Expected:** every gate passes, and 294 tests, the number in the [Chapter 10 handoff](../../../docs/author-handoffs/ch10.md)
- **What happened:** the same. The code identifier, `5bd2b556aeadd52f`, is also the one from Chapter 9, because the application did not change after that
- **Command:** `python evaluations/run.py --name ch12-clone`, after the [setup](../../ch04/README.md#set-it-up) from the lock file
- **Where:** a new clone of the local repository, Windows 11, Python 3.13.1, PostgreSQL 17.5
- **Who:** Claude Code ran it. It also wrote much of this code, so this is a repetition and **not an independent check**
- **Sharing:** invented data, under the [MIT licence](../../../LICENSE)

## Add your own rows

If you run claim 1, your state is REPRODUCED, with your date and computer. Keep the original row. Two results are more useful than one result with a changed name.
