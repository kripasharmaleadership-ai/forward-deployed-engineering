# Telemetry contract: this project

*It is off by default. Turn it on with `ASTERIA_TELEMETRY=stdout`.*

## Signals

| Signal | Question | Measured from and to | Labels | What it does not show |
|---|---|---|---|---|
| `http.request` and its steps | Which step was slow or failed? | From when the application starts to handle a request until its answer is ready | See below | Waiting before that, and the time to send the answer |
| `http.server.request.duration` | How long do requests take, for each kind of page? | The same | Method, route, status | Who waited. Whether the task was finished |
| `source.import`, `source.fetch`, `source.store` | Did the source answer, and after how many attempts? | The import, or one attempt | Attempt, code | Whether a document is missing |
| `draft.generate`, `draft.save`, `evidence.assess` | Where does a draft spend its time? | One step | Mode, code | The quality of the draft |

A refusal (404 or 403) is counted by its status. Do not add it to the unexpected failures: a refused person from team B is a success for the protection.

## Fields

| Allowed | Why |
|---|---|
| Trace, step, and parent ID | Connect the steps. The trace ID is the reference that the user sees |
| Name, start, duration, release | Compare versions |
| Route, such as `/requests/{request_id}` | Find the slow page without saying whose request it was |
| Method, status, error code, attempt, provider mode | Short lists of known values |

| Never included | How we checked |
|---|---|
| Source text, notes, questions, drafts | A harmless marker in a note, an address, a user name, a trace header, and an exception. OPS04 |
| Names, request numbers, packet IDs | The same test. We also searched the output of the rehearsal for `nina`, `REQ-`, `REC-`, and the password: 0 results |
| Any field that is not on the list | The test adds one, and it does not appear |

## Handling

| Question | Answer |
|---|---|
| Who can read it? | Anyone who can read the output of the container. **Nobody has agreed this** |
| How long is it kept? | As long as the container exists. **Nobody has agreed this** |
| What if it cannot be written? | The records are lost, a warning is logged, and the work continues |
| What if there are too many? | At most 2,048 steps wait. After that, new ones are dropped |
| What must never be dropped? | The history of actions. It is saved in the database together with the action |

## The database log

This finding from [Chapter 8](../../ch08/worked-example/security-evidence.md#what-we-found) is still **OPEN**. We repeated the marker test in the PostgreSQL container, in a temporary table.

| How the row was sent | Default setting | `log_error_verbosity = terse` |
|---|---|---|
| With separate values, as the application does | The marker is in the log | Not in the log |
| Written inside the SQL statement, as a person might do | In the log, twice | **Still in the log, once** |

So the shorter setting closes one path and not every path. The database administrator has these options:

| Option | Protects | Costs |
|---|---|---|
| Keep the default, and limit who can read the log | Diagnosis stays easy | The text stays in the log and its copies |
| `log_error_verbosity = terse` | Rows that the application sends | Details and hints that help to find a fault |
| `terse`, and do not log failed statements | More paths | Even less help with a fault |

**To close it:** a named administrator chooses, the setting is part of the release, the marker test is repeated for both ways of sending, and someone shows that they can still diagnose a refused row.
