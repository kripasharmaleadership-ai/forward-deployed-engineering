# Decision 001: How to choose the policy version

*Fictional teaching example.*

- **Status:** Proposed
- **Date:** Thursday 5 March 2026
- **Who must agree:** Policy owner for the rule; technology lead for the design

## Context

A packet must explain which policy version applies. Some requests have a missing or disputed service date. In REQ-102, the reviewer returned a packet because it did not say why its version applied.

The policy owner says that request types can use different date rules, and is looking at one type: evidence review.

## Options

| Option | Good points | Problems |
|---|---|---|
| Ask a model to choose | Can read policies written in different ways | May give different answers. May sound sure when the date is unknown. Has no authority to settle a conflict |
| Use confirmed rules | Same answer every time. Easy to test and explain | Needs a confirmed rule, reliable dates, and someone to maintain it |
| Leave the choice to a person | Handles unusual cases | Repeats the searching and checking we saw. The reason may still be left out |

## Proposed decision

Use a confirmed rule for one request type. Compare the confirmed service date with the dates of each policy version.

- **One version matches:** use it, and show the reason and the passage.
- **No version matches, or the date is unknown:** choose nothing and show the gap.
- **More than one version matches:** show the conflict and send it to the policy owner.

## Consequences

- The team must get the rule in writing and keep a version of it.
- The policy owner needs a way to tell the team when the rule changes.
- One model judgement is removed. This does not prove that the source dates are correct.
- Other request types stay manual for now.

## Evidence still needed

- Written confirmation of the date rule
- Confirmation of which source field holds the service date, and who enters it
- One example of an exception that needs review

## Revisit when

- A new request type needs a different rule.
- The meaning of a source date changes.
- The policy owner finds an exception that this design cannot handle.
