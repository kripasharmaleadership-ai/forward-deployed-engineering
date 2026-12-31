# Threat model

This describes the application after milestone M6: one computer, invented data, practice users, a mock provider, and a simulated follow-up queue. It is the author's own analysis. No independent person has reviewed it, and it is not a compliance statement.

## What we protect

- Records and packets of one team, from people in another team
- The truth of a packet: its quotes, gaps, dates, and history
- The rule that a person makes every decision

## Where trust changes

```mermaid
flowchart TD
    P[Person and browser: not trusted] -->|Check the user, the site, and the input| A[Application]
    S[Text from source documents: not trusted] -->|Check the format. Show it only as text| A
    M[Draft provider: not trusted] -->|Check every statement and quote| A
    A -->|Check the role and team in every query| D[(Database)]
```

## Threats and controls

| Threat | Control | Evidence | What remains |
|---|---|---|---|
| Someone opens another team's request | Role and team are part of every query. "Not allowed" and "does not exist" look the same | AC04, DEV-11, DEV-12 | **Anyone at this computer can choose any practice user** |
| Someone reaches the application from another computer | It listens on `127.0.0.1` only, and hosted mode does not start | `test_hosted_mode_does_not_start` | A proxy set up on this computer could still expose it |
| Another website sends an action | The origin and the host name are checked | `test_another_site_cannot_send_an_action`, `test_another_host_name_is_refused` | |
| A source contains instructions | Text is never run. A provider has no tools, and no action exists that sends data. A follow-up includes no text from a record, and its role comes from the gap | AC09, ACT06, DEV-10 | **No live model has read such a text** |
| A source or note contains HTML | Everything is escaped, and scripts are blocked | `test_syn_009_...` | |
| A draft invents a source, a quote, or a known date | The whole draft is refused | AC06, BAD-01 to BAD-08 | |
| A draft states a decision | Unknown fields and common decision words are refused | BAD-09 to BAD-11 | Other wording can pass |
| A real quote sits beside a statement that it does not support | A reviewer reads every packet | BAD-13, BAD-14 | **The automatic checks cannot find this** |
| A confirmation disagrees with the request | The date becomes disputed and no policy is chosen | DEV-16, DEV-17 | Only dates in passages that mention a service are compared |
| Someone reviews a packet that they submitted | None. A person has one role, but if the role changes it is allowed | We tried it by hand | **The owner must decide whether a second person is required** |
| Someone changes a submitted packet | A database trigger refuses it | AC07 | A database administrator can remove the trigger |
| Someone changes the list of actions | The application only adds to it | `services/packets.py` | A database administrator can change it |
| A repeated or old action causes damage | Action keys and change numbers | AC08, AC10 | |
| An old approval is used for new words | An approval names one version. The service and the database both check it | ACT01 | |
| An approved follow-up is out of date | Time, gap, evidence, caller, and approver are checked again before it is recorded | ACT02, ACT03 | Permission is read inside the same transaction, but a change in the last instant can still be missed |
| The same question is asked twice | Action keys, and one open follow-up for each gap | ACT04, ACT09 | |
| Someone types private details into a follow-up | The page asks for the least information, and a person approves the exact text | None. No test can judge this | **The text is not checked for private details.** Nothing leaves the computer today |
| Someone thinks that a message was sent | Every follow-up page says "Simulated — nothing sent" | `test_follow_up_journey_in_the_pages` | No reader has been asked |
| A very large request slows the application | Requests over 64 KB are refused | `test_a_very_large_request_is_refused` | There is no limit on the number of requests |
| Private text appears in logs or errors | Only an error type, a place, and a reference are logged | `test_an_unexpected_failure_does_not_show_or_log_its_message` | |
| The source itself is wrong | Nothing here can detect a wrong `request_id` | [Chapter 4](../chapters/ch04/README.md#look-inside) | **The source owner must confirm it** |

## Not covered

Real sign-in, encryption, backups, deleting data on request, dependency scanning, and hosting do not exist yet. Each one is needed before real records or shared use.

## Look at this again when

- A follow-up could leave this computer
- A live model is connected (M5)
- Anyone else can reach the application

## Review record

| Item | Value |
|---|---|
| Reviewer | Not reviewed |
| Decision | None |
| Date | |
| Review again by | |
