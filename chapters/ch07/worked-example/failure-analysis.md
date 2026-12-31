# Failure analysis log

*These are real failures in this project's code. The records are invented.*

"Detection" is how we found it. "Regression check" is what fails if it comes back. "Corrected" means that both exist.

| ID | What a person would experience | Detection | Correction | Regression check | Status |
|---|---|---|---|---|---|
| F-01 | Times said "UTC" but showed the computer's local time | Reading one API answer | The database connection always uses UTC | `test_times_are_in_utc_near_midnight` | CORRECTED |
| F-02 | The history said "With the reviewer" where it should say "Submitted" | A scripted browser run | Actions have their own labels | `test_journeys_1_and_3_in_the_pages` | CORRECTED |
| F-03 | A packet was "complete" although two records showed different service dates | Case DEV-16 | The date becomes disputed, and no policy is chosen | DEV-16, `test_evidence_rules.py` | CORRECTED |
| F-04 | One impossible date stopped every draft | Case DEV-17 | The packet is partial and says who can help | DEV-17, `test_dates.py` | CORRECTED |
| F-05 | A received date could be shown as the service date, if it was written differently | BAD-05 to BAD-07 | More date forms are read | BAD-05 to BAD-07 | CORRECTED |
| F-06 | A draft could say "should be approved" or "not eligible" | BAD-09, BAD-10 | Decision words are refused | BAD-09, BAD-10 | CORRECTED for these words. Other wording can pass |
| F-07 | A follow-up stopped, and the page gave advice about a packet draft | Looking at a picture of the page | Each refusal has its own advice | WF-05, WF-07, `test_act03_other_changed_evidence_needs_a_fresh_look` | CORRECTED |
| F-08 | A colleague was told to approve text that could not be approved again | Reading all the messages after F-07 | The advice says to save the text first | WF-18, `test_a_colleague_can_continue_after_the_approver_loses_permission` | CORRECTED |
| F-09 | A colleague cancelled a follow-up, and Nina was told to approve it | Case WF-12 | It says that it was cancelled, and how to start again | WF-12, `test_a_cancelled_follow_up_is_not_offered_for_approval` | CORRECTED |
| F-10 | New evidence arrived after a review, and Nina was only told to reload | Case WF-08 | The message and the page say what happens to the packet, and whom to tell | WF-08, `test_new_evidence_after_a_review_changes_nothing_and_says_what_to_do` | **PARTLY CORRECTED** |

F-10 is only partly corrected. The advice is now honest, but Nina still has to handle the new evidence outside the application. The new review cycle has not been built.

F-09 and F-10 broke no rule about data. Nothing wrong was stored. Only the advice was wrong.

## Closer look: the messages that misled

**What happened.** Nina approves a follow-up. The evidence changes, and she tries to record it. The application correctly refuses. Then it says:

> "Prepare the draft again, check the gaps, and then submit."

She is not working on a packet. If she follows this advice, the follow-up stays stopped.

**Why it happened.** The follow-up used an error that was written for packets. The error code was right, and its advice came with it.

**Why no test found it.** The tests checked the error code and the stored data. Both were right. Nobody had asked whether the advice was possible to follow.

**What we did, in order:**

| Step | What it did | What it did not do |
|---|---|---|
| Detection | We looked at one picture of the page | It did not show whether other messages were wrong |
| Correction | We read every follow-up message and changed the ones that did not fit | It was still our own opinion of what is clear |
| Regression check | Tests and workflow cases now check the advice | They look for words. They cannot tell whether a person understands them |

Later, the workflow cases checked the advice in more situations and found F-09 and F-10. The first correction had not found every problem.

**What is still unknown.** No person has read these messages in a real task. The [worksheet](../templates/human-review-worksheet.md) has them ready.

## Mistakes in the evaluation itself

| ID | What was wrong | How we know | Correction |
|---|---|---|---|
| E-01 | WF-22 used an action key that was shorter than the API permits. The application was right to refuse it | The answer was `INVALID_INPUT`, not a failure to save | The key is longer. The expected result did not change |
| E-02 | The first evaluation tool left a database connection open, so it could not delete its temporary database | The run stopped with an error | The connection is closed |

A failed case is a question. It does not prove that the application is wrong.

## What the log shows

- None of these ten failures was found first by the automatic tests. That does **not** mean that the tests are useless. Problems that tests stopped during development are not in this log.
- Four entries came from packet cases and bad drafts, two from workflow cases, three from reading pages and answers, and one from a browser script.
- The assistant that built the application did all of that reading. A person has not.

## Known limits that are not corrected

| Limit | Evidence |
|---|---|
| A real quote beside an unrelated statement can pass | BAD-13 |
| A statement that makes an unresolved case sound finished can pass | BAD-14 |

A reviewer must find these.
