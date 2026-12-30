# Demonstration plan: Arjun's version

*Fictional teaching example.*

- **When:** Friday 6 March 2026
- **Audience:** Operations manager, Nina, and a reviewer if one can attend
- **Decision we need at the end:** Is this the right small workflow to build, and what still stands in the way?

## Opening statement

> These records are invented. The source connection is simulated. We are checking whether the proposed packet and review journey are useful. We are not demonstrating live access, model quality, or production readiness.

## What people will see

The [demo page](../demo/friday-demo.html) has no server, database, or AI model.

| Step | What we show | How real is it? |
|---|---|---|
| 1 | Nina opens REQ-104 | Works on the page |
| 2 | She sees its records and dates | Prepared in advance |
| 3 | She sees why REC-403 was left out | Prepared in advance. No check runs |
| 4 | She sends the packet to the reviewer | Works on the page. Nothing is sent |
| 5 | The reviewer returns it because the policy passage is missing | Works on the page |
| 6 | Nina adds the passage and sends revision 2 | Works on the page. The text was prepared in advance |
| 7 | Nina opens REQ-103, which has no service date, and marks it as waiting | Works on the page |
| 8 | A user is refused access to a restricted record | Only described |
| 9 | The document service is unavailable | Only described |

Steps 5 and 7 show work that does not go smoothly. Keep them, even if time is short.

## What this can and cannot prove

| It can help us learn | It cannot prove |
|---|---|
| Whether Nina understands what is missing and what to do next | That the source can supply these fields |
| Whether the reviewer can check the evidence | That access rules work |
| Whether the return and correction steps make sense | That the policy rule is correct |
| Which words or labels confuse people | That an AI model writes accurate text |
| | That the work becomes faster |

## Questions to ask

- **Nina:** "What would you do next?" Ask this at REQ-103 before explaining the page.
- **Reviewer:** "Which statement can you check, and which one can you not?"
- **Operations manager:** "What would you need to see before we build this?"

## If the demo fails

Use the saved pictures of [REQ-104](../demo/saved-example-req-104.png) and [REQ-103](../demo/saved-example-req-103.png). Tell people they are saved examples. Record what failed.

## What we heard

This stays empty until Friday.

| Person | What they said or did | Follow-up and owner |
|---|---|---|
| | | |

## How we finish

Choose one, and record who decided:

- **Build** the first version as described in the charter.
- **Change** the packet or the journeys first.
- **Pause** until a named question is answered.

People enjoying the demonstration is not a decision.
