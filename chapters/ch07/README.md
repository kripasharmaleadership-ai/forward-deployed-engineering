# Chapter 7: A Good Demo Is Not Enough

*Prove the System Works*

The demonstration went well and the tests pass. Does that mean the application is ready? In this exercise you ask three separate questions, and you answer each one only with evidence that fits it.

| Question | Who can answer it | Status in this project |
|---|---|---|
| **Correct:** does it follow the right rules and keep the right state? | Labelled cases and tests | [Measured](worked-example/results-report.md) with invented data |
| **Usable:** do people understand it and take the right next step? | People who try it without help | **NOT RUN** |
| **Useful:** does it save effort or prevent mistakes? | A fair comparison with work by hand | **NOT MEASURED** |

**You need:** Chapter 7 and a text editor for Part A. Part B needs the [Chapter 6 application](../ch06/README.md#start-it). Part C needs two or more other people. You do not need an AI account.

**You will practise:** writing the expected result first, learning from a failed case, and stopping before a claim that nobody has tested.

## Part A: Decide what would count as proof

Copy the [templates](templates/) folder to a place of your own. Finish your plan before you open Arjun's version.

| Step | Question to answer | Template | Example |
|---|---|---|---|
| 1 | What must be true, and what result would stop us? | [Evaluation plan](templates/evaluation-plan.md) | [Arjun's plan](worked-example/evaluation-plan.md) |
| 2 | What failed, how was it found, and will we notice next time? | [Failure log](templates/failure-log.md) | [The project's log](worked-example/failure-analysis.md) |

## Part B: Test whether it is correct

```bash
asteria setup
python evaluations/run.py --name my-run
```

This takes about a minute and uses a temporary database, so your packets are safe. Open `evaluations/reports/my-run.md`.

1. Read the [first run](../../evaluations/reports/ch07-first-run.md). All 228 tests passed. Which workflow cases failed?
2. For each one, decide: was the application wrong, or was the case wrong? Then read the [failure log](worked-example/failure-analysis.md).
3. Open [workflow.json](../../evaluations/cases/workflow.json) and read WF-12. Which part checks the stored result, and which part checks the advice?
4. In your own copy, write one new case. Write the expected result and the reason **before** you run it.

**Try a change:** in your copy, open `src/asteria/services/follow_ups.py` and change `if self._clock() >= shown.expires_at:` to `if False:`. Run the evaluation again. Which case notices? Undo the change.

### Write held-out cases for someone else

The people who build an application also choose the cases they think of. Ask someone who did not build yours to use the [held-out form](../../evaluations/heldout-template.json). They should not run the application first. The [evaluation guide](../../evaluations/README.md#add-held-out-cases) explains how. The form covers packet content, not follow-ups.

## Part C: Ask people

Passing cases cannot tell you whether a message makes sense. Use invented records only, and never write down a person's name.

| Activity | Time for each person | File |
|---|---|---|
| Watch someone do six tasks without help | 30 to 40 minutes | [Human-review worksheet](templates/human-review-worksheet.md) |
| Compare work by hand with the application | 40 to 60 minutes | [Protocol](worked-example/comparison-protocol.md), [record sheet](templates/comparison-record.md), [paper pack](manual-pack.md) |

The [answer key](answer-key.md) is for the person who runs the session. **Do not show it to the people taking part.**

If you cannot find anyone, leave the results empty and write NOT RUN. An empty sheet is honest. An invented result is not.

## Check your work

Give your report to someone who was not involved. Then ask:

1. Which of the three questions have we answered?
2. Which result would have made us stop?
3. Who wrote the cases, and what had they already seen?
4. Which sentence in the report could a sponsor misunderstand?

Finish with [Test your judgement](test-your-judgement.md).

## If something goes wrong

| Message | What to do |
|---|---|
| `REVISE` | A gate failed. Open the scorecard and read the differences |
| The tests for a file did not run | Check that `pytest` works, and that the database is running |
| A problem that is not here | See the [Chapter 6 list](../ch06/README.md#if-something-goes-wrong) |

## What is still open

Nobody has done Part C, and nobody has written held-out cases. Four [questions for the owner](worked-example/evaluation-plan.md#questions-for-the-owner) have no answer. No AI model was tested.

Chapter 8 looks at security, compliance, and human control.
