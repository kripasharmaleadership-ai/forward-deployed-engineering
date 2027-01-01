# Deployment map: Arjun's version

*Asteria and its people are fictional. The map shows the real project.*

## What must be true here

Arjun asks the operations colleague before he chooses a platform. Every answer about a real environment is still missing.

| Question | Answer for the rehearsal | For a real customer |
|---|---|---|
| Where may the records be processed? | On one computer, because they are invented | Not asked yet. Privacy and records owners |
| Who manages sign-in? | Nobody. Practice users only | Not asked yet. Identity team |
| What may the application connect to? | Its own database, and nothing else | Not asked yet. Network team |
| Who can change the database? | Anyone who uses this computer | Not asked yet. Database administrator |
| Who supports it, and when? | The builder, while the rehearsal lasts | Not agreed |

## Parts and paths

```mermaid
flowchart TD
    B[Browser on this computer] -->|127.0.0.1 only| A[Application container]
    N[Other computers] -. refused .-> A
    U[Setup step: runs once] -->|Updates the tables| D[(Database container)]
    U -->|Only if it succeeds| A
    A -->|Private network, name db| D
    D --> V[Volume: the only copy of the work]
    A --> L[Output: errors, and timing records if on]
    D --> G[Database log: can include a refused row]
    I[Identity service: not built] -.-> A
    K[Backup in another place: not built] -.-> V
```

| Part | Runs as | Who can reach it | What it keeps | Shown to work? |
|---|---|---|---|---|
| Application | User 10001, not root. It cannot write to its files | This computer | Nothing | **New.** Yes, with Podman |
| Setup step | The same | Nobody | Nothing | **New.** When it fails, the application does not start |
| Database | The standard image | This computer, on its own port | All work | It existed, but had never been run. Now yes |
| Practice users | | | | They are a choice, not a sign-in |

**Checked:** both ports answer on `127.0.0.1` and refuse a connection to the network address of the same computer. The password is not in the image. It is visible to anyone who controls the container engine.

## What each health check means

| Check | Question it answers | Question it does **not** answer | When it fails |
|---|---|---|---|
| `/health/live` | Does the process answer? | Can it do any work? | Restart this process |
| `/health/ready` | Can it reach the database tables? | Were the documents imported? Can Nina finish? | Stop sending new work, and look at the database. **Do not** restart the application |
| `asteria status` | Was the last import complete? How many drafts failed? | Does a page work? | Follow the [runbook](incident-runbook.md) |
| `operations/journey.py` | Can Nina open the right evidence, and is team B refused? | Is every other feature right? | Do not release. Do not announce that it is over |

Compose shows a failed check, and nothing restarts by itself. In the rehearsal the application waited for the database and then continued, with no restart.
