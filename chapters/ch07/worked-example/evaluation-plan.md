# Evaluation plan: Arjun's version

*The people are fictional. The cases, gates, and results in this project are real.*

- **What we are evaluating:** the local application with invented data, after the simulated follow-up queue was added
- **What decision this will support:** may other people try it with invented data?
- **Who will make that decision:** the project owner. No decision is recorded yet

| Question | Evidence that can answer it | Good enough | Would stop us | Status |
|---|---|---|---|---|
| **Is it correct?** | Labelled cases, tests, and held-out cases | Every gate in the scorecard passes | Restricted content is shown, an unapproved item is recorded, or a gap disappears | Development cases measured. Held-out cases **NOT RUN** |
| **Is it usable?** | People do six tasks without help | *Proposed:* nobody believes that a message was sent or a claim was approved, and every task has a next step that people can find | One person believes either of these | **NOT RUN** |
| **Is it useful?** | The same kind of work, by hand and with the application | *Not agreed.* The owner must decide what difference matters | More mistakes, even if the work is faster | **NOT MEASURED** |

The first answer cannot replace the others. An application can follow every rule and still confuse Nina.

## What exists, and what each part tells us

| Evidence | Asks | Cannot tell us |
|---|---|---|
| [Tests](../../../tests/) | Does the code follow our rules? | Whether the rules are right |
| [Packet cases](../../../evaluations/cases/development.json), DEV | Does a packet match what a careful person expects? | Anything about cases that we did not think of |
| [Workflow cases](../../../evaluations/cases/workflow.json), WF | Is the right thing stored after a delay, a repeat, or a failure, and does the advice fit? | Whether people understand the advice |
| [Bad drafts](../../../evaluations/cases/bad-drafts.json), BAD | Does the application refuse a wrong draft? | Whether a real model would write one |
| [Rubric](../../../evaluations/rubric.md) | Does each quote support its statement? | Nothing yet. Nobody has used it |
| [Human-review worksheet](../templates/human-review-worksheet.md) | Can people understand it and finish a task? | Nothing yet. Nobody has done it |
| [Comparison protocol](comparison-protocol.md) | Does it save effort or prevent mistakes? | Nothing yet. Nobody has done it |

## Workflow cases

| Group | Cases | Example |
|---|---|---|
| Ordinary | WF-01 to WF-03 | A packet is returned, corrected, and reviewed |
| Missing or changed evidence | WF-04 to WF-08 | The missing record arrives after approval |
| Stale approval | WF-09 to WF-12 | Nina waits 25 hours |
| Duplicate | WF-13 to WF-17 | Two analysts ask the same question |
| Permission | WF-18 to WF-20 | Nina loses her role after she approves |
| Recovery | WF-21 to WF-25 | The answer is lost and the application restarts |

Each case has an expected result, a reason, and the requirement it comes from. It uses the public API, and then looks at what was stored. The tests are separate files and use the code directly.

**These are development cases.** The expected results were written before the first run, but the same assistant had already written and read the application. It suspected two of the failures while it was writing the cases. That is useful for finding problems. It is not independent evidence.

## What we will not claim

- That the application is easy to use
- That it saves time or prevents mistakes
- That an AI model would behave this way
- That anyone independent has reviewed it
- That these cases show how often a problem happens

## Questions for the owner

| Question | What happens today | Why it matters |
|---|---|---|
| May someone review a packet that they submitted, if their role changes? | It is allowed. We tried it | The requirements do not say. Many teams want a second person. **Answered later:** no, see [decision 0015](../../../docs/decisions/0015-another-person-reviews.md) |
| Policy version 2 asks for the "service confirmation reference". Is the record number enough? | The packet shows the record number, and nothing checks for another reference. It is called complete | If the policy owner means something else, 2026 packets could be called complete too early |
| What result is good enough for usability and value? | Not set | It must be agreed before anyone sees a result |
| Should the new review cycle be built? | Not built. The analyst is told to ask the team lead | See [decision 0014](../../../docs/decisions/0014-a-new-linked-review-cycle.md) |
