# Maintainer exercise: the task sheet

**Status: NOT RUN.** This page is for the maintainer. Your observer has another page. Please do not open it, because it has the answers.

You are not being tested. We are testing if our documents, our access, and our system are good enough without their authors. You may stop at any time.

- **You may use:** every document in this repository except the observer guide, and a search engine
- **You may do:** read anything, run `asteria status`, `asteria sync`, and the two checks below, and use the pages as Nina
- **Ask first:** anything that deletes or replaces work, such as `asteria reset` or a restore
- **Stop if:** you see something that looks like real data, or you are not sure that this is the practice database
- **Ask for a hint** whenever you want. We write it down, and it helps us

```bash
asteria status
python operations/journey.py
python operations/compare.py --save before.json
```

The first two do not change any work. The journey makes one request that must be refused, and the application records that refusal. The third one saves only counts and hashes. Use it before you repair something.

## Task 1: the source (three cases)

Start with the [runbook](../../ch09/worked-example/incident-runbook.md). Your observer prepares each case and then says:

- **Case A:** "Nina cannot submit REQ-104. She asks if the records are missing."
- **Case B:** "It happened again. Nina has a draft with a note, and she is worried about it."
- **Case C:** "The import failed again this afternoon."

For each case:

1. Say what you know, and what you do not know yet.
2. Write one message to Nina. Use only facts that you have checked.
3. Do what the runbook allows, or stop and say who must decide.
4. Show that it is over, or say why it is not.

## Task 2: a small change

Work in your own branch. The proposal is [P2](../../ch10/worked-example/proposed-changes.md#p2-say-not-checked-yet-and-not-no-longer-available): after an import that never finished, a page says that content is "no longer available to you", although it was never there.

**Before you write code,** agree these with your observer:

- What does the page say now? Show it.
- What should it say?
- What must stay true? Write this down in your own words.

**Then** make the change, and show:

- the page before and after
- the case where somebody's access really was removed
- which checks you ran, and why you chose them
- how you would take the change back

You may decide that the change should not be made like this. Explain why. That also finishes the task.

## Task 3: explain

1. What did you do that worked, and how do you know?
2. What did a failure **not** prove?
3. Which decision is not yours? Who makes it, and how do you reach them?

## Result

| | Task 1 A | Task 1 B | Task 1 C | Task 2 | Task 3 |
|---|---|---|---|---|---|
| Stage: assisted or independent | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| Outcome | | | | | |
| Hints | | | | | |
| Documents used | | | | | |
| Gap, and its next owner | | | | | |

- **Maintainer, observer, version, and environment:**
