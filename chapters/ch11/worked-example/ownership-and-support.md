# Ownership and support: Arjun's version

*Fictional teaching example. The missing names are real: nobody has accepted a responsibility for this project.* In the story, Meera is **preparing** to maintain it. She has not accepted it yet.

- **Service:** the Evidence Assistant as a **local practice system**, with invented records
- **Not included:** a production service, real records, sign-in, hosting, an AI model, or sending messages
- **Version:** to be written into the [acceptance record](handoff-acceptance.md)

## Who decides

| Responsibility | May decide or do | May not | First contact | Backup | Accepted |
|---|---|---|---|---|---|
| Service owner | Agree scope, support, and the end of the transition | Accept a security risk alone | NOT AGREED | NOT AGREED | No |
| Maintainer | Diagnose, import again as the runbook says, restart the practice database, change code after a review | Restore over existing work, change a policy rule, decide how old evidence may be | Meera, proposed | **NOT AGREED** | No |
| Workflow owner | Rules for partial packets, age of evidence, and what people do meanwhile | Change who may see records | NOT AGREED | NOT AGREED | No |
| Source owner | Repair the source, correct a document, approve access | Ask us to change a stored version | NOT AGREED. The source is simulated | NOT AGREED | No |
| Security or data owner | Access, logs, and how long copies are kept | | NOT AGREED | NOT AGREED | No |
| FDE in the transition | Explain, watch, and correct gaps | Be the permanent support | Arjun | Nobody | Ends on a date that is not agreed |

Nina can explain the work. That does not make her the owner of the rules.

One person may have several roles. Write each role down, because the authority is different. In practice, Meera may restart a database. In production, somebody else may have to say yes.

## Support

- **Today:** only during an exercise, and only if the observer is there. Without that person, cancel the session.
- **Time zone, first answer, and repair target:** NOT AGREED
- **While people wait:** use the message in the matching section of the [runbook](../../ch09/worked-example/incident-runbook.md)

"Someone will look at it" is not an answer. If the source stops when Meera is away, **nobody** is responsible today.

## Escalation

| Situation | Ask | Today |
|---|---|---|
| The source refuses access, or sends wrong data | Source owner | No name. Stop, and keep the state |
| A second import fails | Service owner | No name. Stop |
| How old may the last check be? | Workflow owner | No rule. Do not use the evidence for a real decision |
| Somebody may have seen another team's record | Security owner | No name. Stop that use at once |
| A restore would lose newer work | Service owner, with the workflow owner | No name. Do not restore |

- **Route tested:** NOT RUN. Agree the time of a test in advance. Do not invent an emergency to see who answers.

## Access for the maintainer

| Meera needs to | Today | Tested? |
|---|---|---|
| Read the code and the documents | The repository is public | NOT RUN |
| Get a change accepted | Only the owner of the repository can do that | NOT RUN |
| Start, stop, and import | Her own computer, and her own practice password | NOT RUN |
| Read `asteria status`, refusals, and timing records | Anyone with database access can | NOT RUN |
| Restore a backup | There is no backup service | Not possible |

Meera uses her own accounts. She never gets Arjun's.

## The transition ends when

1. Meera finishes one recovery and one small change, and nobody gives a hint.
2. The service owner and the backup have accepted, in writing.
3. Each [open risk](open-risks-and-exit.md) has an owner.
4. One question has gone through the support route, and Arjun did not answer it.
