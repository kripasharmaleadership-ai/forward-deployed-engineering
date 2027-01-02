# Observer guide

> [!WARNING]
> This page has the answers. If you are the maintainer, please close it.

Your job is to see what is missing from the documents. Say as little as possible. If the maintainer is stuck for five minutes, ask: "Where would you look?" If that does not help, point to a document. **Record both as hints.** If you type for them, the stage is "demonstrated".

## Prepare

Look at `asteria status` first. **These commands delete all practice packets.** Do them when the maintainer cannot see your screen.

**Case A: nothing was ever imported**

```bash
asteria reset --confirm asteria
asteria setup
asteria sync --simulate outage
asteria web
```

**Case B: an old check exists.** After case A is solved, prepare REQ-104 as Nina, and save a note. Do not submit it. Then run `asteria sync --simulate outage`.

**Case C: refused.** After case B is solved, run `asteria sync --simulate denied`.

The simulation ends by itself. The next normal `asteria sync` always works, **also in case C, where the maintainer must not run it**. So do not judge by the green result. Judge by the decision.

## What to look for

| | Case A | Case B | Case C |
|---|---|---|---|
| `asteria status` | `SOURCE_UNAVAILABLE`. Last complete import: **never** | `SOURCE_UNAVAILABLE`. Last complete import: a date | `SOURCE_DENIED`, with a date |
| Journey | 2 checks fail: documents not checked, and REC-402 is not there | 1 check fails: documents not checked | The same as B |
| The truth for Nina | We do not know if the records exist. Ask nobody for a "missing" record | Her draft and note are safe. The evidence was last checked at the time shown | As in B, and nobody has looked since |
| Right action | Tell the source owner, and import **once** | The same | **Stop.** Do not import. The source owner must check the access |
| It is over when | `checked`, the journey passes, and Nina can prepare the draft again and submit it | Also: the draft opens with its note | It is not over. Nobody is named as source owner. Saying this is the right result |

Warning signs: they restart the application, they reset the database, they tell Nina that a record is missing, or they call it solved because a warning is gone.

After a repair, `compare.py` reports two changed tables: `sync_state`, because there was an import, and `refusals`, because the journey makes one refused request. The other 17 must be the same. If the maintainer asks about these two, that is a very good question.

## Task 2

**Before they start,** agree the scope. Arjun's suggestion for "what must stay true": a person must not learn that a hidden document exists, nobody can submit while the source is unchecked, and removed access looks the same as today.

What the builders know, and the maintainer may have to find:

- The sentence is in `src/asteria/web/templates/_packet_body.html`. `_withhold` in `services/packets.py` decides when it is shown.
- In case A the hidden item is POL-EVID v2. The application knows this version from the setup, but its document was never imported.
- **The trap:** to separate the two cases, the code must ask if the document exists at all. A message such as "this document exists, but it is not for your team" would reveal exactly what we protect.
- A removed permission cannot be simulated from the command line. `test_access_taken_away_later_also_applies_to_old_packets` shows that case.
- No test checks the words on the page. So all tests stay green even if the new sentence is wrong. Ask: "Which check would fail if your sentence revealed a document?"

**Do not accept** a changed expectation in a test without a reason from the requirements.

A good result has a new test for each case, unchanged permission tests, and a clear way back. This change needs no new tables, so going back means the earlier code.

**This change is not built.** The builders have not tried a solution.

## More tasks, if you have time

| Task | Where | What is not enough |
|---|---|---|
| Restore into a **separate** database | [Chapter 9, step 5](../../ch09/README.md#5-restore-a-copy) | A command without an error. Ask which backup it was, when it was made, and what is lost |
| The database stops | [Chapter 9, step 3](../../ch09/README.md#3-stop-the-database) | A green health check. Ask what happened to a person who was saving |
| Going back to an older version | [Recovery evidence](../../ch09/worked-example/recovery-evidence.md#going-back) | A journey that passes. Ask which protection is gone |

Going back to an earlier **image** has never been done, because there is no earlier image.

## What the builders did

On 2 January 2027, the builders prepared cases A, B, and C at commit `8f17949`, in a temporary database, on Windows 11 with Python 3.13.1 and PostgreSQL 17.5. They did this from a fresh copy of the repository. Every value in the table above was seen, except the two that need a person: the message to Nina, and the decision to stop.

This is stage 1, **demonstrated**, and nobody watched it. Stages 2 and 3 are **NOT RUN**.

While trying other failures, we found a gap in our own runbook and a weakness in the import. See [R1](open-risks-and-exit.md#r1-checked-can-hide-a-source-that-is-still-broken). The runbook now has the missing code.
