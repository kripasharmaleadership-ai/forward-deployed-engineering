# Data checks: Arjun's version

*Fictional teaching example. Scenario IDs come from the [data specification](../../../docs/05-data-and-fixtures.md). For actual results, see [connector evidence](connector-evidence.md).*

| Situation | Expected result | What the user sees | Next action and owner | Scenario |
|---|---|---|---|---|
| REC-302 is attached to REQ-103 but belongs to REQ-118 | Not used. The service date stays unknown | REC-302 was left out because it belongs to REQ-118 | Ask the source owner for the right confirmation | SYN-017, SYN-003 |
| REC-403 is attached to REQ-104 but belongs to REQ-118 | Not used. No gap, because other evidence is enough | The reason, and complete evidence | None | None |
| REC-501 has only a case reference | Not used. The link stays unresolved | Nobody has confirmed which request it belongs to | Ask the request-system owner | None yet |
| A team A user asks for a team B request | Refused | The request was not found | Check the ID, or ask the team lead for access | SYN-008 |
| A restricted record is attached to a request the user may see | Not used and not mentioned | Nothing about the record. A gap still shows if evidence is missing | Ask the source owner about the gap | Part of SYN-008 |
| The same page arrives twice | One copy of each version | No change | None | SYN-007 |
| REC-402 gets a version 2 | Version 1 is kept. New work uses version 2 | A note that a newer version exists | The analyst reviews the change | SYN-015 |
| REC-402 v1 arrives with different text | Import stops. The first copy stays | The import did not finish | Engineer asks the source owner | None yet |
| The service does not respond | A few retries, then stop | We could not check. The record may exist | Import again later, or contact support | SYN-006 |
| The service refuses access | No retry | The import did not finish | Engineer asks the source owner about access | None yet |
| A required field is missing | The whole page is refused | The import did not finish | Engineer asks the source owner about the change | None yet |

## Four words we keep apart

| Word | Meaning |
|---|---|
| **Missing** | We finished checking, and the record is not there |
| **Not checked** | We could not finish checking, so we do not know |
| **Unresolved** | Something is there, but we cannot rely on it yet |
| **Left out** | We decided not to use a record, and we can say why |
