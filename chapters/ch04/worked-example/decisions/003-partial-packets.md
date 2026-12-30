# Decision 003: Sending a packet with a visible gap

*Fictional teaching example.*

- **Status:** Agreed for the fictional workflow. It changes the draft [Chapter 3 charter](../../../ch03/worked-example/engagement-charter.md)
- **Date:** Thursday 5 March 2026, after the source sample arrived
- **Agreed by:** Reviewer and operations manager

## Context

In Chapter 3, nobody had decided whether a reviewer would accept a packet with a gap. The reviewer now says that they can review what is present, but cannot treat the evidence as complete.

## Decision

An analyst may send a packet with gaps after confirming each one. The packet shows every missing item, its owner, and the next action.

Three things stay separate:

| Question | Who or what answers it |
|---|---|
| Is all the required evidence present? | A fixed rule |
| Has the reviewer finished checking this packet? | The reviewer |
| Is the underlying case finished? | Neither. That is outside the assistant |

## Acceptance examples

- Nina cannot send REQ-103 until she confirms its gaps.
- The reviewer sees the word "partial" and the list of gaps.
- After the review, the packet still says "partial", and REQ-103 stays open.

## Consequences

Work can continue without hiding what is missing. The policy owner must still confirm the date rule.

**In the project:** this is a requirement (AC11). The packet and review steps have not been built.

## Revisit when

Reviewers return most partial packets, or people start to treat a reviewed packet as a finished case.
