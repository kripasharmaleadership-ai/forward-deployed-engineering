# Decision log: this project

*These are real decisions about this project. The project owner made them on 31 December 2026, after seeing the options. They are not a security approval.*

## Decided

| Question | Decision | Reason | Look at it again when |
|---|---|---|---|
| May someone review a packet that they submitted, after a change of role? | **No.** This includes every earlier revision. There is no exception. See [0015](../../../docs/decisions/0015-another-person-reviews.md) | A review is a second look | A team has only one reviewer |
| Access is removed while an item is being recorded. Which one counts? | **The one that is saved first.** See [0016](../../../docs/decisions/0016-the-first-saved-change-wins.md) | It is clear, and we can test it | Another system decides who has access, or a real message can be sent |
| Do we record refused attempts? | **Yes:** who, what kind of action, and when. No content, and the person still sees "not found". See [0017](../../../docs/decisions/0017-record-refusals-without-content.md) | We can notice a problem without making another copy of the data | Someone owns the list and its period |

## Still open

| Question | What happens today | Who can decide | What waits for it |
|---|---|---|---|
| Who is the security reviewer? | The field is blank | Project owner | Any claim that a review took place |
| Who owns each copy, and how long is it kept? | Everything stays until `asteria reset` | Privacy, legal, and records owners | Real records |
| May someone review a packet if they wrote its note or draft, but did not submit it? | It is allowed after a change of role. The history shows who did what | Workflow owner | Nothing in local practice |
| Should the database log leave out refused rows? | The default setting includes them | Database administrator | Real records |
| Should the new review cycle be built? | [Not built](../../../docs/decisions/0014-a-new-linked-review-cycle.md) | Project owner | Evidence that arrives after a review |
| Is a record number enough as a "service confirmation reference"? | Nothing checks for another reference | Policy owner | A correct "complete" result for 2026 packets |
| What result is good enough for usability and value? | [Not set](../../ch07/worked-example/evaluation-plan.md#questions-for-the-owner) | Project owner | The Chapter 7 sessions |
