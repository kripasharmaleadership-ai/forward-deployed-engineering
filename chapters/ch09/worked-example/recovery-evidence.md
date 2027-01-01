# Recovery evidence

*Real results, with invented data, on one computer. The times say nothing about a real database.*

| Choice | What it repairs | What it can lose | Rehearsed? |
|---|---|---|---|
| Go back to the previous version | A fault in the new code | Protections that only the new version has | Yes, from source code. **Not with an image**, because there is no earlier image |
| Repair with a new version | A fault in the code or the tables | Time | Yes, in a small way: the correction for the connections |
| Restore a backup | Damaged or deleted work | Everything that was saved after the backup | Yes, into a separate database |

## Going back

We ran two older versions on copies of today's database (tables 0004). They used their own code, but the packages that are installed today.

| Old version | Its own tables | Journeys | What we lost |
|---|---|---|---|
| `8a3df74`, Chapter 8 | 0004 | All passed: open, draft, submit, review, follow-up, and refuse team B | Limits on waiting, the clear message when the database stops, and working connections after a restart |
| `bb503c1`, before Chapter 8 | 0003 | **All passed too** | See below |

The second result looks perfect, and it is not. We compared the stored data:

- Team B was refused, but **the refusal was not recorded**. The list had 9 rows before and 9 after.
- A new follow-up is in the history **without its name and version**.
- This version also lets people review their own packet after a change of role.

No message told us any of this. Also, its `asteria setup` stops with `Can't locate revision identified by '0004'`. So with our Compose file, which always runs the setup step first, this version would not start at all.

**What we learned:** "Does the old version run?" is not the only question. Ask which promises it breaks. The migration added fields and removed nothing, so going back was possible. A migration that removes a field needs its own test.

## An update that fails halfway

We made an invented update that adds a column and a person, and then fails. The setup step stopped with an error, 19 of 19 tables were unchanged, and the application still worked.

## Restoring into a separate database

**First attempt: FAIL.** `pg_dump` could not write its file, because the terminal (Git Bash) had changed `/tmp/asteria.dump` into a Windows path. The commands after it continued, and we had a new, empty database. The comparison found it: every table was missing. We corrected the command, and the chapter uses the corrected one.

**Second attempt:**

| Check | Expected | Observed | Result |
|---|---|---|---|
| Every table, compared with the moment of the backup | The same | 19 of 19 the same | PASS |
| One row saved **after** the backup | Lost | Lost: 11 rows today, 10 in the copy | PASS |
| Nina's journey on the copy | It passes | It passes | PASS |
| Team B on the copy | Refused | Refused | PASS |
| Change a submitted packet on the copy | The database refuses | `A saved packet revision cannot be changed or deleted` | PASS |
| The original database | Unchanged by the restore | Only our own later row was added | PASS |

| Time, in this environment only | |
|---|---|
| Backup, 41 KB | 0.9 seconds |
| Restore | 2.3 seconds |
| From the start of the restore until the journey had passed | 12.6 seconds |

The last number includes starting the application and our scripts. It does not include noticing the problem, deciding, or finding the backup. With real work, those usually take longer.

The backup was written inside the database container, so it would disappear together with the container. It was not encrypted, and it contains **every** record and note. A real backup needs another place, limited access, and a period.

## Not agreed

- **How much recent work may be lost (RPO):** nobody has decided
- **How long recovery may take (RTO):** nobody has decided
- **Who may order a restore:** nobody has been named
