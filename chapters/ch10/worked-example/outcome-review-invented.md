# INVENTED outcome review

> [!CAUTION]
> **Everything on this page is invented.** No person did this work. The numbers come from the chapter, and the [sheet](invented-adoption.csv) was made to match them. Do not quote them as results. The [real review](outcome-review.md) says NOT RUN.

- **Question:** can analysts prepare eligible packets with less total effort, while the reviewer still gets the evidence and the status that they need?
- **Method:** an assisted pilot for two weeks
- **Who took part:** three invented analysts and one invented reviewer
- **What changed from the plan:** nobody recorded minutes, although the plan asked for them

## Results

```bash
python evaluations/outcomes.py chapters/ch10/worked-example/invented-adoption.csv
```

```mermaid
flowchart TD
    A[43 opportunities] --> X[3 excluded]
    A --> B[40 eligible]
    B --> C[30 started]
    B --> N[10 not started]
    C --> D[24 completed]
    C --> U[6 not finished]
    D --> E[18 accepted first time]
    D --> R[6 returned for an error]
```

| | Invented result |
|---|---|
| Excluded | 3, because the request type was outside the scope |
| Started / eligible | 30 of 40, 75% |
| Completed / started | 24 of 30, 80% |
| Completed / eligible | 24 of 40, **60%** |
| Accepted first time / reviewed | 18 of 24, 75% |
| Returned for an error / reviewed | 6 of 24, 25% |
| Pending reviews | 0 |
| Not finished | 4 waited for an answer about a gap, 1 was blocked by the source, 1 was finished in the spreadsheet |
| Not started | 4 because the reviewer picks up work from the spreadsheet, 4 not asked yet, 2 used the agreed fallback |
| Total effort | **Not established.** No minutes for any of the 24 tasks |
| Help | **Not recorded** |

The chapter gives the totals. We added the three exclusions, the kinds of case, and the reasons, so that there is something to discuss.

## How we read it

**The sponsor wants to write "75% adoption".** That is the share of eligible work that somebody started. Only 60% was completed in the tool, and 45% (18 of 40) was accepted without a correction.

**The kind of case matters.** Look at the same rows by group:

| Group | Eligible | Started | Completed | Accepted first time |
|---|---|---|---|---|
| Complete evidence | 20 | 18 | 16 | 14 |
| Evidence gap | 20 | 12 | 8 | 4 |

The tool looks good for easy requests. The difficult half is where the work stops. If we had tested only the first group, we would recommend the wrong thing.

**At least five tasks point to the same handoff.** Four never started because the reviewer uses the spreadsheet, and one was finished there. That is a reason to look at the queue, and not at the speed or the model. It does not prove the cause.

**Nobody can talk about time.** An empty cell is not zero.

## Decision

- **Revise.** There is a specific obstacle that we can test. Do not expand.
- **Decided by:** the invented workflow owner.

| Next action | Owner | Done when |
|---|---|---|
| Agree the minimum status that the reviewer needs | Workflow owner and reviewer | They wrote it down, and named the record that counts |
| Find out why six packets were returned | Reviewer | Each one has a kind of error |
| Repeat with minutes for the analyst, the reviewer, and the helper | Arjun | No empty cells without a reason |
| Ask about the four "not asked yet" | Arjun | Each one has a reason |

## If the next trial shows a saving

Suppose, as in the chapter, that it shows three minutes less total effort for each of 200 cases in a week. This is arithmetic, and not a forecast.

| Step | Invented number | Still needed |
|---|---|---|
| Less effort | 3 × 200 = 600 minutes, or 10 hours | Comparable cases, the same quality, and the reviewer's time included |
| Support and administration | − 4 hours | A real measurement |
| Possible capacity | 6 hours in a week | Are these hours in usable blocks, and for what work? |
| Money | **Not established** | Finance names a cost that really changes |

Training and development are one-time costs. They need their own line.
