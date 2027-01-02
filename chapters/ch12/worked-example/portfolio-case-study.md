# Portfolio case study: the companion project

*An example for the whole project. **The part about you is empty, and only you can fill it in.***

**In two sentences:** this is a local application that helps an analyst prepare evidence for a reviewer, built with invented records. It shows gaps and never decides a claim. It has no AI model, no sign-in, and no production deployment.

- **Original project:** [Forward Deployed Engineering](https://github.com/kripasharmaleadership-ai/forward-deployed-engineering) by Kripa Shankar Sharma, MIT licence, built with the help of Claude Code
- **Version:** commit `8f17949`
- **Start:** the [setup](../../ch04/README.md#set-it-up), and then [two journeys](../../ch05/README.md#part-b-use-the-first-version)

## The problem

Nina prepares packets of records and policies. Some come back because the reviewer cannot see why a policy version applies. Others wait because a date was never confirmed.

The first idea was to make the date a required field. That would only force people to invent a date. So the real problem is to **make missing evidence visible**, and to show who can supply it.

**The system never decides** a claim, a policy exception, or a missing fact.

*Nina and Asteria are fictional. Nobody was interviewed.*

## My part

- **I read or studied:**
- **I ran or reproduced:**
- **I changed:**
- **I observed with other people:**
- **Made by others, or with an AI assistant:** everything else on this page

## One decision: what an approval means

An analyst can approve a question to a colleague before it is recorded.

| Option | Helps | Costs |
|---|---|---|
| The approval stays valid after a small edit | Less work | Nobody has approved the new words |
| **The approval belongs to one exact text** | People know what they approved | After every edit, they approve again |
| An agent decides which edits matter | Flexible | Difficult to test and to explain. The workflow does not need it |

The project chose the second option. It also stops a follow-up when the evidence changes, even if the change is harmless. That costs extra work on purpose. See [0013](../../../docs/decisions/0013-approval-belongs-to-one-exact-text.md) and [0012](../../../docs/decisions/0012-fixed-workflow-instead-of-an-agent.md).

**We would choose differently if** people approve again without reading, and we can describe with rules which changes are harmless. Nobody has measured either.

## One failure

The health check was green, and five of eight requests failed after a database restart. All tests passed, because no test restarted the database. The correction was small. The lesson was larger: check the **user's journey**, and not only the process. See [the report](../../ch09/worked-example/rehearsal-report.md#the-green-light-was-wrong).

**Try a known weakness yourself:** [R1](../../ch11/worked-example/open-risks-and-exit.md#r1-checked-can-hide-a-source-that-is-still-broken) needs three commands. It is not corrected.

## Evidence

Nine claims have a source, and six have none yet. All are in the [evidence register](evidence-register.md).

## Limits

- **Not run:** any task with people, the comparison with work by hand, an independent security review, and the maintainer exercise
- **Not established:** time saved, money saved, or use by a real team
- **Not built:** sign-in, hosting, a live model, real messages
- **Next useful evidence:** one person who did not build it follows the [maintainer exercise](../../ch11/worked-example/maintainer-exercise.md). Another feature would not answer that question
