# Trust map: Arjun's version

*The people are fictional. The map describes the real code in this repository.* It uses the same threats as the [threat model](../../../docs/threat-model.md), which has the full list of controls.

## What we protect

| Information or rule | What could go wrong for a person? |
|---|---|
| Records and packets of one team | Another team reads them through a page, a download, or an error message |
| Dates, quotes, gaps, and history | The wrong policy is used, or nobody can explain a review |
| The rule that people make the decisions | A finished review is mistaken for an approved claim |
| Access to the work | Nina cannot continue when a source stops |

## People and parts

| Person or part | We trust them for | We do **not** trust | Exists today? |
|---|---|---|---|
| Nina and other analysts | Judgement about their own team's packets | A name, role, team, or ID that a browser sends | Yes, as practice users |
| Reviewer | A second look at a packet | A review of their own packet | Yes, as a practice user |
| Someone at this computer | Nothing | **They can choose any practice user** | Yes |
| Source documents | To be stored exactly as they arrived | Any instruction or HTML inside them | Yes, invented |
| Draft provider | Nothing until its output is checked | Quotes, dates, and decisions in a draft | Yes, as a fixed template |
| Database administrator | To run the database honestly | Our controls do not limit this person | Yes, you are this person |
| Identity service | To say who someone is | | **No** |
| Live AI model | | Everything that it writes | **No** |
| Message service | | | **No** |

## Where trust changes

```mermaid
flowchart TD
    B[Browser: not trusted] -->|User, site, size, input| A[Application on this computer]
    S[Synthetic source: text not trusted] -->|Format. Shown only as text| A
    P[Fixed template: not trusted] -->|Every statement and quote| A
    A -->|Role and team| D[(Database)]
    A -->|Same check as the page| X[Downloaded file: out of our control]
    A -->|Only a type, a place, and a reference| L[Application log]
    D -->|Can include a refused row| G[Database log]
    I[Identity service: not built] -.-> A
    M[Live model: not built] -.-> A
    A -.-> N[Message service: not built]
```

| Crossing | What we check | What remains |
|---|---|---|
| Browser to application | The practice user exists, the action comes from our own page, and the body is under 64 KB | No sign-in, and no limit on the number of requests |
| Source to application | The format, the version, and the content hash | We cannot tell if the source itself is wrong |
| Provider to application | Quotes, dates, policy, and decision words | A real quote beside an unrelated statement passes |
| Application to database | Role and team in every query. For a change, the person's access is held until it is saved | An administrator can change anything |
| Application to download | The same check as the page | We cannot take back a file |
| Database to its own log | Nothing in our code can check this | **Open.** See the [finding](security-evidence.md#what-we-found) |

## Plausible misuse

| Someone could... | Control | What remains |
|---|---|---|
| Open an address from a colleague in another team | "Not found", with the same words as for a wrong address | The attempt is listed, but the list does not say which packet |
| Record a follow-up at the moment when access is removed | The change that is saved first wins | A future identity service needs its own answer |
| Become a reviewer and review their own packet | Refused, also for an earlier revision | Someone who only wrote the note is not stopped |
| Type private details into a note or a follow-up | A person reads it before it is recorded | **No automatic check** |
| Put this application on a network | Hosted mode does not start | A proxy on this computer could still share it |
