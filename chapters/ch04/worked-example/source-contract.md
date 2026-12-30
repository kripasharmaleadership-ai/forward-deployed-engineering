# Source contract: Arjun's version

*Fictional teaching example. It shows the draft after the follow-up conversations in Chapter 4.*

- **Source:** Asteria's document service
- **Status:** Draft. The source owner has not agreed it
- **Evidence we have seen:** One [example response](../../ch03/source-sample.json) with three documents. We have not called the service

## Fields

| Field | What we have seen | What it means | Can it be absent? | Who can confirm it | Status |
|---|---|---|---|---|---|
| `document_id` | A value on all three records | Names a document | Not in the sample | Source owner | Open: is it ever reused? |
| `document_version` | 1, 1, and 2 | Numbers the versions of a document | Not in the sample | Source owner | Open: what causes a new version? |
| `document_type` | Intake and service confirmation | The kind of document | Not in the sample | Source owner | Open: what other types exist? |
| `request_id` | REQ-104 on two records | The request the document supports | **Yes**, on REC-501 | Request-system owner | Open: is this the agreed identity? |
| `case_reference` | CASE-7731 on REC-501 | Comes from another part of the workflow | Yes, on two records | Request-system owner | **Open: how does it relate to a request?** |
| `updated_at` | A time in UTC | Not known | Not in the sample | Source owner | Open: which event does it describe? |

The sample does not show document text, access rules, page order, or deleted documents.

## Identity

- **Proposed:** source system, `document_id`, and `document_version` together name one version. The source owner must confirm that these values do not change.
- If the same three values arrive with different content, stop and ask. Do not overwrite the first copy.
- Two documents with the same text are still two documents.
- Only a confirmed `request_id` links a record to a request. See [decision 002](decisions/002-unresolved-source-identity.md).

## Versions and dates

| Date | What it describes | Used to choose a policy? |
|---|---|---|
| Received date | When the request arrived | No |
| Service date | When the service took place | Yes, under the proposed teaching rule |
| Policy effective dates | When a policy version applies | Compared with the service date |
| `updated_at` | A change in the document service | No |

## Access

Not known. We need to learn how the service tells us who may see a record.

## When something fails

Not known. Ask for one example each of an empty result, an outage, a limit on calls, and refused access.

## Changes

If an unexpected field or type arrives, our import stops and reports it. The source owner has not yet agreed how to warn us about a change.

## Open questions

| Question | Who can answer | Why it matters | Next review |
|---|---|---|---|
| How does `case_reference` relate to a request? Can one case have several requests? | Request-system owner, through the source owner | REC-501 cannot be used without this | After Friday's demonstration |
| What causes a new version? | Source owner | Reviewers must know what changed | After Friday's demonstration |
| How are access rules supplied? | Source owner and security lead | We must check access before showing a record | Before any real connection |
| Are pages always in the same order? How are deleted documents shown? | Source owner | Our import could miss changes | Before any real connection |
| How fresh must the data be? | Reviewer and operations manager | We cannot promise "up to date" without a definition | Before a pilot |

## What the synthetic service assumes

The companion project adds these details so that the code can run. They are **our inventions**, not facts about Asteria's service:

- each document has a `team_id` that decides who may see it, and `all-teams` for policies
- each document has short numbered passages
- pages have a fixed order and a `cursor` that continues from the last page
- new versions are added at the end
