# Engagement charter: Arjun's version

*Fictional teaching example. It shows the draft on Thursday afternoon, 5 March 2026.*

- **Status:** Draft, not yet agreed
- **Next review:** After Friday's demonstration

## Outcome

An analyst can prepare a packet that shows its sources, its gaps, and the reason for its policy version. An authorised reviewer can check it without repeating the search.

We have not measured a time saving, so we do not promise one.

## Three different promises

| Promise | What it covers | Date | Status |
|---|---|---|---|
| Demonstration | A page with invented records, to check whether the packet and review steps make sense | Friday 6 March | **Agreed** by the operations manager |
| First version | A working application for one request type, tested with invented records | No date yet | Proposed |
| Pilot | A small group using approved real records | No date yet | Not promised. It needs its own decision |

## In scope for the first version

- One request type: evidence review
- The three [user journeys](../../ch02/worked-example/user-journeys.md): prepare a packet, continue when evidence is missing, and correct a returned packet
- A visible reason for each left-out record that the user may see

## Not in this version

| Left out | What we offer instead |
|---|---|
| Decisions about claims or treatment | Evidence for the person who decides |
| Sending messages | Show what is missing and who can supply it |
| Uploading any file | A fixed set of invented records |
| Other request types | People continue with today's process |

## How we will accept the first version

Nobody has run these checks yet. The IDs link to the [product requirements](../../../docs/03-product-requirements.md).

| Situation | Expected behaviour | How we will check it | ID |
|---|---|---|---|
| The service date is confirmed and in the past | Use the version for that date, not simply the newest | Rule test, and the version is visible in the packet | AC01 |
| The service date is unknown | Keep it unknown and show the next action | Missing-date case, inspected by the reviewer | AC02 |
| A permitted record belongs to another request | Leave it out before drafting and show the reason | Request-match test, and packet inspection | AC15 |
| A record is restricted | Reveal no content and no identifying details | Access tests for viewing, drafting, and export | AC04 |
| A generated statement has no support | Do not present it as verified evidence | Automatic citation check, plus a person checking the meaning | AC06 |
| The reviewer returns a packet | Keep the submitted revision and reason. Correct a new revision | Workflow and history test | AC07 |

## Dependencies

| What we need | Who can supply it | Needed before | If it is late |
|---|---|---|---|
| A reviewer for Friday | Operations manager | Friday's demonstration | Show it to Nina, and record that no reviewer has checked it |
| The date rule for evidence review | Policy owner | Building the policy rule | Use an invented rule and label it |
| Source fields and their meaning | Source owner | Building a real connection | Keep using invented records |
| Permission to use real records | Data owner, not yet identified | Any pilot | No pilot |
| Where the application runs, and who recovers it | Technology lead for hosting; operations manager for the support owner | Planning a pilot | No pilot date |

## Pause conditions

| We pause | If | Who can decide to continue |
|---|---|---|
| Any pilot | Access to real records is not approved | Data owner |
| Policy selection | Nobody can confirm the rule | Policy owner |
| Any pilot | A serious permission problem is not fixed | Security lead |
| The whole investment | The new steps add effort without a clear benefit | Operations manager |

Work with invented records can continue while a pilot is paused.

## Still to agree

- Will a reviewer accept a packet that clearly shows a gap?
- How does a `case_reference` relate to a request number?

## Agreement

| Role | Agrees to | Status | Date |
|---|---|---|---|
| Operations manager | Friday's demonstration with invented records | Agreed | 5 March 2026 |
| Operations manager | Outcome, scope, and use of the team's time | Pending | |
| Reviewer | Acceptance checks | Pending | |
| Policy owner | The date rule for one request type | Pending | |
| Data owner | Use of real records | Not requested. Not needed for Friday | |
| Technology lead | Design and hosting limits | Pending | |
