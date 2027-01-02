# Asteria Evidence Assistant

The companion project for ***The Forward Deployed Engineer: Bridging the Gap — Problem Solving at the Edge of Execution*** by Kripa Shankar Sharma.

A forward deployed engineer (FDE) works beside the people who have a problem, finds out what is really wrong, and builds something they can use and trust. This repository follows one fictional engagement from the first conversation to the final handoff.

> [!IMPORTANT]
> **Project status: the first version works on one computer, with invented data.**
> You can prepare an evidence packet, submit it, review it, and correct it in a browser. You can also record a simulated follow-up for missing evidence, which sends nothing. It can also run in containers on your computer. A fixed template writes the drafts. There is no AI model, sign-in, or connection to a real system. The diagrams below also show planned parts. See [project status](docs/15-project-status.md) for progress.

**On this page:** [The story](#the-story) · [What it will do](#what-the-application-will-do) · [How it works](#how-it-works) · [Architecture](#architecture) · [Roadmap](#roadmap) · [Get started](#get-started) · [Chapter map](#chapter-map) · [Documentation](#documentation)

## The story

Nina is an operations analyst at Asteria Healthcare. She gathers records and policy documents into an *evidence packet*, which a reviewer then checks. Some packets come back because the reviewer cannot tell why a policy version applies. Others stall because a service date was never confirmed.

Arjun, the forward deployed engineer, first suggests making the date field required. Nina asks: *which date?* The received date, the service date, and the policy effective date are all different, and a required field cannot supply evidence that nobody has.

The project starts from that question.

Asteria Healthcare, its people, its policies, and all its records are fictional.

## What the application will do

| It will | It will not |
|---|---|
| Collect the evidence an analyst is permitted to see | Approve or reject a claim |
| Select the policy version using fixed rules | Let an AI model choose between policies |
| Show the exact source passage behind each statement | Accept an invented or altered quote |
| Show what is missing and who can supply it | Guess a missing date |
| Let a reviewer acknowledge a packet or return it with a reason | Give medical advice |
| Keep every submitted version | Send real emails or messages |

"Reviewed" means that a person has finished checking the packet. It does not mean that a claim is approved.

## How it works

### From request to review

```mermaid
flowchart TD
    A[Analyst opens a request] --> B[Gather permitted sources]
    B --> C[Apply policy rules and find gaps]
    C --> D[Draft the packet]
    D --> E{Do the citations match the sources?}
    E -->|No| F[Reject the draft and explain what to do next]
    E -->|Yes| G[Analyst checks the draft]
    G --> H{Any gaps?}
    H -->|No| I[Submit a complete packet]
    H -->|Yes| J[Acknowledge the gaps and submit a partial packet]
    I --> K[Reviewer checks the packet]
    J --> K
    K -->|Return with a reason| L[Analyst corrects a new revision]
    L --> G
    K -->|Acknowledge| M[Review completed]
```

### Choosing the right policy version

The confirmed **service date** decides which policy applies. The date the request arrived does not. For example, a service on 15 December 2025 uses the 2025 policy, even if the request arrived in January 2026.

```mermaid
flowchart TD
    A{Is the service date confirmed?}
    A -->|Unknown or disputed| B[Select no policy and show the problem]
    A -->|Confirmed| C{How many policy versions match?}
    C -->|None| D[Show that no applicable policy was found]
    C -->|One| E[Use that version and cite it]
    C -->|More than one| F[Show the conflict and ask the policy owner]
```

### The life of a packet

A submitted revision never changes. If the reviewer returns it, the correction becomes a new revision and the original stays in the history.

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> SUBMITTED: Analyst submits
    SUBMITTED --> REVIEWED: Reviewer acknowledges
    SUBMITTED --> RETURNED: Reviewer gives a reason
    RETURNED --> DRAFT: Analyst starts a new revision
    REVIEWED --> [*]
```

## Architecture

The plan is one Python service with one database, kept small enough for a reader to follow.

```mermaid
flowchart TD
    UI[Browser interface] --> API[API and permission checks]
    API --> WORK[Evidence workflow]
    WORK --> RULES[Policy and gap rules]
    WORK --> SOURCE[Source connector]
    WORK --> MODEL[Provider adapter]
    WORK --> DB[(PostgreSQL)]
    SOURCE --> DATA[Synthetic sources]
    MODEL --> MOCK[Mock provider, the default]
    MODEL -.-> LIVE[Claude API, optional]
```

| Part | Planned technology |
|---|---|
| Service and API | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Web pages | Jinja templates, minimal JavaScript |
| Tests | pytest |
| Local setup | Docker Compose or Podman |
| Timing records | OpenTelemetry SDK, off by default |

Three choices shape the design:

- **Mock first.** The default provider gives the same output each time, with no API key and no cost. It teaches the workflow, but says nothing about the quality of a real AI model.
- **Permissions before retrieval.** The backend checks a user's role and team before it fetches any evidence.
- **AI output is checked.** Every quote must match its stored source exactly. A person still judges whether the quote supports the statement.

Read more in [architecture](docs/04-architecture.md), [AI behaviour](docs/07-ai-behaviour.md), and [security](docs/08-security.md).

## Roadmap

```mermaid
flowchart TD
    M0[M0 Foundation] --> M1[M1 Sources and policy rules]
    M1 --> M2[M2 Packet workflow]
    M2 --> M3[M3 First usable mock application]
    M3 --> M4[M4 Evaluation and security tests]
    M4 -.-> M5[M5 Live AI adapter, optional]
    M4 --> M6[M6 Simulated actions with approval]
    M6 --> M7[M7 Deployment and recovery rehearsal]
    M7 --> M8[M8 Adoption and handoff]
```

M0 to M4, M6, and M7 are built and tested on Windows. M7 is a rehearsal on one computer, and some of its checks have not run yet. M8 has its material, but it is not complete: no person has taken part in a trial or a handoff. M3 is the first one that you can use in a browser. M5 is optional and has not started. The [build plan](docs/09-build-plan.md) lists the evidence each milestone needs before it counts as done.

## Get started

### Try the chapter exercises

All twelve exercises are ready. Chapters 1 to 3 need no code. Chapters 4 to 11 run the application. In Chapter 12 that is optional.

- [Chapter 1](chapters/ch01/README.md): write the purpose, map who decides, and turn open questions into tasks.
- [Chapter 2](chapters/ch02/README.md): study three invented cases and recommend what the team should do next.
- [Chapter 3](chapters/ch03/README.md): turn a full inbox into a clear promise, and try the Friday demo.
- [Chapter 4](chapters/ch04/README.md): agree what the data means, then prove one path from a source to a request.
- [Chapter 5](chapters/ch05/README.md): turn the demo into a working journey, then try to break it.
- [Chapter 6](chapters/ch06/README.md): decide what the assistant may do, then test the limits of an approval.
- [Chapter 7](chapters/ch07/README.md): ask whether it is correct, usable, and useful, and say which answers are missing.
- [Chapter 8](chapters/ch08/README.md): show what is protected, what is not, and who must decide about the rest.
- [Chapter 9](chapters/ch09/README.md): stop parts of the application on purpose, and show that the work can continue.
- [Chapter 10](chapters/ch10/README.md): find out why people work around the tool, and decide what your numbers allow you to say.
- [Chapter 11](chapters/ch11/README.md): let another person recover and change the system, and watch without helping.
- [Chapter 12](chapters/ch12/README.md): describe your work so that somebody can check it, and plan your first 90 days.

Each one has blank templates and Arjun's completed version. The Chapter 3 demo is a single page with invented records. It is not the application.

### Read the design

You only need a browser. A good first path is:

1. [Book context](docs/01-book-context.md): the people and the problem
2. [Arjun's discovery brief](chapters/ch02/worked-example/discovery-brief.md): what the team learned and recommends
3. [Product requirements](docs/03-product-requirements.md): what the first release must do
4. [Data and fixtures](docs/05-data-and-fixtures.md): the 18 test scenarios and which chapter data they use

### Run the application

You need Python 3.12 or 3.13, Git, and PostgreSQL 17. Follow the [Chapter 4 setup](chapters/ch04/README.md#set-it-up). Then try:

```bash
asteria evidence REQ-103 --as nina
```

The result shows which record was used, which two were left out and why, and what is still missing.

To use the pages, run `asteria web` and open <http://127.0.0.1:8000>. [Chapter 5](chapters/ch05/README.md#part-b-use-the-first-version) has two journeys to follow. `asteria status` shows whether the documents were checked.

To run it in containers instead, follow [Chapter 9](chapters/ch09/README.md#1-start-the-packaged-version).

### Evaluate it

`python evaluations/run.py --name my-run` compares the application with labelled cases and writes a scorecard. The [evaluation guide](evaluations/README.md) explains what the first run found.

### Build it yourself

You can build the project from the specification with [Claude Code](https://code.claude.com/docs/en/overview), one milestone at a time.

```bash
git clone https://github.com/kripasharmaleadership-ai/forward-deployed-engineering.git
cd forward-deployed-engineering
```

Then follow [START_HERE.md](START_HERE.md), which has prompts ready to copy. The first milestones do not need an API key for the application.

## Chapter map

| Chapter | Title | What the project adds |
|---|---|---|
| [1](chapters/ch01/README.md) | Your First Day — What an FDE Really Does | Role map and boundaries |
| [2](chapters/ch02/README.md) | Before You Build — Find the Problem Worth Solving | Discovery brief and user journeys |
| [3](chapters/ch03/README.md) | Make a Promise You Can Keep — Scope the First Release | Charter, backlog, decision record, and paper demo |
| [4](chapters/ch04/README.md) | The Data Is Not Ready — Work with Enterprise Reality | Source connector, version and access checks |
| [5](chapters/ch05/README.md) | The First Useful Version — Build the Whole Workflow | Working interface, API, and citations |
| [6](chapters/ch06/README.md) | When AI Can Act — Set Limits on Agents | Simulated action with human approval |
| [7](chapters/ch07/README.md) | A Good Demo Is Not Enough — Prove the System Works | Evaluation runner and scorecard |
| [8](chapters/ch08/README.md) | Trust Has Boundaries — Security, Compliance, and Human Control | Permission tests, threat model, and review pack |
| [9](chapters/ch09/README.md) | The First Production Incident — Deploy, Observe, and Recover | Release rehearsal, measurements, and recovery runbook |
| [10](chapters/ch10/README.md) | Nobody Uses It — Turn Delivery into Adoption | Adoption experiment, teaching guide, and outcome review |
| [11](chapters/ch11/README.md) | Leave Without Leaving a Dependency — Handoff and Reuse | Maintainer exercise, open risks, and reuse decision |
| [12](chapters/ch12/README.md) | Your Next Engagement — Demonstrate Your Readiness | Evidence register, portfolio guide, and first-engagement plan |

The material for all chapters is ready to try. There are no Git tags yet. The [checkpoint list](docs/16-chapter-checkpoints.md) shows the commit for each chapter, and the [full chapter map](docs/02-chapter-map.md) has the details.

## Documentation

| Topic | Documents |
|---|---|
| Story and book | [Book context](docs/01-book-context.md) · [Chapter map](docs/02-chapter-map.md) |
| Product | [Requirements](docs/03-product-requirements.md) · [Data and fixtures](docs/05-data-and-fixtures.md) · [API and interface](docs/06-api-and-ui.md) |
| Design | [Architecture](docs/04-architecture.md) · [AI behaviour](docs/07-ai-behaviour.md) · [Security](docs/08-security.md) · [Threat model](docs/threat-model.md) · [Design decisions](docs/decisions/README.md) |
| Delivery | [Build plan](docs/09-build-plan.md) · [Testing and evaluation](docs/10-testing-and-evaluation.md) · [Evaluation results](evaluations/README.md) · [Deployment and operations](docs/11-deployment-and-operations.md) |
| Working with others | [Discovery and handoff](docs/12-discovery-and-handoff.md) · [Author workflow](docs/13-author-workflow.md) |
| Reference | [Official sources](docs/14-references.md) · [Project status](docs/15-project-status.md) · [Chapter checkpoints](docs/16-chapter-checkpoints.md) |
| Building with Claude Code | [START_HERE.md](START_HERE.md) · [CLAUDE.md](CLAUDE.md) |

## Questions and corrections

Found a mistake or an unclear step? [Open an issue](https://github.com/kripasharmaleadership-ai/forward-deployed-engineering/issues) and name the file or book chapter. Please use only invented data. Never post real customer records, employer material, or passwords.

## Licence and limits

This repository is open source under the [MIT License](LICENSE). You may use, change, and share its code, documents, and synthetic data, including for commercial work, as long as you keep the copyright and licence notice.

The licence covers this repository only. The text of the book *The Forward Deployed Engineer* is not included and has its own copyright.

This is a teaching project. It is not a production healthcare system, and it makes no claim of compliance with any regulation or standard.
