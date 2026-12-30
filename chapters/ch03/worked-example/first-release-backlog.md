# First-release backlog: Arjun's version

*Fictional teaching example. Nothing in this list has been built.*

The order follows Nina's work. Each item ends with something she or the reviewer can see.

## 0. Answer the source question

- **Need:** Know whether each record can be matched to a request before we design the connection.
- **Accepted when:** The source owner has explained every field in the [example response](../source-sample.json), including how `case_reference` relates to `request_id`.
- **Depends on:** Source owner
- **Followed up by:** Arjun
- **Result checked with:** Technology lead

This does not block items 1 to 6, which use invented records. It does block a real source connection.

## 1. Open the right request

- **Need:** Nina sees only the requests she is allowed to work on.
- **Accepted when:** Nina can open REQ-104. When she tries a request from another team, she sees no content or identifying details.
- **Depends on:** Invented users and teams
- **Built by:** Arjun
- **Result checked with:** Nina and the security lead

## 2. See the sources and the gaps

- **Need:** Nina can tell what she has, what was left out, and what is missing.
- **Accepted when:** For REQ-103, the page leaves out REC-302 because it belongs to REQ-118. The service date stays unknown, and the page says who can help.
- **Depends on:** Item 1
- **Built by:** Arjun
- **Result checked with:** Nina

## 3. Prepare a packet that can be checked

- **Need:** The reviewer can check each important statement.
- **Accepted when:** For REQ-104, with a service date of 18 December 2025, the packet uses POL-EVID v1. It shows the reason and the passage.
- **Depends on:** Item 2 and [decision 001](decisions/001-policy-selection.md)
- **Built by:** Arjun
- **Result checked with:** Nina and the reviewer

## 4. Send a revision for review

- **Need:** The reviewer sees exactly what Nina sent.
- **Accepted when:** After Nina sends revision 1, nobody can change it. If she clicks twice, it is sent once.
- **Depends on:** Item 3
- **Built by:** Arjun
- **Result checked with:** Nina and the reviewer

## 5. Return a packet with a reason

- **Need:** Nina knows what to correct.
- **Accepted when:** The reviewer cannot return a packet without a reason. Nina sees the reason and starts revision 2.
- **Depends on:** Item 4
- **Built by:** Arjun
- **Result checked with:** Nina and the reviewer

## 6. See the history

- **Need:** The next reviewer can see what changed and why.
- **Accepted when:** Revision 1, the return reason, and revision 2 are all visible after the correction.
- **Depends on:** Item 5
- **Built by:** Arjun
- **Result checked with:** Reviewer

## Later

| Idea | Why it is not in this version | Look at it again when |
|---|---|---|
| Draft text with a language model | We first need to know whether the packet structure is useful | Reviewers have used the template version |
| Send follow-up messages | Needs a recipient, an approval, and protection from sending twice | The first version works and someone can approve sending |
| Other request types | They may use different date rules | The policy owner confirms the next rule |

## Change requests

| Request | Effect on scope, risk, and time | Decision | Decided by |
|---|---|---|---|
| Show why an attachment was left out | Supports the agreed purpose. Small addition to item 2 | Proposed: include | Pending with the charter |
| Send automatic follow-ups for missing dates | New action, approval, and risk of sending twice | Proposed: defer, and show the gap and its owner | Pending with the charter |
| Show the source connection on Friday | Access is not ready | Use invented records and say so | Operations manager, Thursday |

"Automatically approve complete packets" appeared in the [AI-written draft](../ai-draft-backlog.md). Arjun removed it because the assistant does not make review decisions.
