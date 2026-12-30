# Role map: Arjun's version

*Fictional teaching example. It shows what the team knew at the end of Chapter 1.*

Dashed boxes show roles where the person is not confirmed yet.

```mermaid
flowchart LR
    NINA["<b>Analyst: Nina</b><br/>Shows how the work is done"]
    SPONSOR["<b>Sponsor: operations manager</b><br/>Decides on time and funding"]
    TECH["<b>Technology lead</b><br/>Finds the source-system owners"]
    SEC["<b>Security lead</b><br/>Reviews how data is used"]
    ARJUN["<b>FDE: Arjun</b><br/>Builds, tests, records limits,<br/>and follows up open questions"]
    REV["<b>Reviewer</b><br/>Decides the review"]
    SRC["<b>Source owner</b><br/>Confirms fields and meaning"]
    DATA["<b>Data owner</b><br/>Decides permitted data use"]
    POL["<b>Policy owner</b><br/>Decides which version applies"]
    SUP["<b>Support owner</b><br/>Responds to failures after launch"]
    REL["<b>Release approver</b><br/>Decides when users get access"]

    NINA --- ARJUN
    SPONSOR --- ARJUN
    TECH --- ARJUN
    SEC --- ARJUN
    ARJUN -.- REV
    ARJUN -.- SRC
    ARJUN -.- DATA
    ARJUN -.- POL
    ARJUN -.- SUP
    ARJUN -.- REL

    classDef known fill:#d9e9f3,stroke:#34495e,color:#17212b
    classDef fde fill:#dbeee2,stroke:#34495e,color:#17212b
    classDef open fill:#ffeed2,stroke:#8a5a00,color:#17212b,stroke-dasharray:5 4
    class NINA,SPONSOR,TECH,SEC known
    class ARJUN fde
    class REV,SRC,DATA,POL,SUP,REL open
```

An editable copy is in [role-map.drawio](role-map.drawio).

| Role | Person | Supplies | Decides | Status |
|---|---|---|---|---|
| User | Nina | How the work is done, suitable example cases | Nothing about policy or data access | Confirmed |
| Sponsor | Operations manager | Time with a reviewer | Whether the business funds the work | Confirmed |
| Technology lead | Technology lead | Names of the source-system owners | To be confirmed | Confirmed |
| Security contact | Security lead | Limits on where information may travel | Which security controls are needed | Confirmed |
| FDE | Arjun | Engineering work, test evidence, status updates | How to do the engineering work assigned to him | Confirmed |
| Reviewer | Unknown | What makes a packet acceptable | The review of each case | Operations manager is arranging time |
| Source owner | Unknown | Available fields and what they mean | Changes to the source system | Technology lead is finding the owner |
| Data owner | Unknown | Approved way to get examples | Whether examples may be used, and by whom | Arjun to ask the technology lead |
| Policy owner | Unknown | The rule for choosing a version | Which policy version applies | Arjun to find |
| Support owner | Unknown | Support needs and working hours | Who responds to failures | Arjun to raise with the operations manager |
| Release approver | Unknown | Conditions for release | When users get access | Arjun to raise with the operations manager |

## What to notice

- Six owners are unknown. The map is still useful because each gap has a next step.
- The technology lead can explain the systems. That does not make them the policy owner.
- A colleague offered Arjun the full folder of records. Sending it was easy, but nobody had confirmed that he was allowed to use it.
