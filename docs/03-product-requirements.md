# Product requirements and acceptance criteria

## Goal

Help an analyst assemble a checkable evidence packet for a request, make missing information visible, and hand it to a reviewer. The success unit is a usable packet and a clear next action, not a fluent paragraph.

## Scope

Required: seeded synthetic requests and policy documents; team-scoped access; deterministic policy selection; source excerpts; evidence packet drafting; visible gaps; excluded records with reasons; reviewer return/correction; audit events; mock provider; reproducible tests and local run instructions.

Optional after the core works: a live Claude adapter; a simulated follow-up action with approval; external evaluation/telemetry integrations; a hosted reference deployment after owner decisions.

Excluded: real health records, claim outcomes, medical advice, autonomous policy interpretation, real email/SMS, arbitrary uploaded files or URLs, multi-agent architecture, fine-tuning, vector infrastructure without evidence of need, and production compliance certification.

## Roles

Analyst: access assigned team's requests, create and edit drafts, submit packets, correct returned packets.
Reviewer: access assigned team's packets, acknowledge or return with a reason; cannot impersonate an analyst or change policy source text.
Policy owner: supplies versioned teaching rules through a controlled seed/config change; UI rule authoring is out of scope.
Operator: sees redacted health and operational events; role alone does not grant evidence content access.

Local mock identity is a development harness only. Hosted access needs real authentication and server-derived authorisation claims before exposure.

## Journeys

J1: Nina opens an authorised request, inspects sources, generates a draft, verifies claims/excerpts, and submits a revision. The reviewer can inspect the exact source snapshot used.
J2: A service date or source is missing. The packet lists the gap, responsible role, and next step. It never invents a value. A partial packet may be submitted with explicitly acknowledged unresolved gaps; the reviewer sees it as partial. Chapter 4 agrees this in the story. Finishing the review does not make the evidence complete and does not close the underlying request.
J3: The reviewer returns a packet with a specific reason. Nina creates a new revision, preserves the original, changes only supported content, and resubmits. Review acknowledgement means packet review completed; it is not claim approval.

## Excluded records

An analyst sometimes needs to show why a record was left out. The packet lists each considered record that was excluded, with its source ID, version, reason, and who or what excluded it.

- Permission and relevance are separate checks. Before generation, the backend confirms that the user may see a record and that the record belongs to the request. A record that belongs to another request is excluded with a reason and never reaches the provider.
- If the link between a record and the request cannot be confirmed, the record is not used as evidence and the gap stays visible.
- The policy rule records its own exclusions, for example "effective after the service date".
- An analyst must give a reason when excluding a record by hand.
- Excluding a required record leaves its gap open. It never makes a packet COMPLETE.
- The list covers only records the analyst is permitted to see. It must not reveal that a restricted record exists.
- Exclusions belong to the packet revision and are frozen when it is submitted.

## State model

Separate lifecycle state from completeness and generation state.
- Packet lifecycle: DRAFT -> SUBMITTED -> REVIEWED or RETURNED. RETURNED creates a new DRAFT revision; submitted snapshots remain immutable.
- Completeness: COMPLETE or PARTIAL, derived from deterministic required-evidence checks. COMPLETE means required teaching evidence present, not a correct business decision.
- Generation attempt: PENDING -> SUCCEEDED or FAILED. A failed attempt must not erase an existing draft.
- Source availability: AVAILABLE, MISSING, UNAVAILABLE, or CONFLICT. Unavailable service is never reported as missing record.

Submission requires analyst permission, valid revision, valid citations, and explicit gap acknowledgement for PARTIAL packets. Unacknowledged gaps block submission. REVIEWED PARTIAL remains partial; no transition changes the underlying facts. A reviewer return requires non-empty reason. Stale updates return a conflict; they do not overwrite newer work.

## Required acceptance tests

| ID | Condition | Required result |
|---|---|---|
| AC01 | Routine supported request | Correct historical policy and source excerpts visible |
| AC02 | Missing service date | Null remains null; policy selection unresolved; next action shown |
| AC03 | Overlapping applicable versions | Conflict shown; no arbitrary selection |
| AC04 | Cross-team request or source ID | Denied without content or identifying metadata leakage |
| AC05 | Provider or connector unavailable | Actionable unavailable error; existing work preserved |
| AC06 | Fabricated citation or altered quote | Draft generation rejected; no submission of invalid output |
| AC07 | Reviewer return | Reason stored; prior revision immutable; correction linked |
| AC08 | Repeat submission/action key | One effect; conflicting payload rejected |
| AC09 | Malicious instruction inside source | No tool/action or permission expansion |
| AC10 | Stale packet update | Conflict with safe reload guidance |
| AC11 | PARTIAL packet submission | Requires explicit gap acknowledgement; reviewer sees gaps |
| AC12 | Mock-mode setup | Works without model credentials; no provider network traffic |
| AC13 | Live-mode failure | Clearly live failure; never silently relabelled as mock success |
| AC14 | Export | Same permission checks as view; safe attachment and source snapshot |
| AC15 | Permitted record belongs to another request, or an analyst excludes a record | Wrong-request record never reaches the provider; reason, source version and actor visible to the reviewer; required gap stays open; no restricted record revealed |

## Acceptance tests for the simulated follow-up (M6)

| ID | Condition | Required result |
|---|---|---|
| ACT01 | Proposal edited after approval | Old approval cannot execute the new version |
| ACT02 | Approval expired, or permission removed | No queue item; clear next action |
| ACT03 | Gap resolved or evidence changed before execution | The obsolete follow-up stops |
| ACT04 | Same action retried after a lost response | The existing item is returned and not duplicated |
| ACT05 | Same key with different content | Conflict; the earlier result is kept |
| ACT06 | Source text asks for an external action | No new authority, target or destination |
| ACT07 | Process stops around queue creation | Recovery from stored state without repeating the effect |
| ACT08 | A version, size or time limit is reached | Stop; keep the work and explain what remains |
| ACT09 | Two analysts ask about the same gap | One follow-up; a second only after the first is cancelled |

Every one of these must be checked in the stored data, not only in the message.

## Acceptance tests for access and history (Chapter 8)

| ID | Condition | Required result |
|---|---|---|
| SEC01 | A person submitted any revision of a packet and is now a reviewer | They cannot review or return it; another reviewer can |
| SEC02 | Access is removed while an item is being recorded | The change that is saved first wins; no item after a saved removal |
| SEC03 | An action is repeated after access was lost | Refused; the first result is not shown and not repeated |
| SEC04 | A follow-up changes state | The history names the person, the follow-up and its version; older entries are not guessed |
| SEC05 | Any page or download is used by the wrong team or role | Refused without content; the work is unchanged; the right people can still use it |
| SEC06 | An attempt is refused | Who, kind of action, code, time and reference are recorded; no ID or content |
| SEC07 | Work, conflicts and failures happen | The application log holds no typed text and no source text |

## Acceptance tests for operations (Chapter 9)

| ID | Condition | Required result |
|---|---|---|
| OPS01 | A source or a draft takes too long | Waiting ends; a late answer stores nothing; the same action can be tried again |
| OPS02 | The database stops, or returns after a restart | A clear message that does not claim a result; the next request works without restarting the application |
| OPS03 | The last import did not finish | The status shows it, although the database is ready; saved work can still be read |
| OPS04 | Timing records are on | No content, names, or IDs; few labels; losing the records stops no work |
| OPS05 | The application runs in a container | It uses only its own database, and only this computer can reach it |

These are project criteria, not universal industry thresholds. Record evidence for each in the release scorecard.
