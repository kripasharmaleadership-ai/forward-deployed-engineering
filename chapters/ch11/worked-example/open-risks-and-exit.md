# Open risks and exit: Arjun's version

*The conditions are real, and describe this repository at commit `8f17949`. **Nobody has accepted any of these risks.** No owner is named, so the restriction stays.*

| Risk | Should decide | Restriction until then | Look again |
|---|---|---|---|
| [R1](#r1-checked-can-hide-a-source-that-is-still-broken) "Checked" can hide a broken source | Workflow owner, maintainer | After a data error, check with `--from-start` | Before another source is connected |
| [R2](#r2-nobody-decided-how-old-a-check-may-be) No limit for the age of a check | Workflow owner | Practice only | Before any real decision uses a packet |
| [R3](#r3-the-database-log-can-contain-content) The database log can contain content | Database administrator, security owner | Invented records only | Before real records |
| [R4](#r4-there-is-no-real-backup) No real backup | Service owner | Keep nothing here that you need | Before people depend on it |
| [R5](#r5-there-is-no-proven-way-back-with-an-image) No way back with an image | Service owner | No release to other people | At the next release |
| [R6](#r6-one-person-holds-the-keys) One person holds the keys | Project owner | | Before the handoff ends |
| No sign-in | Security owner | One computer, and never a shared network | Before a second user |
| Nobody has reviewed the security independently | Project owner | No claim that it was reviewed | Before real records |

## R1: "checked" can hide a source that is still broken

- **What is true today:** an import continues after the last saved page. We made the source leave out a required field, and read every page again. It stopped with `SOURCE_RESPONSE_INVALID`. Then we ran a normal import, **while the source was still wrong**. It read one page with nothing new, and the status became `checked`.
- **The same with changed text:** we changed the text of a stored document without a new version number. A normal import said `checked`. Only an import with `--from-start` found the conflict. So `checked` means "nothing new after the last page", and not "everything still matches".
- **How to see it, with invented data** and after one complete import:

```bash
asteria sync --simulate missing-field --from-start
asteria sync --simulate missing-field
asteria status
```

- **What could happen:** a maintainer imports again, the warning goes away, and everybody believes that the source is correct.
- **What is not affected:** the stored evidence did not change, and a wrong page is never stored. New documents with an error still stop a normal import.
- **Restriction:** the [runbook](../../ch09/worked-example/incident-runbook.md) now names this code, and says to check with `asteria sync --from-start`. Against the correct source, this reads all 20 documents and adds none.
- **Possible change, not built:** after a data error in a full check, the status stays `NOT CHECKED` until another **full** check succeeds. It is accepted when a test shows the three commands above and the status is still `NOT CHECKED`. To find changed text, somebody must also decide how often a full check runs.
- **Owner:** NOT AGREED

## R2: nobody decided how old a check may be

- **What is true today:** the page shows when the evidence was last checked. During an outage, a packet with complete stored evidence can still be submitted, however old the check is.
- **What could happen:** somebody relies on evidence that was replaced last month.
- **This is not a technical decision.** We can build any limit, but the workflow owner must choose it.
- **Closed when:** the owner writes the limit, and a test covers one day before it and one day after it.
- **Owner:** NOT AGREED

## R3: the database log can contain content

- **What is true today:** our own records leave out content. PostgreSQL can write a refused row into its log. The shorter setting closes one path, and not every path. See [the test](../../ch09/worked-example/telemetry-contract.md#the-database-log).
- **Closed when:** the administrator has chosen a setting, the marker test was repeated with it, and somebody owns the access to the log.
- **Owner:** NOT AGREED

## R4: there is no real backup

- **What is true today:** in the rehearsal, we restored a copy correctly. But it was inside the database container, not encrypted, and it was made by hand.
- **Closed when:** copies are made automatically in another place, somebody has agreed how much work may be lost, and a person who is not the builder has restored one.
- **Owner:** NOT AGREED

## R5: there is no proven way back with an image

- **What is true today:** we went back with source code only. An older version passed every journey, and it had lost protections. See [going back](../../ch09/worked-example/recovery-evidence.md#going-back).
- **Closed when:** two images exist, we went back from one to the other, and the lost protections were checked.
- **Owner:** NOT AGREED

## R6: one person holds the keys

- **What is true today:** one GitHub account owns the repository. We know of no second person who can accept a change, and no support contact is published.
- **What could happen:** a correction waits for one person.
- **Closed when:** a second person can do a release with their own account, or the project says clearly that it has no support.
- **Owner:** project owner

## Access and accounts

| Account or key | Belongs to | At the end of the engagement | State |
|---|---|---|---|
| GitHub repository | The project owner | Stays. Add a maintainer in their own name, if agreed | NOT RUN |
| GitHub checks | The repository. They have no secret keys, and cannot publish | Stay | Nothing to transfer |
| Practice password in `.env` | Each person, on their own computer | Every maintainer chooses a new one. Never share the file | NOT RUN |
| Practice users, such as Nina | Nobody. They are not accounts | Nothing to transfer | |
| Hosting, domain, certificate, AI provider | None exist | Nothing to transfer | |

This list is short because the project is a local exercise. **Do not call it a transfer of production access.** A real engagement has accounts, costs, certificates, and automation that stop working when one person leaves.

## Copies of data

| Copy | Decision | Who decides |
|---|---|---|
| Practice database, with the history and the refused attempts | Invented. Each person may delete their own | That person |
| Practice images and backups on one computer | Delete after the exercise | That person |
| Records of a maintainer exercise | About real people, so keep them outside the repository. Agree the period before you start | Service owner, NOT AGREED |
| Scorecards and evidence files | Keep. They support what we say | Project owner |

In a real engagement, never delete a history only to leave a tidy place.

## If the work stops

- **Unfinished work:** this is practice, so nothing waits. In a real trial, the workflow owner names the place for each open request.
- **Users:** go back to the process that they had. They should know the date.
- **Problems found later:** open an issue with invented data. Nobody has promised an answer.
