# Security review record: Arjun's version

**Nobody has reviewed this project.** The people who built it prepared this page, so that a reviewer can start quickly. They cannot fill in the decision.

- **What is ready for review:** the local application in mock mode. The [evidence](security-evidence.md) names the exact version
- **What cannot be reviewed yet:** sign-in, hosting, a live AI model, real messages, backups, and real records. They do not exist
- **Reviewer and role:**
- **Did the reviewer help to build it?**

## Findings that the builders already know

| Finding | Evidence | Status | Owner |
|---|---|---|---|
| Anyone at this computer can choose any practice user | [Trust map](trust-boundary-map.md) | Accepted only for local practice. It must be replaced before shared use | Not named |
| The database log can include the text of a refused row | [Evidence](security-evidence.md#what-we-found) | **Open** | Not named |
| Typed text is not checked for private details | [Data register](data-handling-register.md#text-that-people-type) | **Open** | Not named |
| Nobody owns retention, and one packet cannot be deleted | [Data register](data-handling-register.md) | **Open** | Not named |
| A database administrator can change the history | [Threat model](../../../docs/threat-model.md) | Known limit | Not named |
| There is no limit on the number of requests, so the list of refusals can grow | [Threat model](../../../docs/threat-model.md) | Known limit | Not named |
| Someone could record during a removal of access | [Evidence](security-evidence.md#what-we-found) | Corrected in this version. Please check it | |
| Someone could review their own packet after a change of role | [Evidence](security-evidence.md#what-we-found) | Corrected in this version. Please check it | |

## Findings from the reviewer

| Finding | Evidence | How serious | What will happen | Owner |
|---|---|---|---|---|
| | | | | |

- **Risks that remain:**
- **Decision:**
- **Date:**
- **Review again by:**

**A new review is needed when** a sign-in, a live model, a real record, a real message, or another computer is added, or when a permission rule changes.
