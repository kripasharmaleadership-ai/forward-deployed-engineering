# Chapter 5: The First Useful Version

*Build the Whole Workflow*

On Friday, Nina and the reviewer tried a prepared page. Now they need something that still works after a refresh, a second click, or a failed draft. In this exercise you record what Friday decided, define the first working journeys, and then use the first version of the application.

**You need:** Chapter 5 and a text editor for Part A, which takes about an hour. Part B takes another hour and needs the [Chapter 4 setup](../ch04/README.md#set-it-up). You do not need an AI account.

**You will practise:** recording an outcome without exaggerating it, turning a demonstration into acceptance checks, and testing the failures that would hurt a user.

## Part A: Decide what to build

Copy the [templates](templates/) folder to a place of your own. Finish each file before you open Arjun's version.

| Step | Question to answer | Template | Arjun's version |
|---|---|---|---|
| 1 | What did Friday show, and what was agreed? | [Friday outcome](templates/friday-demo-outcome.md) | [Friday outcome](worked-example/friday-demo-outcome.md) |
| 2 | What must happen at each step, and when a step fails? | [Workflow acceptance](templates/workflow-acceptance.md) | [Workflow acceptance](worked-example/workflow-acceptance.md) |
| 3 | How will we know whether a model would improve the work? | [Comparison plan](templates/baseline-comparison-plan.md) | [Comparison plan](worked-example/baseline-comparison-plan.md) |

## Part B: Use the first version

The application runs on your computer with invented records. A fixed template writes the drafts. This is called **mock mode**: no AI model is used and nothing is sent anywhere.

```mermaid
flowchart TD
    A[Analyst asks for a draft] --> B[Copy the permitted evidence]
    B --> C[The template writes a candidate draft]
    C --> D{Does every check pass?}
    D -->|No| E[Record the failed attempt and keep the saved draft]
    D -->|Yes| F[Save the draft]
    F --> G{Has the evidence changed since then?}
    G -->|Yes| A
    G -->|No| H{Is every gap confirmed?}
    H -->|No| F
    H -->|Yes| I[Submit. This revision can no longer change]
    I --> J{Reviewer's answer}
    J -->|Return with a reason| K[Analyst starts the next revision]
    K --> A
    J -->|Finish the review| L[Reviewed. Any gap is still open]
```

### Start it

Work in the main project folder, with the Chapter 4 environment active. If you set the project up for Chapter 4, install the new packages first. Your imported documents are kept.

```bash
python -m pip install --require-hashes -r requirements.lock
python -m pip install --no-deps -e .
asteria setup
asteria sync
asteria web
```

Open <http://127.0.0.1:8000>. Press Ctrl+C in the terminal to stop.

Choose a practice user. Anyone at this computer can choose any user, so this is **not a sign-in**. Only your own computer can reach the page. Do not change that.

### Journey 1: a routine packet that comes back

1. As **Nina**, open REQ-104 and prepare a draft. Which passage explains the policy version?
2. Submit revision 1. Try to change it.
3. As the **reviewer**, return it without a reason. Then return it with one.
4. As **Nina**, start revision 2, add a note that answers the reviewer, and submit.
5. As the **reviewer**, finish the review. Open the history. Is revision 1 still what Nina sent?

On Friday, the page left out the policy passage on purpose. The application refuses a draft like that, so here the reviewer returns the packet for a clearer explanation.

### Journey 2: a packet with gaps

1. As **Nina**, open REQ-103 and prepare a draft.
2. Submit it without confirming the gaps. What does the message ask you to do?
3. Confirm each gap and submit.
4. As the **reviewer**, finish the review. What does the page say about the gaps now?

### Make it fail

Write down what you expect before each step. Requests that you have not used yet work best.

| Condition | How to try it | What to look for |
|---|---|---|
| Two people edit one draft | Open a draft in two tabs. Save a note in each | The second is refused, and your text is still in the box |
| Someone clicks twice | Double-click Submit | The history shows one submission |
| The evidence changes | Draft REQ-104. In a second terminal, run `asteria sync --simulate new-version`. Reload the page | You must prepare the draft again before you submit |
| The analyst leaves out a required record | Leave out the intake record, with a reason | The packet becomes partial |
| Another team asks | Choose the analyst in team B and open `/requests/REQ-104` | The same answer as for a request that does not exist |
| A draft breaks the rules | `pytest tests/unit/test_draft_checks.py` | Each case names the check that stopped it |

REQ-104 can only be drafted again while it is a draft or has been returned. To start from the beginning, run `asteria reset --confirm asteria`, then `asteria setup` and `asteria sync`. This deletes every packet in your practice database.

**When nothing could be checked:** reset, run `asteria setup`, then `asteria sync --simulate outage`. Draft REQ-104, confirm the gaps, and submit. The application stops you. "We could not look" is not a gap that a person can accept.

### Use the API

The pages and the API call the same code, so the same rules apply. With the server running:

```bash
curl -H "X-Practice-User: nina" http://127.0.0.1:8000/api/v1/requests/REQ-103
```

In Windows PowerShell, write `curl.exe` instead of `curl`. The full description is at <http://127.0.0.1:8000/api/v1/openapi.json>.

### Run the checks

```bash
pytest
```

Record what you ran in [implementation-evidence.md](templates/implementation-evidence.md). Then compare it with the [project's own run](worked-example/implementation-evidence.md).

## Look inside

| File | What it does |
|---|---|
| [domain/packet.py](../../src/asteria/domain/packet.py) | What a packet contains, and the copy of its evidence |
| [domain/draft.py](../../src/asteria/domain/draft.py) | The checks that every draft must pass |
| [adapters/mock_provider.py](../../src/asteria/adapters/mock_provider.py) | The fixed template |
| [services/packets.py](../../src/asteria/services/packets.py) | Draft, submit, review, and correct |
| [api/routes.py](../../src/asteria/api/routes.py) | The API |
| [web/pages.py](../../src/asteria/web/pages.py) | The pages |

**Try a change:** in your copy, open `domain/draft.py` and remove `or quote.quote not in text`. Run the tests. Which test notices? Undo the change when you finish.

## Check your work

Ask someone who has not seen the application to complete both journeys. Do not tell them where to click. Write down where they stop. Then ask:

1. Which passage supports each statement?
2. What is still unknown, and who can help?
3. Does "Review finished" mean that the claim is approved?

Finish with [Test your judgement](test-your-judgement.md).

## If something goes wrong

| Message | What to do |
|---|---|
| `The database needs the newer tables` | Run `asteria setup` |
| `No module named 'uvicorn'` | Install the packages again, as shown in [Start it](#start-it) |
| The port is already in use | Run `asteria web --port 8001` |
| A problem that is not here | See the [Chapter 4 list](../ch04/README.md#if-something-goes-wrong) |

## What is still open

No AI model has been connected or measured. No real source is connected, and the customer has not confirmed the policy rule. Nobody has shown that the application saves time. It has no sign-in, so it must stay on one computer.

Chapter 6 asks what changes when the assistant may propose an action.
