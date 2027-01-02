# Discovery artefacts and reusable templates

## Worked discovery brief — fictional teaching example

This is a short summary. The full Chapter 2 exercise, with case notes and a worked example, is in [chapters/ch02](../chapters/ch02/README.md).

Decision: is evidence preparation a suitable bounded first improvement?
User/task: Nina prepares a packet for an authorised reviewer.
Observation: a returned packet contained a policy link but did not make applicability checkable. An unfinished case lacked confirmed service-date evidence. A message-history check prevented repeat requests.
Reported explanation: Nina says date selection is sometimes unclear.
Hypothesis: explicit source/version evidence and visible gaps could reduce repeated checking.
Alternative: unclear rules or missing ownership could remain even with a better interface.
Next check: policy owner confirms date rule; reviewer assesses an example packet with a cited passage and applicability explanation.
Limit: selected walkthroughs establish possible failure modes, not frequency, savings or general prevalence.
Recommendation: scope an evidence-preparation prototype while resolving access/rules and measuring a broader baseline.

## Current workflow

```mermaid
flowchart TD
  A[Gather permitted evidence] --> B[Check packet readiness]
  B -->|Enough evidence| C[Reviewer checks packet]
  B -->|Gap| D[Named owner supplies evidence]
  D --> B
  C -->|Return with reason| B
```

The application may support a partial packet with visible gaps under the invented teaching rules. This does not mean every real organisation permits partial submission.

## Responsibility map

| Role | Contribution | Decision boundary |
|---|---|---|
| Analyst | Demonstrates work; checks draft | Can prepare/submit permitted evidence |
| Reviewer | Explains useful evidence; returns gaps | Reviews packet, not model permissions |
| Policy owner | Confirms applicability rules | Resolves policy ambiguity |
| Data owner | Confirms source and access | Authorises permitted data use |
| Sponsor | Prioritises outcome and capacity | Funds bounded engagement |
| Operator | Plans support and recovery | Operates approved service |
| FDE | Integrates, tests, records evidence | Escalates decisions outside remit |

## Baseline worksheet

Record case type, selection method, observation period, active person-minutes, waiting time, elapsed time, rework reason, completion status and measurement timestamp. Preserve unfinished cases. Distinguish working hours from calendar time. Walkthroughs with interruptions are not clean time studies. Use synthetic examples until a separately authorised study exists.

## Engagement charter template

A blank charter and a completed example are in [chapters/ch03](../chapters/ch03/README.md).

Problem; user; intended outcome; in-scope journey; non-goals; source permissions; dependencies; chosen baseline; acceptance criteria; owners; release/rollback conditions; stop conditions; open questions; decision/date. Proposed teaching stop conditions: required data permission absent, unclear rule owner, serious unresolved access flaw, or insufficient evidence of usefulness. Do not fill approval fields with fictional real-world sign-off.

## Adoption worksheet

The templates and worked examples are in [Chapter 10](../chapters/ch10/README.md). No trial with people has run.

Define eligible user/task population and observation window. Record attempted tasks, completed tasks, returned tasks, abandonment and reason where known. Separate task events from user counts. Synthetic telemetry can exercise the report but cannot prove adoption or financial value. Compare like cases and include changes in workload and staff experience.

## Handoff rehearsal template

The templates, a task sheet, and an observer guide are in [Chapter 11](../chapters/ch11/README.md). No independent person has done the exercise.

Maintainer; environment/commit; exercise; instructions used; actions observed; recovery verified; questions requiring original author; missing documentation; remaining risk; owner/date. Exercises: source unavailable; rotate a development secret without disclosing it; restore backup; change a policy fixture and run regression; reject an unauthorised source; roll back an application version.

## Portfolio template

The templates and worked examples are in [Chapter 12](../chapters/ch12/README.md).

Problem; scope; your actual contribution; architecture; trade-offs; tested evidence; failures corrected; limitations; what remains simulated; next learning step. Never describe fictional cases as customer experience or claim production scale from a local demonstration.
