# Options and approach: Arjun's version

*Fictional teaching example. It shows the team's thinking on Thursday afternoon.*

## 1. Compare the tasks

Deciding case outcomes is outside this project's authority, so it is not compared here.

| Task | Whose work might improve? | Can we build and support it? | What if it fails? | Access |
|---|---|---|---|---|
| Prepare evidence | Nina and the reviewer, through less searching and repeated checking. Not measured yet | Partly known. We must check that sources supply request numbers and versions | A wrong or missing record misleads the reviewer. The reviewer can catch it only if the evidence is visible | **Unconfirmed** for real records. Invented records are available |
| Send follow-ups | Nina, through less manual chasing. Not measured yet | Unknown. Nobody has agreed the recipients or the approval | A message goes to the wrong person, or goes twice | **Unconfirmed.** Nobody has approved sending |

**First task to scope: prepare evidence.** It fits all three journeys, and it keeps missing information visible. It will not supply a missing date. We still need to test whether it helps.

A colleague's scoring sheet gave the highest total to deciding outcomes. We did not use it, because a total can hide a missing permission.

## 2. Choose the simplest approach for each part

| Part of the work | Approach | Why is this enough? |
|---|---|---|
| Avoid asking twice for the same document | Process change: show who is following up | The information exists but is in personal messages |
| Explain the three dates | Clearer labels | People need the meaning, not generated text |
| Check permission | Rule in the backend | The answer must be the same every time |
| Check that a record belongs to the request | Rule that compares request numbers | A direct match can be tested |
| Choose the policy version | Confirmed rule, for one request type | Dates can be compared. Unclear cases stay unresolved |
| Draft the packet text | Template first | It shows whether the packet structure is useful, at no model cost |
| Check what the statements mean | Person | A real quotation can still fail to support a statement |
| Review the packet | Authorised person | This decision is outside the assistant's authority |

**What would make us try a language model?** Reviewers find the template text hard to use, and a test shows that model drafts save review effort without adding unsupported statements. A template result tells us nothing about model quality.

## 3. The path from source to reviewer

```mermaid
flowchart TD
    A[Record from a source] --> B{May this user see it?}
    B -->|No| X[Deny access and reveal nothing]
    B -->|Yes| C{Does it belong to this request?}
    C -->|No| Y[Leave it out and show the reason]
    C -->|Not clear| Z[Do not use it, and show the gap]
    C -->|Yes| D{Is the service date confirmed?}
    D -->|No| G[Keep the date unknown and show who can help]
    D -->|Yes| E[Apply the confirmed policy rule]
    E --> F[Draft with a template or a model]
    G --> F
    Y --> F
    Z --> F
    F --> H[Analyst checks the packet]
    H --> R[Authorised person reviews it]

    classDef stop fill:#f8dcd6,stroke:#9b3d2b,color:#17212b
    classDef gap fill:#ffeed2,stroke:#8a5a00,color:#17212b
    classDef human fill:#dbeee2,stroke:#34495e,color:#17212b
    class X stop
    class Y,Z,G gap
    class H,R human
```

An excluded record passes only its reason to the draft, never its content. Green steps are done by people. This is a planned design, not a working system. An editable copy is in [evidence-path.drawio](evidence-path.drawio).

## 4. Build, buy, or adapt

Another team has a document tool. We have asked to see it with three invented cases: routine, missing date, and an attachment from another request.

| Need | Other team's tool | Small custom service |
|---|---|---|
| Checks which request a record belongs to | Not demonstrated | Planned |
| Shows source versions | Not demonstrated | Planned |
| Shows why a record was left out | Not demonstrated | Planned |
| Keeps review history | Not demonstrated | Planned |
| Runs in an approved environment | To be confirmed | To be confirmed |
| Has a support owner | To be confirmed | One colleague proposed |

**No choice has been made.** If the existing tool meets these needs with less support work, we should use it.

The book's companion project uses a small custom service so that readers can inspect every check. That is a teaching choice, not advice for every customer.

## 5. Investigate the biggest unknown

- **Question:** Can the approved interface return a request number and a document version for each record?
- **Who can show us:** The source owner
- **Finished when:** We have an example response, a description of each field, and any access limits
- **If the answer is no:** Look for another source, or keep a manual matching step
- **Status:** An [example response](../source-sample.json) arrived on Thursday at 16:40. One document has no request number. It has a `case_reference` instead, and nothing explains how the two are related. **This question is still open.**
