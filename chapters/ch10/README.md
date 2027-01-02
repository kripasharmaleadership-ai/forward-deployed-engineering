# Chapter 10: Nobody Uses It

*Turn Delivery into Adoption*

Nina finishes a packet in the application. Then she opens the old spreadsheet and writes the same status again, because the reviewer looks there. In this exercise you find out why work happens outside your tool, plan a small trial, and decide what your numbers allow you to say.

**You need:** Chapter 10 and a text editor for Part A, which takes about 90 minutes. Part B takes about an hour. It needs the [Chapter 4 setup](../ch04/README.md#set-it-up), and it is better with a second person. You do not need a cloud account or an AI account.

**You will practise:** watching a whole task, teaching limits and not only buttons, choosing a denominator, and deciding with incomplete evidence.

> [!IMPORTANT]
> **Nobody has taken part in a trial of this project.** There are no adoption results, no time savings, and no financial benefit to report. Files and numbers marked **INVENTED** only teach the method. Use the application with invented records on your own computer. It has no sign-in.

## Part A: Prepare

Copy the [templates](templates/) folder to a place of your own. Finish each file before you open Arjun's version.

| Step | Question to answer | Template | Arjun's version |
|---|---|---|---|
| 1 | What do we want to find out, and when do we stop? | [Adoption experiment](templates/adoption-experiment.md) | [Adoption experiment](worked-example/adoption-experiment.md) |
| 2 | Can people explain the limits, and not only click? | [Teaching guide](templates/task-teaching-guide.md) | [Teaching guide](worked-example/task-teaching-guide.md) |
| 3 | Why does work happen somewhere else? | [Friction log](templates/friction-log.md) | [Friction log](worked-example/friction-log.md) |
| 4 | A percentage of which work? | [Measurement dictionary](templates/measurement-dictionary.md) | [Measurement dictionary](worked-example/measurement-dictionary.md) |
| 5 | What may we say, and who decides? | [Outcome review](templates/outcome-review.md) | [Outcome review, NOT RUN](worked-example/outcome-review.md) and an [INVENTED one](worked-example/outcome-review-invented.md) |

Do not write a new baseline or a new comparison. Use the [Chapter 2 baseline plan](../ch02/worked-example/baseline-plan.md) and the [Chapter 7 comparison protocol](../ch07/worked-example/comparison-protocol.md).

## Part B: Try it

### 1. Look at the queue as two people

These commands delete **every practice packet** in the database `asteria`. Check that nobody needs them. Then work in the main project folder, with your environment active:

```bash
asteria reset --confirm asteria
asteria setup
asteria sync
asteria web
```

1. Open <http://127.0.0.1:8000> as **Nina**. Draft REQ-104 and submit it. Draft REQ-103, but do not submit it.
2. Look at the list of requests.
3. Change to the **reviewer in team A**, and look at the same list.

What can the reviewer see about REQ-103? If you were the reviewer, would you still open the spreadsheet? Compare your answer with the [friction log](worked-example/friction-log.md#f1-the-reviewer-cannot-see-that-work-has-started).

### 2. Teach one person

Ask someone who did not build the application. Use the [teaching guide](worked-example/task-teaching-guide.md). It has four tasks: a complete packet, a gap, a change, and a source that nobody can check. Write down what they say, and every time you help.

If nobody is available, do the tasks yourself and write **NOT RUN** in the record. You already know the answers, so you are not a participant.

> [!WARNING]
> The teaching tasks use the same requests as the Chapter 7 comparison. A person who did this lesson cannot take part in that comparison.

### 3. Count the same work in four ways

This needs Python only. It uses no database.

```bash
python evaluations/outcomes.py chapters/ch10/worked-example/invented-adoption.csv
```

The sheet has 43 invented tasks. Before you read the result, open the sheet and write down your own adoption percentage. Then answer:

1. Which result is 75%, and which is 60%? Which one would a sponsor quote?
2. One task was blocked because the source was unavailable. Why is it still counted?
3. Why does the program refuse to give a time?

**Try a change:** copy the file, and delete the rows that did not finish. What happens to the completion rate? Nobody worked better.

### 4. See an average mislead

```bash
python evaluations/outcomes.py chapters/ch10/worked-example/invented-case-mix.csv
```

The new method has a higher average, 12 minutes against 11. But it is faster for simple cases, and also for difficult ones. Find the reason in the output. Then explain why even the fair comparison does not prove that the tool helped.

### 5. Record real work, if you have people

Copy the [blank task sheet](templates/task-record.csv) to a folder **outside the repository**. Write `OBSERVED` in the first column, and one row for each task. Use codes such as P1, never names. Leave a cell empty if nobody recorded the value. The [dictionary](worked-example/measurement-dictionary.md#the-task-sheet) explains every column.

## Look inside

| File | What it does |
|---|---|
| [outcomes.py](../../evaluations/outcomes.py) | Counts a task sheet, and refuses rows that contradict themselves |
| [test_outcomes.py](../../tests/unit/test_outcomes.py) | Checks the arithmetic against the numbers in the chapter |
| [Proposed changes](worked-example/proposed-changes.md) | Three ideas for the application. **None of them is built** |

Passing tests show that the program counts correctly. They do not show that anyone uses the application.

## Check your work

Give your outcome review to someone who wants good news. Then ask:

1. What did we find out, and about how many people?
2. What would make us stop?
3. Who decides, and when?

If they answer with a percentage and no denominator, write it again. Finish with [Test your judgement](test-your-judgement.md).

## If something goes wrong

| Message | What to do |
|---|---|
| `Nothing was counted`, then `The columns must be` | The first line changed. Copy it from the blank sheet. Some spreadsheet programs save with semicolons, so choose commas |
| `appears more than once` | Use one row for each task. A second attempt is not a new task |
| `needs a reason` | The task was excluded, not started, or not finished. Write a short reason without personal details |
| `invented and observed rows are mixed` | Keep them in separate files |
| `NOT RUN. The sheet has no rows.` | This is correct for the blank sheet |

## What is still open

Nobody has agreed who owns the status record, who takes part, or who decides. Chapter 11 asks what happens when Arjun leaves: who checks whether this is still working?
