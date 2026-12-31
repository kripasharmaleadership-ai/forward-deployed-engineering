# Implementation evidence: the project's own run

*The records are invented, but these results are real. They come from running the code in this repository.*

- **Date:** 31 December 2026
- **Code version:** milestones M2 and M3, before they were committed. Built on commit `9d91930`
- **Computer:** Windows 11, Python 3.13.1 and 3.12, PostgreSQL 17.5, Microsoft Edge 159
- **Draft provider:** mock, template version `template-1`. No AI model was used

## Setup

| Check | How | What happened | Result |
|---|---|---|---|
| New installation, Python 3.12 | The setup steps in Chapters 4 and 5, in an empty folder | Tables created, 20 documents added | PASS |
| Upgrade from Chapter 4, Python 3.13 | Start from commit `9d91930` with imported data, then follow the Chapter 5 steps | `asteria web` first asked for `asteria setup`. Existing documents were kept | PASS |
| All automatic checks | `pytest` | 175 passed on Python 3.12 and 3.13 | PASS |
| Style and types | `ruff check .` and `mypy` | No problems | PASS |

## In the browser

A script used the pages in Microsoft Edge, as a person would.

| Check | What happened | Result |
|---|---|---|
| Prepare REQ-104 with the keyboard only | The draft opened, and the focus was visible | PASS |
| Double-click Submit | One submission in the history | PASS |
| Return with a reason, correct, and review again | Two revisions. Revision 1 did not change | PASS |
| Save from an old tab | Refused. The typed text was still in the box | PASS |
| Submit REQ-103 without confirming the gaps | Refused, with the next step | PASS |
| Finish the review of REQ-103 | Still partial, with the gaps open | PASS |
| New source version after a draft | A new draft was needed before submission | PASS |
| Leave out REC-401 by hand | The packet became partial and showed the reason | PASS |
| Submit after an outage, with no stored records | Refused with `SOURCE_NOT_CHECKED` | PASS |
| Open REQ-104 as team B | The same answer as for a request that does not exist | PASS |
| Page addresses used | Only `127.0.0.1` | PASS |
| Narrow screen, 375 pixels | No sideways scrolling | PASS |

## Screens

These pictures show the local application with invented records and the mock template.

| Picture | What it shows |
|---|---|
| [REQ-104 draft](screens/req-104-draft.png) | Each statement with its quote, including the policy passage |
| [REQ-104 review](screens/req-104-review.png) | The reviewer writes a reason |
| [REQ-104 history](screens/req-104-history.png) | Two revisions and the actions |
| [REQ-103 not confirmed](screens/req-103-gaps-not-confirmed.png) | Submission stopped until each gap is confirmed |
| [REQ-103 reviewed](screens/req-103-reviewed-partial.png) | Review finished, evidence still partial |

## Do the tests notice a mistake?

We broke one rule at a time in a separate copy. Each time, at least one test failed.

| Rule we broke | Tests that failed |
|---|---|
| Submit without confirming the gaps | 1 |
| Ignore evidence that changed after the draft | 1 |
| Ignore a repeated action key | 2 |
| Accept an edit from an old copy | 1 |
| Do not compare quotes with the source | 1 |
| Accept a draft without the policy passage | 2 |
| Accept wrong dates | 5 |
| Show the reviewer unfinished drafts | 1 |
| Let any role do any action | 1 |
| Use the computer's time zone for dates | 1 |

The last one was a real mistake. Times on the page said "UTC" but showed local time. All the tests passed, and we found it only by reading one API answer. Then we wrote the test.

## Not run

| Check | Why |
|---|---|
| Database in a container | The container engine was not started for this run |
| macOS and Linux | No such computer was available |
| Screen readers and other browsers | Not tested |
| A person using it without help | Nobody has tried it yet |

## What this shows

With invented data, both journeys work from start to finish on one computer. The failures in the tables stop safely and keep saved work.

## What this does not show

- That an AI model would write a good packet, or a better one than the template
- That Nina's team would save time
- That the real source or the customer's policy rule matches this project
- That the application is safe to share. It has no sign-in
- How it behaves with many users or documents
