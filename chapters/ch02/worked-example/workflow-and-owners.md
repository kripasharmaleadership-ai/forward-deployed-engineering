# Workflow and owners: Arjun's version

*Fictional teaching example, based on the [case files](../case-files.md).*

## How the work happens today

```mermaid
flowchart TD
    A[Analyst opens the assigned request] --> B[Find records and policy]
    B --> C[Check that each record belongs to the request]
    C --> D{Enough evidence?}
    C -.->|Does not belong| X[Set aside and explain why]
    D -->|Yes| E[Write the note and mark ready]
    E --> F[Reviewer checks the packet]
    F -->|Accepted| G[Packet review finished]
    F -->|Returned with a reason| H[Analyst corrects the packet]
    H --> D
    D -->|No| I[Check message history for an earlier request]
    I --> J[Ask for the missing evidence]
    J --> K[Case waits]
    K -->|Evidence arrives| B

    classDef hidden fill:#ffeed2,stroke:#8a5a00,color:#17212b
    classDef waiting fill:#f8dcd6,stroke:#9b3d2b,color:#17212b,stroke-dasharray:5 4
    class I hidden
    class K waiting
```

- **Orange:** a real step that the operating guide does not mention.
- **Red, dashed:** the case waits, and the queue does not show who is following it up.

An editable copy is in [workflow-map.drawio](workflow-map.drawio).

This is a simplified map from three cases with one analyst. Other analysts may work differently. For example, Nina also checked the message history in the routine case.

## Handoffs

| From and to | What is sent | How the receiver knows it is ready | Who owns it while it waits | How the sender learns it was rejected |
|---|---|---|---|---|
| Analyst to reviewer | The packet | The analyst marks it ready | **Unresolved** | The reviewer returns it with a reason |
| Reviewer to analyst | A returned packet and a reason | It comes back to the analyst | **Unresolved** | Does not apply |
| Analyst to evidence owner | A request for a missing record | A message is sent | **Unresolved.** Some follow-up is in personal messages | Not known yet |

Every handoff has an unresolved owner while the case waits. A visible owner and status might help without any AI.

## Tasks and decisions

In Chapter 1, Arjun put his own name on every task. Here the team separates following up a question from doing the work or making the decision.

| Task | Doing it | Can decide | Next review |
|---|---|---|---|
| Identify the source owner | Technology lead | Technology lead | Scoping discussion |
| Arrange reviewer time | Operations manager | Operations manager | Scoping discussion |
| Bring the findings together | Arjun | Not a decision | Scoping discussion |
| Confirm which date selects the policy | Unresolved | Policy owner | Scoping discussion |
| Approve the use of case records | Unresolved | Data owner | Scoping discussion |
| Confirm what makes a packet acceptable | Unresolved | Reviewer | Scoping discussion |
| Confirm the field that links a record to a request | Unresolved until the source owner is identified | Source owner | Scoping discussion |
| Agree who supports the service | Unresolved; one colleague is proposed | Operations manager to confirm | Scoping discussion |

"Unresolved" is not a failure. It tells the team what to settle at the next meeting.
