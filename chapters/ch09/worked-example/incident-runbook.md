# Incident runbook: local rehearsal

*Arjun and the team are fictional. We have run every command here, except where it says NOT RUN. Nobody except the builders has followed this page yet.*

In containers, write `docker compose --profile app exec app python -m asteria.cli` instead of `asteria`.

## Start here, for every problem

1. Write down the time **and the time zone**, and what the person could not do.
2. Ask for the reference on their screen. Do not ask for a copy of the record.
3. Run `asteria status` and `python operations/journey.py`. Neither changes any work. The journey makes one request that must be refused, so the list of refused attempts grows by one.
4. Choose the section below. Write facts and guesses in separate lists.

| Role | In the rehearsal | For a real service |
|---|---|---|
| Coordinates, and keeps the notes | The builder | **Not named** |
| Investigates the application | The builder | **Not named** |
| Repairs the source | Nobody. It is simulated | The source owner. **Not named** |
| Writes to the users | The builder | **Not named** |

## 1. The documents could not be checked

| Field | Answer |
|---|---|
| What people see | "The last check did not finish", with the time of the last complete check |
| Blocked | Submitting a packet that needs a document that we could not look for. Any statement that something is "missing today" |
| Still works | Opening requests and packets, notes, reviews, and a packet whose evidence is already stored |
| Check first | `asteria status`. Look for `NOT CHECKED` and its code |
| Action | `SOURCE_UNAVAILABLE` or `SOURCE_TIMEOUT`: tell the source owner, then run `asteria sync` once. It already tries three times. `SOURCE_DENIED`: do not repeat it. `SOURCE_CONTENT_CONFLICT` or `SOURCE_RESPONSE_INVALID`: do not import again. Tell the source owner. After the repair, check with `asteria sync --from-start` |
| Do **not** | Restart the application. Remove the warning. Ask anyone for a "missing" document. Run `asteria reset` |
| It is over when | `asteria status` says `checked`, the journey passes, and a saved draft still opens with its note. After a wrong document, a normal import is not enough: it reads only new pages, and can say `checked` while the source is [still wrong](../../ch11/worked-example/open-risks-and-exit.md#r1-checked-can-hide-a-source-that-is-still-broken) |
| Ask for help when | A second import fails, or the code is not in this table |

> The last check of the documents did not finish. Please do not treat the saved evidence as checked today. We are looking at the import, and we are checking that your saved work is unchanged. We will write again at [time and time zone].

## 2. The database does not answer

| Field | Answer |
|---|---|
| What people see | "The database did not answer", and a reference |
| Blocked | Everything. `/health/live` stays green |
| Check first | `/health/ready`, then `docker compose ps` |
| Action | Start the database: `docker compose start db`. A database administrator decides about anything else |
| Do **not** | Restart the application, because it connects again by itself. Tell people that their last action was saved, or that it was lost. Delete the volume |
| It is over when | The journey passes. Each person who was saving has looked at what is there |
| Ask for help when | The database does not start, or its log mentions damage |

> You cannot open or save work at the moment. We do not know yet whether an action in the last minutes was saved. Please do not repeat it. When we write again, open the packet first and look.

## 3. The tables could not be updated

| Field | Answer |
|---|---|
| What people see | The new version does not start. `up` says that `setup` did not complete |
| Check first | `docker compose --profile app logs setup`, and the table version in `asteria status` |
| Action | Keep the old version, or start it again. An update that fails is undone completely, so the tables are still the old ones. Correct the update, and test it on a copy |
| Do **not** | Change the tables by hand. Skip the setup step to make the new version start |
| It is over when | `operations/compare.py` shows the same tables as before, and the journey passes |
| Ask for help when | The comparison shows a change that nobody can explain |

This is safe only while every step of an update runs in one transaction. Some PostgreSQL commands cannot.

## 4. Many drafts fail

| Field | Answer |
|---|---|
| What people see | "The draft could not be verified", or "The draft took too long". The saved draft is unchanged |
| Check first | "Failed drafts in the last day", in `asteria status` |
| Action | `PROVIDER_UNAVAILABLE`: it is slow or stopped. Any other code: the draft broke a rule. Ask people to keep their saved draft. Compare the provider and its version with the [manifest](release-manifest.md) |
| Do **not** | Turn off the checks. Save the draft anyway. Change the provider without an evaluation and without telling people |
| It is over when | New drafts succeed, and `python evaluations/run.py --name after-repair` passes |
| Ask for help when | The number grows, or one wrong draft was accepted |

Our tests cover both codes. A sudden increase was **NOT RUN** as a rehearsal, because the fixed template does not fail by itself.

## 5. A new version is faulty

See [going back](recovery-evidence.md#going-back). First ask which protection the old version does not have.
