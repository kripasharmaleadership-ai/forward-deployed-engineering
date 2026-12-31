# Chapter 6: When AI Can Act

*Set Limits on Agents*

Nina wants help with follow-ups: asking someone for the evidence that is missing. In this exercise you decide what the assistant may do, and what it must never do. Then you use a small version that records a follow-up and sends nothing.

**You need:** Chapter 6 and a text editor for Part A, which takes about an hour. Part B takes another hour and needs the [Chapter 5 application](../ch05/README.md#start-it). You do not need an AI account.

**You will practise:** choosing the simplest design that works, connecting an approval to exact words, and testing what happens when an action is late, repeated, or no longer needed.

## Part A: Decide what may happen

Copy the [templates](templates/) folder to a place of your own. Use REQ-103 and its gaps. Finish each file before you open Arjun's version.

| Step | Question to answer | Template | Arjun's version |
|---|---|---|---|
| 1 | What problem does the action solve, and do we need an agent? | [Action brief](templates/action-brief.md) | [Action brief](worked-example/action-brief.md) |
| 2 | What may each operation do, and what must it refuse? | [Tool contracts](templates/tool-contracts.md) | [Tool contracts](worked-example/tool-contracts.md) |
| 3 | What does a person approve, and what cancels that approval? | [Approval and recovery](templates/approval-and-recovery.md) | [Approval and recovery](worked-example/approval-and-recovery.md) |
| 4 | How will we know that the limits work? | [Evaluation plan](templates/action-evaluation-plan.md) | [Evaluation plan](worked-example/action-evaluation-plan.md) |

## Part B: Use the simulated queue

A **follow-up** here is one question, about one gap, for one role. When it is approved, the application adds it to a list on your computer. **No message is sent to anyone.** There is no AI model and no agent.

```mermaid
flowchart TD
    A[Analyst chooses a gap] --> B[The application writes a proposal]
    B --> C{Is the text right?}
    C -->|No| D[Change it. This makes a new version]
    D --> C
    C -->|Yes| E[Approve this exact version]
    E --> F[Ask to record it]
    F --> G{Check again: approval, time, permission, evidence}
    G -->|Something changed| H[Record nothing and explain why]
    G -->|All good| I[Add one item to the local list]
```

Recording a question does not answer it. The gap stays open and the packet does not change.

### Start it

Work in the main project folder, with your environment active. If the application is running, stop it with Ctrl+C. Your packets are kept.

```bash
asteria setup
asteria web
```

Open <http://127.0.0.1:8000>. If you have not imported the invented records yet, run `asteria sync` before `asteria web`.

### Journey: ask about one gap

1. As **Nina**, open REQ-103 and choose **Follow-ups for these gaps**.
2. Prepare a follow-up for the service confirmation. Who is it for? Can you change that?
3. Approve version 1. Read what will happen, and what will not. **Do not record it yet.**
4. Change one word and save. What happened to the approval?
5. Approve version 2 and record it. Open the **Follow-up queue**.
6. Open REQ-103 again. Is the gap closed?

### Make it fail

Write down what you expect before each step. If a follow-up already exists for the gap, cancel it first.

| Condition | How to try it | What to look for |
|---|---|---|
| The text changes after approval | Open an approved follow-up in two tabs. Change the text in one, then record in the other | It is refused, and the queue is empty |
| Someone clicks twice | Double-click **Record the simulated follow-up** | One item in the queue |
| A colleague asks the same thing | Choose the second analyst in team A and open the same page | A link to the first follow-up, and no button to start another |
| The evidence changes | Approve a follow-up. In another tab, prepare a draft packet for REQ-103 and leave out REC-301. Then record | It is refused, and the queue is empty |
| A reviewer opens it | Choose the reviewer | They can read it, but there are no buttons |
| Another team opens it | Choose the analyst in team B and use the same address | The same answer as for a page that does not exist |

Waiting 24 hours or stopping the process at the right moment is hard to do by hand. The tests do it:

```bash
pytest tests/integration/test_follow_ups.py -v
```

Find the tests whose names contain `act02`, `act04`, and `act07`. What does each one look for in the database?

Record what you ran in your evaluation plan. Then compare it with the [project's own run](worked-example/action-evidence.md).

## Look inside

| File | What it does |
|---|---|
| [domain/follow_up.py](../../src/asteria/domain/follow_up.py) | The first wording, the permitted roles, and the limits |
| [services/follow_ups.py](../../src/asteria/services/follow_ups.py) | Propose, change, approve, record, and cancel |
| [0003_create_follow_up_tables.py](../../src/asteria/storage/migrations/versions/0003_create_follow_up_tables.py) | The database refuses an item without an approval of that version |
| [test_follow_ups.py](../../tests/integration/test_follow_ups.py) | The tests for every rule in the evaluation plan |

**Try a change:** in your copy, open `services/follow_ups.py` and delete the line that starts with `self._recheck_approver(`. Run the tests. Which one notices? Undo the change when you finish.

## Check your work

Ask someone to read your four files. Then ask them:

1. What will happen when Nina presses the button? What will not?
2. Nina changes one sentence after approving. What must she do now?
3. The answer is lost, and Nina tries again. How many items are there?
4. What result would make you choose an agent instead?

Finish with [Test your judgement](test-your-judgement.md).

## If something goes wrong

| Message | What to do |
|---|---|
| `The database needs the newer tables` | Run `asteria setup` |
| The second analyst in team A is refused | Run `asteria setup`, which adds this user |
| "Someone has already started a follow-up for this gap" | Open the existing one. Cancel it if you want a new one |
| A problem that is not here | See the [Chapter 5 list](../ch05/README.md#if-something-goes-wrong) |

## What is still open

No model writes the text, and no agent has been compared with this workflow. Nobody has measured whether the queue saves Nina time. The real owner of each gap has no confirmed name or address, so nothing here is ready to send a message.

The team also agreed on a **new review cycle** for evidence that arrives after a review. It has a [decision record](../../docs/decisions/0014-a-new-linked-review-cycle.md) but **no code yet**.

Chapter 7 asks how to turn these promises into evidence that you can repeat.
