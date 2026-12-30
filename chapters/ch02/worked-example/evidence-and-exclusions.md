# Evidence and exclusions: Arjun's version

*Fictional teaching example, based on the [case files](../case-files.md).*

## Evidence notes

### DISC-01: A check that the guide does not mention

- **Observation:** In REQ-101, Nina opened the message history before finishing. The operating guide does not include this step.
- **Reported explanation:** Nina said it stops two analysts asking for the same document.
- **Hypothesis:** The shared queue does not show who is already chasing a document.
- **Alternative explanation:** The queue may have this information, but analysts may not know where to look.
- **Next check:** Ask two other analysts to show how they avoid duplicate requests.
- **Limit:** One analyst's method may not be the team's method.

### DISC-02: A policy link without a reason

- **Observation:** In REQ-102, the reviewer could open the linked policy but could not verify why that version applied.
- **Reported explanation:** Nina said date selection was sometimes unclear.
- **Hypothesis:** Explicit version evidence may reduce repeated checking.
- **Alternative explanation:** The rule may be clear, but the packet may omit the reason for using it.
- **Next check:** Ask the policy owner to confirm the rule. Then ask the reviewer to assess a packet that states the reason.
- **Limit:** One selected case shows a possible failure, not how often it happens.

### DISC-03: A date nobody has confirmed

- **Observation:** In REQ-103, no record for that request shows a service date. The policy-date field is empty.
- **Reported explanation:** Nina said she needs the service date before she can choose a policy version. She has asked for the confirmation.
- **Hypothesis:** The case is blocked by missing evidence, not by a missing form entry.
- **Alternative explanation:** The date may exist in a source Nina did not check.
- **Next check:** Ask the source owner where a confirmed service date is stored and who enters it.
- **Limit:** This case cannot show how many requests arrive without a date.

### DISC-04: The reviewer needs the passage

- **Observation:** The reviewer looked at an example with a clear date and rule, and still asked for the relevant passage.
- **Reported explanation:** A link to the whole policy was not enough to check the statement.
- **Hypothesis:** Each important statement needs its own source passage.
- **Alternative explanation:** The reviewer may need the passage only for policy statements, not for every statement.
- **Next check:** Ask the reviewer to mark which statements in a packet need a passage.
- **Limit:** This is one reviewer and one example.

## Records for each request

| Request | Record and version | May Nina see it? | Does it belong to this request? | Used? |
|---|---|---|---|---|
| REQ-101 | REC-101 v1, intake | Yes | Yes | Yes |
| REQ-101 | REC-102 v1, service confirmation | Yes | Yes | Yes |
| REQ-102 | REC-201 v1, intake | Yes | Yes | Yes |
| REQ-102 | REC-202 v1, service confirmation | Yes | Yes | Yes |
| REQ-103 | REC-301 v1, intake | Yes | Yes | Yes |
| REQ-103 | REC-302 v1, service confirmation | Yes | **No, it names REQ-118** | **No** |

Policies are not tied to one request, so they need a different check: does this version apply?

| Request | Service date | Version Nina used | Status |
|---|---|---|---|
| REQ-101 | 10 February 2026 | POL-EVID v2 | Waiting for the policy owner to confirm the rule |
| REQ-102 | 18 December 2025 | POL-EVID v1 | Waiting for the policy owner to confirm the rule |
| REQ-103 | Unknown | None | Cannot be chosen yet |

## Records left out

| Request | Record and version | Why it was left out | Who decided | Does a gap remain? |
|---|---|---|---|---|
| REQ-102 | POL-EVID v2 | It starts on 1 January 2026, after the service date | Nina | No, but the date rule still needs confirmation |
| REQ-103 | REC-302 v1 | It belongs to REQ-118 | Nina | **Yes.** The right service confirmation is still missing |

This list covers only records that Nina and the reviewer may see. If a restricted record exists, the list must not mention it.

## Open gaps

| Request | What is missing | Who can supply it | What cannot be finished until then |
|---|---|---|---|
| REQ-103 | Service confirmation with a confirmed date | The authorised source; its owner is not identified yet | Choosing the policy version and completing the packet |

## What this means for a future application

1. Check that the user may see a record.
2. Check that the record belongs to the request.
3. Only then let a model use it.

A warning after the model has used the wrong record comes too late. The team still has to confirm **which source field proves that a record belongs to a request**.
