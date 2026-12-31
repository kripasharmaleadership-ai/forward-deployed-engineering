# Evidence for the simulated queue: the project's own run

*The records are invented, but these results are real. They come from running the code in this repository.*

- **Date:** 31 December 2026
- **Code version:** milestone M6, before it was committed. Built on commit `b769f0b`
- **Computer:** Windows 11, Python 3.13.1 and 3.12.5, PostgreSQL 17.5, Microsoft Edge
- **AI model:** none

## Checks

| Check | How | What happened | Result |
|---|---|---|---|
| All automatic checks | `pytest` | 228 passed on Python 3.12 and 3.13. 26 of them are only about follow-ups | PASS |
| Scorecard | `python evaluations/run.py --name m6-run` | [PROCEED](../../../evaluations/reports/m6-run.md). ACT01 to ACT09 passed | PASS |
| Upgrade from Chapter 5 | Start with a saved draft, then run `asteria setup` | `asteria web` first asked for `asteria setup`. The draft was kept | PASS |
| New installation, Python 3.12 | Install from the lock file in an empty environment | All the tests ran in it | PASS |

## In the browser

A script used the pages in Microsoft Edge, as a person would.

| Check | What happened | Result |
|---|---|---|
| Prepare a follow-up with the keyboard only | The proposal opened, and the focus was visible | PASS |
| Change the text after approval | The approval disappeared | PASS |
| Press Record on an old tab | Refused. The queue stayed empty | PASS |
| Double-click Record | One item in the queue | PASS |
| Second analyst opens the page | A link to the first follow-up, and no button to repeat it | PASS |
| Reviewer opens it | Can read it. No buttons | PASS |
| Team B opens it | The same answer as for a page that does not exist | PASS |
| Cancel, then start again | The item left the queue, and a new proposal was possible | PASS |
| Evidence changes after approval | Refused. The queue stayed empty | PASS |
| Page addresses used | Only `127.0.0.1` | PASS |
| Narrow screen, 375 pixels | No sideways scrolling | PASS |

The Chapter 5 browser checks were repeated and still pass.

## Screens

| Picture | What it shows |
|---|---|
| [Gaps](screens/gaps-and-follow-ups.png) | Two gaps for REQ-103, and who can help |
| [Approved](screens/approved.png) | What will happen, and what will not |
| [Old approval refused](screens/old-approval-refused.png) | Version 2 needs its own approval |
| [Evidence changed](screens/evidence-changed.png) | An approved follow-up that is out of date |
| [Second analyst](screens/second-analyst.png) | The question has already been asked |
| [Queue](screens/queue.png) | One recorded item, and "nothing sent" |

## Do the tests notice a mistake?

We broke one rule at a time in a separate copy. Each time, at least one test failed.

| Rule we broke |
|---|
| Ignore the 24-hour limit |
| Do not check the approver again |
| Ignore evidence that changed |
| Ignore a gap that closed |
| Allow two follow-ups for one gap |
| Approve without comparing the text |
| Keep the approval after an edit |
| Ask about a record that nobody could check |
| Remove the limit on versions |
| Remove the lock that puts changes in order |
| Accept a change from an old page |
| Show a record that the team may no longer see |

## A mistake that the tests missed

When the evidence changed, the page told Nina to "prepare the draft again, check the gaps, and then submit". That advice is for a packet. A follow-up needs something different. Every test passed, and we saw it only when we looked at the picture. Three other messages had the same problem, and one of them could have left a colleague with no way to continue. We corrected all of them and added a test.

## Not run

| Check | Why |
|---|---|
| Any AI model or agent | None is connected |
| Cases written by someone else | Nobody has written them yet |
| Independent security review | Nobody has done one |
| Container setup, macOS, and Linux | Not available for this run |
| Screen readers and other browsers | Not tested |
| A person using it without help | Nobody has tried it yet |

## What this shows

With invented data on one computer, a follow-up is recorded only when a permitted person approved that exact text and nothing important has changed since.

## What this does not show

- That a message could be sent safely
- That a model or an agent would respect the limits
- That Nina would save time
- What the evidence looked like when someone approved. The application saves a code that shows *whether* it changed, not a full copy
