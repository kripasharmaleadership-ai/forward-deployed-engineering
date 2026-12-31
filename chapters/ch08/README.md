# Chapter 8: Trust Has Boundaries

*Security, Compliance, and Human Control*

A security reviewer asks, "Can another team get Nina's packet?" The answer "it is secure" helps nobody. In this exercise you find out what is protected, what is not, and who must decide about the rest. Then you put the evidence in a pack that someone else can challenge.

**You need:** Chapter 8 and a text editor for Part A, which takes about an hour. Part B takes about another hour and needs the [Chapter 6 application](../ch06/README.md#start-it). You do not need an AI account.

**You will practise:** drawing where trust changes, testing a refusal properly, and leaving a decision blank until the right person makes it.

> [!IMPORTANT]
> This is local practice with invented data. Anyone at your computer can choose any practice user, so this is **not a sign-in**. Do not share the application on a network to test it, and never use a real password or record as test data.

## Part A: Build the review pack

Copy the [templates](templates/) folder to a place of your own. Finish each file before you open Arjun's version.

| Step | Question to answer | Template | Arjun's version |
|---|---|---|---|
| 1 | Who and what do we trust, and where does that change? | [Trust map](templates/trust-boundary-map.md) | [Trust map](worked-example/trust-boundary-map.md) |
| 2 | Who may do what, and what shows it? | [Permission matrix](templates/permission-matrix.md) | [Permission matrix](worked-example/permission-matrix.md) |
| 3 | Where does each copy of the data go, and who can delete it? | [Data register](templates/data-handling-register.md) | [Data register](worked-example/data-handling-register.md) |
| 4 | Who is responsible in each phase? | [Responsibility map](templates/responsibility-map.md) | [Responsibility map](worked-example/responsibility-map.md) |
| 5 | What was decided, by whom, and what is still open? | [Decision log](templates/decision-log.md) | [Decision log](worked-example/decision-log.md) |

## Part B: Challenge the boundaries

### Start it

Work in the main project folder, with your environment active. If the application is running, stop it with Ctrl+C. Your packets are kept.

```bash
asteria setup
asteria web
```

Open <http://127.0.0.1:8000>. If you have not imported the invented records yet, run `asteria sync` before `asteria web`.

### One refusal, and its permitted partner

1. As **Nina**, open REQ-104 and prepare a draft packet. Copy the address of the packet.
2. Choose the **analyst in team B** and open the same address. Write down every word that you see. Does anything show that the packet exists?
3. Change a letter in the address and try again. Is the answer different?
4. Go back to **Nina** and open the first address. She must still see it. A page that refuses everyone is broken, not secure.
5. Open a second terminal, activate your environment, and run `asteria refusals`. Who was refused, and what is **not** in the list?

### Follow the same rule to other places

| Place | How to try it | What to look for |
|---|---|---|
| A download | As Nina, copy the address of **Download as JSON**. Open it as the team B analyst | No file, and the same "not found" answer |
| The history | Record a follow-up for REQ-103, and open the packet's history | Each action names its follow-up and version |
| A button that you cannot see | As the reviewer, open a draft follow-up. There are no buttons. Is that the protection? | It is not. Read `test_sec05_pages_check_the_role_and_not_only_the_buttons` |

### Timing, and a second person

Some moments are too short to catch by hand, and there is no page that changes a person's role. The tests do both:

```bash
pytest tests/integration/test_boundaries.py -v
```

1. Find the two `sec02` tests. In one, Nina's permission is removed first. In the other, the record comes first. What must happen in each?
2. Find the first `sec01` test. Nina submits a packet and then becomes a reviewer. Who may review it?
3. Read the [first run](worked-example/security-evidence.md#the-first-run). Which of these failed before the code was corrected?

**Try a change:** in your copy, open `src/asteria/services/follow_ups.py`. In `_recheck_approver`, delete `, lock=True`. Run the tests again. The check still happens. So which tests fail, and why? Undo the change.

### Write down what you ran

Fill in the [security evidence](templates/security-evidence.md) template. Write NOT RUN for anything that you did not do. Then compare it with the [project's own evidence](worked-example/security-evidence.md).

## Part C: Ask for a review

Give your pack to someone who did not build it, and ask them to find something wrong. If they do, they fill in the [review record](templates/review-record.md). If nobody has reviewed it, leave the name, decision, and date blank, as in [Arjun's version](worked-example/review-record.md).

## Look inside

| File | What it does |
|---|---|
| [services/evidence.py](../../src/asteria/services/evidence.py) | `authorise` checks the role and team. With `lock`, a change to the person's access must wait |
| [services/refusals.py](../../src/asteria/services/refusals.py) | Records who was refused, what action, and when |
| [main.py](../../src/asteria/main.py) | Looks at every finished answer, so that pages and API follow one rule |
| [test_boundaries.py](../../tests/integration/test_boundaries.py) | The tests for SEC01 to SEC07 |

## Check your work

Ask someone to read your pack. Then ask them:

1. Which boundary is shown to work, and for which users?
2. Which one is missing completely?
3. Who can delete a packet that somebody has already downloaded?
4. Whose signature is missing, and can you add it yourself?

Finish with [Test your judgement](test-your-judgement.md).

## If something goes wrong

| Message | What to do |
|---|---|
| `The database needs the newer tables` | Run `asteria setup` |
| "Not recorded" beside an old follow-up in the history | This is correct. The action happened before the history kept that detail, and we do not guess |
| "Someone else must review this packet" | You submitted it. Choose another reviewer in the team |
| A problem that is not here | See the [Chapter 6 list](../ch06/README.md#if-something-goes-wrong) |

## What is still open

There is no sign-in, so nothing here protects shared use. No security specialist has reviewed the project. Nobody owns the retention periods yet, and one [finding about the database's own log](worked-example/security-evidence.md#what-we-found) is open. This project does not claim to meet any law or standard.

Chapter 9 puts the application into operation, where something will go wrong.
