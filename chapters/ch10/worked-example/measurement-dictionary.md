# Measurement dictionary: Arjun's version

*Fictional teaching example.* **Status: proposed.** The workflow owner and the reviewer have not agreed it, and nothing has been measured.

- **One unit:** one request that needs a packet. Not a click, a page view, or a person.
- **Window:** freeze the first day, the last day, and the time allowed for a review before you collect anything.
- **Storage:** one sheet, in a folder that the workflow owner has approved, and never in this repository. Arjun and the workflow owner can read it. Nobody has agreed when it is deleted, so agree that first.

## Measures

| Measure | Counted | Divided by | Be careful |
|---|---|---|---|
| **Eligible use** | Eligible tasks started in the tool | All eligible tasks | Opening a request to look at it is not a start. Preparing a draft is |
| **Completion** | Eligible tasks submitted to the reviewer | Started tasks, **and** all eligible tasks | Give both. They answer different questions |
| **Accepted first time** | Completed tasks accepted without a return | Completed tasks with a finished review | Show pending reviews next to it |
| **Corrective returns** | Completed tasks returned for an error | Completed tasks with a finished review | A return because of new evidence is another line |
| **Total active effort** | Minutes for preparing, checking, correcting, **and reviewing**, also outside the tool | One completed task | Waiting time is not effort. Report it separately |
| **Assistance** | Times that somebody helped, and the minutes | Observed tasks | Success after help is not success alone |
| **Sustained value** | The same measures | The same definitions, in a later period with less help | One good afternoon cannot show it |

**A packet with a visible gap is not a defect.** If we count gaps as errors, people will hide them.

## Quality checks

A faster packet does not count if one of these fails. They come from [Chapter 2](../../ch02/worked-example/baseline-plan.md#quality-checks).

- The policy version is right, and the packet says why.
- Every record belongs to the request.
- Gaps are visible.
- The reviewer says that they have enough context.

## Rules for difficult rows

| Situation | Rule |
|---|---|
| The same request is tried twice | One row. Add the minutes together |
| A packet has several revisions | One row. `review` is the result of the **first** review. Later work goes into `correct_min` |
| Not finished when the window ends | Started, not completed, with a reason. Never delete it |
| Review still pending | `pending`. It is neither accepted nor returned |
| The tool or the source was unavailable | Eligible, and `blocked` is `yes`. If the person finished later in the tool, `blocked` is `no`, and the lost time is in the minutes |
| Done in the spreadsheet instead | Eligible. Not started, or not completed, with that reason |
| Outside the scope | `eligible` is `no`, with a reason. It leaves the denominator, but not the report |
| A value was not recorded | An empty cell. **Empty is not zero** |
| Two observers disagree | Keep both notes, and agree the rule before the next session |

## The task sheet

Use the [blank sheet](../templates/task-record.csv). It has one row for each task.

| Column | Write |
|---|---|
| `source` | `OBSERVED` for real observations, `INVENTED` for examples. Never both in one file |
| `task` | A code that appears only once |
| `group` | The kind of case, decided before the work starts. For example `complete evidence` or `evidence gap` |
| `method` | For example `application` or `by hand` |
| `eligible`, `started`, `completed`, `blocked` | `yes` or `no` |
| `review` | `accepted`, `returned_error`, `returned_new_evidence`, `pending`, or empty |
| `reason` | Needed if the task was excluded, not started, or not finished. Use a short category, and no personal details, because the report prints it |
| `prepare_min`, `correct_min` | Minutes of the analyst, including the spreadsheet |
| `review_min` | Minutes of the reviewer |
| `help_min` | Minutes of the helper. `0` means that somebody watched and did not help |

Keep the codes of people, and the notes, in a separate protected record. `outcomes.py` does not need them.

## Where the numbers come from

| Source | Can answer | Cannot answer |
|---|---|---|
| A person who watches | Effort, help, work outside the tool, reasons | What happens when nobody watches |
| The packet history | Submitted, returned, and the reviewer's reason | Work that never entered the tool |
| [Timing records](../../ch09/worked-example/telemetry-contract.md) | How long the computer worked | Whether the packet was useful, or who did it. We left that out on purpose |
| Logins | Almost nothing here. There is no sign-in | Whether useful work was done |

The application has no adoption report, and we do not propose one yet. First we need to know which question people ask twice.
