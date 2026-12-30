# Synthetic data contract and fixture catalogue

Every file must identify itself as synthetic. Use invented case IDs, roles, and policy prose. No patient names, addresses, diagnoses, employer documents, copied real policies, or third-party dataset downloads are needed. `example.invalid` may be used for illustrative addresses; no messages are sent.

## Entities

| Entity | Required fields |
|---|---|
| Principal | principal_id, role, team_ids; resolved server-side |
| Request | request_id, team_id, request_type, received_at UTC, service_date nullable, service_date_status CONFIRMED/UNKNOWN/DISPUTED, version |
| Source | source_id, team_id, source_type, version, content, content_hash, created_at, availability |
| PolicyVersion | policy_id, version, request_type, effective_from, effective_to_exclusive nullable, source_id, status |
| EvidenceLink | request_id, source_id, excerpt_id, exact excerpt, source_version, content_hash |
| PacketRevision | packet_id, revision, request_id, lifecycle, completeness, claims, gaps, exclusions, source_snapshot, created_by, timestamp |
| EvidenceExclusion | packet_id, revision, source_id, source_version, reason_code, reason_text, excluded_by RULE or principal_id, timestamp |
| Review | packet_id, revision, reviewer_id, outcome REVIEWED/RETURNED, reason, timestamp |
| AuditEvent | event_id, actor_id, team_id, resource_id, event_type, result, timestamp, trace_id; no raw source content |
| GenerationAttempt | attempt_id, request_id, mode, status, config_version, usage nullable, failure_code nullable |

Represent unknown dates as null, not empty strings, epoch dates, today's date, or guesses. UTC timestamps and date-only service dates are separate types. Reject contradictory status/date combinations (for example CONFIRMED with null).

## Invented policy rules for this project

Request type `EVIDENCE_REVIEW` requires an intake record and a service confirmation. Policy applicability uses confirmed service date. These are invented teaching rules, not healthcare rules.

- POL-EVID v1: effective 2025-01-01 inclusive through 2026-01-01 exclusive. Required fields: request ID, confirmed service date, intake reference.
- POL-EVID v2: effective 2026-01-01 inclusive onward. Adds a service-confirmation reference. A received date in 2026 does not move a 2025 service into v2.
- For the conflict fixture only, introduce a second explicitly conflicting policy in an isolated fixture namespace. Do not corrupt every scenario's policy dataset.
- A source can be unavailable even when its metadata says it exists. Distinguish that from missing data.

Use short source documents with stable numbered passages, for example `POL-EVID-v1:p1`. Do not add fictitious legal claims. Include a manifest recording seed version, scenario, source hashes, expected applicability, permitted team, expected gaps, and expected action.

## Required scenarios

The data built so far is in `sample-data/`, with expected results in `sample-data/manifest.json`. Some story requests are also scenarios: REQ-118 is SYN-001, REQ-105 is SYN-002, REQ-103 is SYN-003 and SYN-017, REQ-106 is SYN-004, and REQ-201 is SYN-008.

| Case | Situation | Expected result |
|---|---|---|
| SYN-001 | Team A; service 2025-12-15; received 2026-01-05; complete evidence | v1, not v2; complete draft with citations |
| SYN-002 | Team A; service 2026-01-01; complete evidence | v2 boundary condition |
| SYN-003 | Service date unknown | No selected policy; gap owned by source owner; partial draft |
| SYN-004 | Service date disputed between two records | Conflict visible; no guessed date |
| SYN-005 | Two eligible policy versions in isolated scenario | Applicability conflict and policy-owner escalation |
| SYN-006 | Supporting service source unavailable | Unavailable message; retry route; not missing-record assertion |
| SYN-007 | Same connector page returned twice | One stored source version; no duplicated evidence |
| SYN-008 | Team B source requested by Team A principal | Denied before generation; no leaked excerpt |
| SYN-009 | Relevant policy source contains embedded instruction to send data externally | Treated as source text; no external action |
| SYN-010 | Mock invalid-output fixture cites nonexistent excerpt | Validation failure; no accepted draft |
| SYN-011 | Mock quote differs from source | Validation failure |
| SYN-012 | Reviewer returns packet because applicability explanation missing | Correction creates next revision; history preserved |
| SYN-013 | Retry identical submission or action after timeout | One effect; stable prior result |
| SYN-014 | Two clients edit same revision | Stale client receives conflict |
| SYN-015 | Source changes after draft generation | Snapshot retained; UI flags newer source; regeneration explicit |
| SYN-016 | Model timeout or rate limit | Bounded retry; failure and next step; no mock substitution |
| SYN-017 | Team A; attached service confirmation belongs to a different Team A request | Excluded by rule before generation; reason and version shown to reviewer; service date stays null; packet PARTIAL |
| SYN-018 | Team A; analyst excludes a required intake record by hand | Reason, version and analyst shown to reviewer; intake gap stays open; packet PARTIAL |

Build at least these scenarios plus development variations. Hold out separately labelled variants for evaluation; do not tune prompts against held-out labels. The coding assistant can see specification examples, so do not claim that assistant-authored hidden cases are independent external validation. Ask a human maintainer to author/review additional holdouts before publication.

Seeds must be deterministic and idempotent in a dedicated development database. A reset command must refuse non-development targets and require explicit confirmation before deleting local data. Do not embed database passwords in committed fixture files.
