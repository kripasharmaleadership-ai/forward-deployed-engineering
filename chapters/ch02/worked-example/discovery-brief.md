# Discovery brief: Arjun's version

*Fictional teaching example. For the operations manager, before the scoping discussion.*

**Decision needed:** Is evidence preparation a suitable first problem to improve?

**Recommendation:** Proceed to a small scoping discussion while we complete the baseline. Do not commit to a delivery date yet.

## The problem

Analysts preparing evidence packets need to show which records and policy version support each case. In the examples reviewed, unclear dates, missing evidence, and incomplete explanations of policy choice caused waiting or repeated checking. The team needs a reliable way to make evidence and unresolved gaps visible to an authorised reviewer. We have not yet established how often these problems happen or what they cost.

## What we found

| Finding | Evidence | How sure are we? |
|---|---|---|
| A policy link is not enough. The reviewer needs the reason and the passage | [DISC-02 and DISC-04](evidence-and-exclusions.md) | Seen with one reviewer |
| One case was stopped by missing evidence, not by slow writing | [DISC-03](evidence-and-exclusions.md) | Seen in one case |
| A record can be open to the analyst and still belong to another request | [REQ-103](evidence-and-exclusions.md) | Seen in one case |
| The queue does not show who is following up a waiting case | [DISC-01 and the workflow map](workflow-and-owners.md) | Seen once; other analysts not checked |
| Different request types can use different date rules | Policy owner | Confirmed that rules differ; exact rules still needed |

**A faster summary would not have fixed the cases we saw.** The returned packet already had a summary. The unfinished case was blocked before any writing or AI was involved.

## What changed since Chapter 1

| Chapter 1 assumption | What we know now |
|---|---|
| Clear version information would reduce repeated checking | Partly supported. The reviewer also needs the reason and the passage |
| The document service can supply version dates | Still open. The available fields are not confirmed |
| One rule decides which policy version applies | Not supported. Rules can differ by request type |

## What we do not know

- How common these problems are, and what they cost
- Which source field proves that a record belongs to a request
- Whether a process change alone would solve enough of the problem

## Boundary

The assistant prepares evidence. An authorised person reviews it. Automatic review decisions are outside this project.

## Before we commit to delivery

| Condition | Who can confirm it | Status |
|---|---|---|
| The date rule for one request type | Policy owner | Open |
| Permission to use case records | Data owner | Open |
| Which fields identify the request, version, and date | Source owner | Open |
| Who reviews packets, and with which checks | Operations manager and reviewer | Open |
| Who supports the service after launch | Operations manager | One colleague proposed |

## What would change this recommendation

- **Pause** if access is refused, or if nobody can confirm the policy rule.
- **Choose a smaller fix** if a visible owner and status in the shared queue removes most of the delay.
- **Investigate further** if the baseline shows that these three cases are unusual.

## Next step

Hold the scoping discussion. Bring the [user journeys](user-journeys.md) and agree the smallest useful version to demonstrate. Start the [baseline](baseline-plan.md) at the same time.
