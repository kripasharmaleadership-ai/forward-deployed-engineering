# Chapter 4: The Data Is Not Ready

*Work with Enterprise Reality*

The source owner has sent three document descriptions. Two name REQ-104. The third says only CASE-7731. In this exercise you agree what the data means, then run the first working part of the project and check that it refuses to guess.

**You need:** Chapter 4 and a text editor for Part A, which takes about an hour. Part B takes another hour and needs Python 3.12 or 3.13, Git, and PostgreSQL 17. You can run PostgreSQL in Docker or Podman. You do not need an AI account.

**You will practise:** writing a data agreement, separating "missing" from "we could not check", and proving one small path with evidence.

## Part A: Agree what the data means

Start with the [Chapter 3 source sample](../ch03/source-sample.json). Copy the [templates](templates/) folder to a place of your own. Finish each file before you open Arjun's version.

| Step | Question to answer | Template | Arjun's version |
|---|---|---|---|
| 1 | What does each field mean, and who can confirm it? | [Source contract](templates/source-contract.md) | [Source contract](worked-example/source-contract.md) |
| 2 | May we use REC-501? | [Identity decision](templates/decisions/002-unresolved-source-identity.md) | [Identity decision](worked-example/decisions/002-unresolved-source-identity.md) |
| 3 | What could go wrong, and what should happen? | [Data checks](templates/data-checks.md) | [Data checks](worked-example/data-checks.md) |

The reviewer also settles an open question from Chapter 3: may a packet with a visible gap be sent for review? See [decision 003](worked-example/decisions/003-partial-packets.md).

## Part B: Prove one data path

The connector reads invented files through a synthetic document service. It is real code, but it is not connected to any real system.

```mermaid
flowchart TD
    A[Synthetic document service] --> B[Fetch one page]
    B --> C{Does it follow the agreement?}
    C -->|No| X[Stop and store nothing from this page]
    C -->|Yes| D[Store new versions and save our place together]
    D -->|More pages| B
    D -->|Finished| E[Someone opens a request]
    E --> F{May this person see it?}
    F -->|No| Y[Say that it was not found]
    F -->|Yes| G{Does each record belong to this request?}
    G -->|Yes| H[Use it as evidence]
    G -->|No or not clear| I[Leave it out and show the reason]
    H --> J[Show the evidence, the policy version, and any gaps]
    I --> J
```

### Set it up

Run these commands from the main project folder.

**1. Install the project.**

Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements.lock
python -m pip install --no-deps -e .
Copy-Item .env.example .env
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.lock
python -m pip install --no-deps -e .
cp .env.example .env
```

**2. Choose a password.** Open `.env` and write any password after `ASTERIA_DB_PASSWORD=`. Git ignores this file.

**3. Start a database.** With Docker:

```bash
docker compose up -d --wait
```

With Podman, use `podman compose up -d`. If you already run PostgreSQL yourself, create a user and an empty database, both named `asteria`, and set the port in `.env`. The user needs permission to create databases, because the tests make a temporary one.

**4. Create the tables and import the documents.**

```bash
asteria setup
asteria sync
```

`setup` loads invented people and requests. `sync` should report 20 documents added.

### Follow one record

```bash
asteria evidence REQ-104 --as nina
asteria passage REC-402 1 p2 --request REQ-104 --as nina
```

The first command shows what supports the request. The second shows one exact passage, its source, and a hash. The hash changes if the content changes.

`--as nina` chooses an invented user. It is a practice shortcut, not a sign-in.

### Change one condition at a time

Before each command, write down what you expect. Then compare.

| Condition | Command | What to look for |
|---|---|---|
| The record belongs to another request | `asteria evidence REQ-103 --as nina` | REC-302 is left out, and the date stays unknown |
| Nobody can explain the reference | `asteria passage REC-501 2 p2 --request REQ-103 --as nina` | The passage is refused, although Nina may see the record |
| The person may not see the request | `asteria evidence REQ-201 --as nina` | The same answer as for a request that does not exist |
| Every page arrives twice | `asteria sync --simulate repeated-page --from-start` | Nothing is added twice |
| The service does not respond | `asteria sync --simulate outage` | A clear error, and stored evidence is safe |
| The service refuses access | `asteria sync --simulate denied` | It is not tried again |
| A field is missing | `asteria sync --simulate missing-field --from-start` | The page is refused |
| Content changes but the version does not | `asteria sync --simulate changed-content --from-start` | The import stops and keeps the original |
| A new version arrives | `asteria sync --simulate new-version` | Then run the `passage` command again. The old text is still there, with a note |

After an outage, run the `evidence` command. Does the page say that a record is missing, or that we could not check?

To see this with an empty database, run `asteria reset --confirm asteria`, then `asteria setup`, then `asteria sync --simulate outage`. Then open REQ-104.

### Run the checks

```bash
pytest
```

The tests use a temporary database and delete it afterwards. Record what you ran and what happened in [connector-evidence.md](templates/connector-evidence.md). Then compare with [Arjun's record](worked-example/connector-evidence.md).

## Look inside

| File | What it does |
|---|---|
| [adapters/source.py](../../src/asteria/adapters/source.py) | The data agreement, checked for every page |
| [services/sync.py](../../src/asteria/services/sync.py) | Import, limited retries, and saving our place |
| [domain/evidence.py](../../src/asteria/domain/evidence.py) | Decides what is used, left out, or missing |
| [domain/policy.py](../../src/asteria/domain/policy.py) | Chooses a policy version, or chooses nothing |
| [services/evidence.py](../../src/asteria/services/evidence.py) | Puts permission into every query |
| [sample-data/manifest.json](../../sample-data/manifest.json) | The expected result for every request |

**Try a change:** in your copy, give REC-501 a `request_id` of `REQ-103` in `sample-data/documents.json`. Reset, set up, and import again. REQ-103 now has a service confirmation. What did the application check, and what did it have to trust? Undo the change when you finish.

## Check your work

Ask a colleague to trace one passage from its source to a request. Then ask them:

1. What happens when the link to a request is unknown?
2. Who are we waiting for, and what do they need to confirm?
3. What do the passing tests prove, and what do they not prove?

Finish with [Test your judgement](test-your-judgement.md).

## If something goes wrong

| Message | What to do |
|---|---|
| `No database password is set` | Do step 2, and run commands from the main project folder |
| `Could not connect to the database` | Check that the database is running and that the port in `.env` is right |
| `The database has no tables yet` | Run `asteria setup` |
| PowerShell will not run `Activate.ps1` | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then try again |

## What is still open

The real document service has not been connected. Nobody has explained CASE-7731. This chapter has no web page, packet, or review step.

[Chapter 5](../ch05/README.md) connects these checks to a workflow that Nina can use.
