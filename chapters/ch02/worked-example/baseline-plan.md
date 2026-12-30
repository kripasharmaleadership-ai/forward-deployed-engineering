# Baseline plan: Arjun's version

*Fictional teaching example. The times come from the invented [timing log](../case-events.csv). They were not measured during the walkthrough, because explaining each step changes the pace.*

## What we will measure

- **Starts when:** an analyst begins work on an assigned case.
- **Ends when:** the packet is ready for review. If it comes back, the clock continues until it is ready again.
- **Measured separately:** time before the case is assigned, and the reviewer's own time.
- **Hours counted:** working hours, 9:00 to 17:00 in this example. Confirm the team's real hours first.

| Measure | Meaning here | Where the number comes from |
|---|---|---|
| Effort | Minutes a person actively works. Two people for ten minutes is twenty minutes of effort | Analyst's log |
| Waiting | Time when the case cannot move forward | Case history |
| Rework | Effort to correct an earlier packet, with the reason | Case history and return reason |
| Elapsed time | Clock time from start to finish | Case history |

First check what each system timestamp means. "Updated" may only mean that someone added a comment.

## Which cases we will include

- **Case types:** routine, returned, and unfinished.
- **Period:** two working weeks is Arjun's proposal. The operations manager has not agreed it yet.
- **How cases are chosen:** every case started in the period, not a hand-picked set. If that is too many, use a written rule such as every third case.
- **People:** include more than one analyst, with at least one new analyst.
- **How open cases are counted:** report their number, age, and reason for waiting. Never record them as zero, and never leave them out without saying so.

## Quality checks

A faster result does not count if it fails one of these checks:

- Every record belongs to the request.
- Nobody sees a record they are not allowed to see.
- The packet shows why the policy version applies.
- Missing evidence is visible.
- No statement lacks support.

The reviewer still has to agree these checks.

## What the current numbers show

| Case | Effort | Rework | Waiting | Elapsed | Status |
|---|---|---|---|---|---|
| REQ-101, routine | 15 min | 0 min | 0 min | 15 min | Ready |
| REQ-102, returned | 20 min | 10 min | 120 min | 150 min | Ready after correction |
| REQ-103, unfinished | 12 min so far | None yet | 8 h 48 min so far | 9 h so far | **Open** at 10:00 on Wednesday 4 March |

How to check REQ-103: waiting began at 9:12 on Tuesday. That gives 7 h 48 min on Tuesday and 1 h on Wednesday, which makes 8 h 48 min of working time.

The log does not record the reviewer's time. That gap matters, because a faster packet could still take longer to review.

## What we can say now

We have seen different sources of effort and delay. In the returned case, waiting took four times as long as the work. In the unfinished case, writing faster would not have moved the case at all.

## What we cannot say yet

- How often each problem happens
- What a normal case takes
- How much time or money a change would save

If a later comparison does show fewer minutes, describe it first as time people can use for other work. It becomes a cash saving only if the business can explain how.
