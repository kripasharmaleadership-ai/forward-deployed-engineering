# Chapter 9: The First Production Incident

*Deploy, Observe, and Recover*

Nina sees a green light and asks, "Does that mean I can finish my packet?" In this exercise you find out which question the green light answers. You package the application, stop parts of it on purpose, measure how long people wait, and write the page that someone else needs when you are not there.

**You need:** Chapter 9 and a text editor for Part A, which takes about an hour. Part B takes about 90 minutes. It needs the [Chapter 4 setup](../ch04/README.md#set-it-up), and Docker or Podman for the packaged version. You do not need a cloud account or an AI account.

**You will practise:** releasing something that you can identify, separating "it runs" from "the work can be done", and checking a recovery before you announce it.

> [!IMPORTANT]
> This is a rehearsal on one computer, with invented data. Nothing here has been used in production. There is **no sign-in**, so do not share the application on a network.

## Part A: Prepare

Copy the [templates](templates/) folder to a place of your own. Finish each file before you open Arjun's version.

| Step | Question to answer | Template | Arjun's version |
|---|---|---|---|
| 1 | Where does it run, and who can reach it? | [Deployment map](templates/deployment-map.md) | [Deployment map](worked-example/deployment-map.md) |
| 2 | What exactly are we releasing? | [Release manifest](templates/release-manifest.md) | [Release manifest](worked-example/release-manifest.md) |
| 3 | When do we stop, and can we go back? | [Release checklist](templates/release-checklist.md) | [Release checklist](worked-example/release-checklist.md) |
| 4 | What may we record about the work? | [Telemetry contract](templates/telemetry-contract.md) | [Telemetry contract](worked-example/telemetry-contract.md) |
| 5 | What will we measure, and when do we stop? | [Load test plan](templates/load-test-plan.md) | [Load test plan](worked-example/load-test-plan.md) |
| 6 | What should someone do before calling you? | [Runbook](templates/incident-runbook.md) | [Runbook](worked-example/incident-runbook.md) |

## Part B: Rehearse

Work in the main project folder, with your environment active. Install the new package first:

```bash
python -m pip install --require-hashes -r requirements.lock
python -m pip install --no-deps -e .
```

### 1. Start the packaged version

Use a separate name and separate ports, so that your practice packets from earlier chapters stay safe.

Windows PowerShell:

```powershell
$env:COMPOSE_PROJECT_NAME = "asteria-rehearsal"
$env:ASTERIA_DB_PORT = "55450"
$env:ASTERIA_WEB_PORT = "8020"
docker compose --profile app up -d --wait --build
```

macOS or Linux:

```bash
export COMPOSE_PROJECT_NAME=asteria-rehearsal ASTERIA_DB_PORT=55450 ASTERIA_WEB_PORT=8020
docker compose --profile app up -d --wait --build
```

With Podman, write `podman` instead of `docker` in every command. Keep this terminal open, because it remembers the settings.

The containers are now "healthy". Is the release ready for Nina?

```bash
python operations/journey.py --url http://127.0.0.1:8020
```

Two checks fail. Read which ones. Then import the documents and try again. `--write` also prepares some work, so that you have something to lose:

```bash
docker compose --profile app exec app python -m asteria.cli sync
python operations/journey.py --url http://127.0.0.1:8020 --write
```

### 2. Stop the source

Write down what you expect before each command.

```bash
python operations/compare.py --save before.json
docker compose --profile app exec app python -m asteria.cli sync --simulate outage
docker compose --profile app exec app python -m asteria.cli status
python operations/compare.py --with before.json
```

1. Open <http://127.0.0.1:8020/health/ready>. Why is it still green, and is that a mistake?
2. Open REQ-104 as Nina. What does the page say about the document service?
3. Which table changed? Which did not?
4. Write a message to Nina. Use only facts that you have checked.
5. Run `sync` without the simulation. Then run `status` and the journey, without `--write`. Now you may tell her.

Try `--simulate slow` too. How long does it take to give up, and how many times does it ask?

### 3. Stop the database

```bash
docker compose stop db
```

Open `/health/live`, `/health/ready`, and a page. Why does the page say "check what was saved", and not only "try again"? Then run `docker compose start db` and the journey.

The first version of this project failed here, with a green light. Read [what happened](worked-example/rehearsal-report.md#the-green-light-was-wrong).

### 4. Follow one request

```bash
docker compose --profile app exec -e ASTERIA_TELEMETRY=stdout app python -m asteria.cli sync
```

Each line is one timed step. Find the import and its parts. To see web requests too, set `ASTERIA_TELEMETRY` to `stdout` in your terminal, run the `up` command from step 1 again, use a page, and then read `docker compose logs app`. Search for "nina" and for "REQ-". What do you find?

### 5. Restore a copy

Never practise a restore on your only copy. This restores into a second database:

```bash
docker compose exec db sh -c "pg_dump -U asteria -Fc -f /tmp/asteria.dump asteria"
python operations/compare.py --save backup.json
docker compose exec db createdb -U asteria asteria_restored
docker compose exec db sh -c "pg_restore -U asteria --exit-on-error -d asteria_restored /tmp/asteria.dump"
python operations/compare.py --database asteria_restored --with backup.json
```

A backup command that reports success is not enough. Ours reported an error that was easy to miss, and only the comparison showed an empty database.

### 6. Measure waiting, if you have time

The [plan](worked-example/load-test-plan.md#commands) has the commands for k6. Write your limits down before you run it.

### Finish

This deletes the rehearsal containers **and their database**. First check that the name is `asteria-rehearsal`:

```bash
docker compose ls
docker compose -p asteria-rehearsal --profile app down -v
```

Close the terminal, so that the special settings are forgotten. Then fill in the [rehearsal report](templates/rehearsal-report.md), [performance report](templates/performance-report.md), and [recovery evidence](templates/recovery-evidence.md). Compare them with Arjun's: [rehearsal](worked-example/rehearsal-report.md), [performance](worked-example/performance-report.md), and [recovery](worked-example/recovery-evidence.md).

### Without containers

Steps 2 and 4 also work with the normal installation. Use `asteria sync`, `asteria status`, and `asteria web`, and port 8000. Write NOT RUN for the rest.

## Look inside

| File | What it does |
|---|---|
| [Dockerfile](../../Dockerfile) and [compose.yaml](../../compose.yaml) | Package the application and limit who can reach it |
| [config.py](../../src/asteria/config.py) | Lets container mode start only inside a container |
| [deadline.py](../../src/asteria/deadline.py) | Stops waiting, and throws away a late answer |
| [telemetry.py](../../src/asteria/telemetry.py) | Writes timing records with a list of allowed fields |
| [services/status.py](../../src/asteria/services/status.py) | Separates the database from the documents |
| [operations/](../../operations/) | The journey check, the comparison, and the load test |
| [test_operations.py](../../tests/integration/test_operations.py) | The tests for OPS01 to OPS04 |

**Try a change:** in your copy, open `src/asteria/storage/database.py` and delete the line with `pool_pre_ping`. Run `pytest tests/integration/test_operations.py`. Which test fails? Would `/health/ready` have told you? Undo the change.

## Check your work

Give your runbook to someone who did not build the application. Stop the source, and do not help them. Then ask:

1. What could Nina not do, and what could she still do?
2. How did you know that it was over?
3. Which step did you have to guess?

Finish with [Test your judgement](test-your-judgement.md).

## If something goes wrong

| Message | What to do |
|---|---|
| `Cannot connect to Podman`, or to the Docker daemon | Start it. For Podman on Windows or macOS: `podman machine start` |
| `port is already allocated` | Choose other numbers for `ASTERIA_DB_PORT` and `ASTERIA_WEB_PORT` |
| `service "setup" didn't complete successfully` | The application did not start, on purpose. Read `docker compose --profile app logs setup` |
| `Container mode works only inside a container` | Remove `ASTERIA_RUNTIME` from your `.env` |
| `could not open output file "C:/Users/..."` | Git Bash changed the path. Use `sh -c "..."`, as above, or PowerShell |
| The journey says that Nina cannot prepare a draft | The packet exists already. Use `--write` only once |

## What is still open

Nobody has agreed how long recovery may take, how much work may be lost, who reads the timing records, or who answers at night. The [database log](worked-example/telemetry-contract.md#the-database-log) still needs a decision. Nobody except the builders has followed the runbook.

Chapter 10 asks a different question: the application works, so why does nobody use it?
