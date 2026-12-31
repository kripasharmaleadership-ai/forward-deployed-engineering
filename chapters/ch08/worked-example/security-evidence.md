# Security evidence: the project's own run

*The records and people are invented, but these results are real. The people and the AI assistant who built the application also ran these checks. **This is not an independent review.***

- **Date:** 31 December 2026
- **Code version:** commit `bb503c1`, plus the Chapter 8 changes, before they were committed. The scorecard gives the code the identifier `7120d895e7dadd7c` and the cases `769b7b6a1a06c2bf`
- **Computer:** Windows 11, Python 3.13.1 and 3.12.5, PostgreSQL 17.5, Microsoft Edge
- **AI model:** none

## The first run

We wrote 16 new tests before we changed the application. Then we ran them on the old code.

| Question | Tests | Result on the old code |
|---|---|---|
| Can someone review a packet that they submitted? | 2 | **FAIL.** It was allowed after a change of role |
| Access is removed during a record. Does the first saved change win? | 4 | **FAIL.** The item was recorded after the removal |
| Does the history name the follow-up and its version? | 1 | **FAIL.** It did not |
| Is a refused attempt recorded? | 2 | **FAIL.** Nothing recorded it |
| Does a retry show an old result after access is lost? | 2 | PASS |
| Do pages and downloads refuse the wrong team and role? | 4 | PASS |
| Do our logs leave out typed and source text? | 1 | PASS |

So 9 tests failed and 7 passed. At first, a tenth test failed too, but that was a mistake in the test: it did not find the list of pages. We corrected the test, and it passed on the old code.

Two new workflow cases ran on the old code as well. [WF-26 failed and WF-27 passed](../../../evaluations/reports/ch08-first-run.md).

## After the changes

| Check | Command | Observed | Result |
|---|---|---|---|
| All automatic tests | `pytest` | 251 passed on Python 3.12 and 3.13 | PASS |
| Access and history only | `pytest tests/integration/test_boundaries.py` | 19 passed. Three were added after the first run | PASS |
| Scorecard | `python evaluations/run.py --name ch08-second-run` | [PROCEED](../../../evaluations/reports/ch08-second-run.md). 17 packet cases, 27 workflow cases, and 12 bad drafts match. Two known limits remain | PASS |
| Upgrade | Saved work from `bb503c1`, then `asteria setup` | `asteria web` first asked for `asteria setup`. The draft, the submitted packet, and the queue item were kept | PASS |

## Boundaries, one by one

| Boundary | Action | Expected | Observed | Evidence |
|---|---|---|---|---|
| Another team | Every page and API address, as team B, the operator, and an unknown name | "Not found", no content, unchanged work | As expected. Nina could still open every page | SEC05, AC04 |
| Wrong role | Every changing page, as the wrong role in the right team | Refused, unchanged work | As expected | SEC05 |
| Download | Nina loses her team, then uses the same address | No file | As expected | SEC05 |
| Own packet | Nina becomes a reviewer, then reviews or returns | Refused. Another reviewer can continue | As expected | SEC01, WF-26 |
| Access removed first | Remove the approver's or caller's access, then record | No item | As expected | SEC02 |
| Record first | Check, then try to remove access before the save | The removal waits | As expected | SEC02 |
| Lost answer | Record, lose access, send the same action again | Refused. No second item | As expected | SEC03, WF-27 |
| Source text | Text that asks for an action, or contains HTML | Shown as text. Nothing happens | As expected, with the mock only | AC09, ACT06 |
| Hosted mode | Set it, then start | It does not start | As expected | `test_hosted_mode_does_not_start` |

## In the browser

A script used the pages in Microsoft Edge, as a person would. The Chapter 5 and Chapter 6 journeys were repeated and still pass.

| Check | What happened | Result |
|---|---|---|
| Someone who submitted a packet opens it as a reviewer | The [reason](screens/own-packet.png), and no review buttons | PASS |
| Another reviewer opens it | The buttons are there, and the review can be finished | PASS |
| History after the upgrade | Old actions say "Not recorded". A [new one](screens/history.png) names its follow-up and version | PASS |
| Team B opens the packet | "Not found". `asteria refusals` then showed who and what kind of action, and no ID | PASS |
| Narrow screen, 375 pixels | No sideways scrolling | PASS |

## Do the tests notice a mistake?

We broke one rule at a time in a separate copy, and ran the new tests.

| Rule we broke | Noticed? |
|---|---|
| Allow a review of one's own packet | Yes |
| Compare only with the current revision | Yes |
| Do not hold anyone's access row | Yes |
| Do not hold the approver's access row | Yes |
| Leave the follow-up out of the history when it is recorded | **Not at first.** The test never recorded an item. We added that step, and now it does |
| Save an unknown name as it was typed | Yes |
| Save the full address with the ID | Yes |
| Do not record a refusal because of the role | Yes |
| Let a failed record of a refusal cause an error | Yes |
| Do not check the team | Yes |

## What we found

| What we saw | How it was found | What changed | How we will notice it next time |
|---|---|---|---|
| An item was recorded after the approver's access was removed | We removed the access between the check and the save | The access rows are held until the item is saved. See [0016](../../../docs/decisions/0016-the-first-saved-change-wins.md) | SEC02 |
| A person could review their own packet after a change of role | We tried it during Chapter 7 | The application compares the reviewer with the submitters. See [0015](../../../docs/decisions/0015-another-person-reviews.md) | SEC01, WF-26 |
| The history did not say which follow-up, and refusals left no record | We asked, "What could we explain afterwards?" | See [0017](../../../docs/decisions/0017-record-refusals-without-content.md) | SEC04, SEC06 |
| The first design for refusals would have missed the pages, because a page can answer a refusal itself | We read the code of the pages before we built it | The check is now in the one place that every answer passes | `test_sec06_a_page_that_answers_a_refusal_itself_is_recorded_too` |
| **Open:** the database's own log held our test text | We searched PostgreSQL's log for an invented marker | **Nothing yet.** See below | No test |

**The database log.** Our application's log was clean, and SEC07 checks that. But when PostgreSQL refuses a row, its default setting writes the whole row to the server's log. That row can include a note or a follow-up. This happens only when a database rule stops a save, which should be rare. The application cannot change this, because the setting belongs to the database administrator. We tried `log_error_verbosity = terse` in a temporary database, and the text was no longer in the log. That setting also hides other details that help to find a fault, so the administrator must choose.

## Not run

| Check | Why |
|---|---|
| Independent security review | Nobody has done one. See the [review record](review-record.md) |
| Real sign-in, shared use, or access from another computer | Not built, and we did not open the application to a network to test it |
| Resistance of an AI model to hidden instructions | No model is connected |
| Many requests at once, or a very long list of refusals | No limit exists, and nobody has agreed what to expect |
| Deleting one packet, backup, and restore | Not built |
| Known problems in the installed packages | Not scanned |
| Cases written by someone else, and tasks with people | Nobody has done them yet |
| Containers, macOS, Linux, and screen readers | Not available for this run |

These results describe the cases above, on one computer, with practice users. They do not show that the application meets a law or a standard, or that it is ready for real records.
