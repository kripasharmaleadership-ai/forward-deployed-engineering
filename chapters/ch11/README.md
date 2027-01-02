# Chapter 11: Leave Without Leaving a Dependency

*Handoff and Reuse*

"The source check failed. Should I restart the application?" Meera has the runbook open, and she still asks Arjun. The commands are there. Who may decide is not. In this exercise you prepare a handoff that another person can test, and you find out what they still need from you.

**You need:** Chapter 11 and a text editor for Part A, which takes about 90 minutes. Part B takes about two hours. It needs the [Chapter 4 setup](../ch04/README.md#set-it-up) and **a second person who did not build the application**. You do not need a cloud account or an AI account.

**You will practise:** naming a responsibility before a person, watching without helping, and testing an idea for reuse before you copy the code.

> [!IMPORTANT]
> **No other person has done this exercise yet.** The builders tried the commands. That does not show that anyone else can use them. The application is a local practice system with invented records. It has no sign-in, no support service, and no production environment.

## Part A: Prepare

Copy the [templates](templates/) folder to a place of your own. Finish each file before you open Arjun's version.

| Step | Question to answer | Template | Arjun's version |
|---|---|---|---|
| 1 | Who decides what, and who answers when that person is away? | [Ownership and support](templates/ownership-and-support.md) | [Ownership and support](worked-example/ownership-and-support.md) |
| 2 | What will the next person do without you? | [Maintainer exercise](templates/maintainer-exercise.md) | [Maintainer exercise](worked-example/maintainer-exercise.md) |
| 3 | What can change, and who notices? | [Maintenance register](templates/maintenance-register.md) | [Maintenance register](worked-example/maintenance-register.md) |
| 4 | What may another team use, and what must it decide again? | [Reuse decision](templates/reuse-decision.md) | [Reuse decision](worked-example/reuse-decision.md) |
| 5 | Which risks and access stay behind? | [Open risks and exit](templates/open-risks-and-exit.md) | [Open risks and exit](worked-example/open-risks-and-exit.md) |
| 6 | What exactly does the other team accept? | [Handoff acceptance](templates/handoff-acceptance.md) | [Handoff acceptance, NOT RUN](worked-example/handoff-acceptance.md) |

Do not write new recovery instructions. The [Chapter 9 runbook](../ch09/worked-example/incident-runbook.md) is the only one.

## Part B: Let someone else do it

You need two people:

- The **maintainer** gets the [maintainer exercise](worked-example/maintainer-exercise.md) and the normal documents of the project. This is not a memory test.
- The **observer** gets the [observer guide](worked-example/observer-guide.md). It has the preparation commands and the answers, so the maintainer must not read it.

> [!CAUTION]
> The preparation deletes **every practice packet** in the database `asteria`. Look at `asteria status` first, and check that nobody needs the work. Never do this on a shared system.

There are three stages. Write down which one you did:

1. **Demonstrated.** You do it, and the maintainer watches.
2. **Assisted.** The maintainer does it, and you help. Record every hint.
3. **Independent.** The maintainer does it with the normal documents and no hints.

Only the third stage shows that the handoff works. Stopping at the limit of their authority is a good result, also in the third stage.

**If nobody is available,** read both files, try the commands, and write **NOT RUN** in the record. If you built it, or you have read the answers, you are not the receiving maintainer.

### Look at the same failure twice

You can do this part alone. It shows why "the source failed" is not enough information:

```bash
asteria reset --confirm asteria
asteria setup
asteria sync --simulate outage
asteria status
asteria sync
asteria sync --simulate outage
asteria status
```

The code is `SOURCE_UNAVAILABLE` both times. Which words in the two results are different? What can Nina do in the second case that she could not do in the first? Then run `asteria sync` once more, so that the practice source is checked again.

### Ask the second team a question

Read the invented [purchasing cases](worked-example/reuse-decision.md#invented-cases). For each one, write down what Asteria would do, and what the purchasing team needs. Do this before you look at any code.

## Look inside

| File | What it shows |
|---|---|
| [packets.py](../../src/asteria/services/packets.py) | `submit` contains Asteria's rule about confirmed gaps |
| [evidence.py](../../src/asteria/domain/evidence.py) | `REQUIRED` lists the records that Asteria needs |
| [sync.py](../../src/asteria/services/sync.py) | Where an import continues, and what "checked" means |
| [Runbook](../ch09/worked-example/incident-runbook.md) | The steps, and when to ask for help |

**Try a question:** what does `checked` in `asteria status` promise? Does it mean that every stored document still matches the source? Look for your answer in `sync.py`, and then read [risk R1](worked-example/open-risks-and-exit.md#r1-checked-can-hide-a-source-that-is-still-broken).

## Check your work

Ask the maintainer to explain:

1. One action that worked, and how they know
2. One failure, and what it did **not** prove
3. One decision that they may not make

Then ask yourself: in how many rows does your own name appear? Finish with [Test your judgement](test-your-judgement.md).

## If something goes wrong

| What happens | What to do |
|---|---|
| The maintainer asks you what to do | First ask what the runbook says. Then give the smallest hint, and record it |
| The runbook is wrong | Stop the clock. Correct the page, and repeat the task on another day |
| `asteria status` ends with exit code 1 | This is correct when the documents are not checked |
| `FAIL  the application did not answer` | `operations/journey.py` needs a running application. Start `asteria web` in another terminal |
| `operations/compare.py` reports `refusals` and `sync_state` | This is expected. The journey check records its own refused request, and every import updates its state |

## What is still open

Nobody has accepted the system, and the backup contact has no name. Chapter 12 asks how to talk about work like this: clearly, and without hiding what is unfinished.
