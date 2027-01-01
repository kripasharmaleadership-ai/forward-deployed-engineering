# Chapter 8 reconciliation and next-author handoff

**Date:** 31 December 2026.  
**Reviewed repository commit:** `8a3df742bf41411598488cb9b74d3f159113477f`.  
**Status:** Manuscript reconciled with the Chapter 8 implementation handoff and evidence. Repository tests were not independently rerun during this manuscript revision.

## Changes now reflected in the manuscript

- Section 8.2: coverage of 19 protected page addresses and 19 API operations, with permitted counterparts and local-identity limitations.
- Section 8.4: decision 0016 and the local permission-change race correction. Access-row locks establish the agreed ordering; they do not cover external identity systems or recall an existing download.
- Section 8.5: decision 0015 prevents finishing or returning a review by anyone who submitted any revision. There are no exceptions. Extending the rule to draft or note contributors remains undecided.
- Section 8.5: new follow-up history records identify the follow-up and version. Older missing details remain “Not recorded.” The approver is available through the related approval event.
- Section 8.5: decision 0017 records recognised page and API refusals without copying restricted content. Its coverage, administrator access, retention, and monitoring limits are explicit.
- Sections 8.5–8.6: application-log checks and PostgreSQL-log findings are distinguished. A refused row can expose an invented content marker in the database log. This remains open.
- Section 8.6: reported results are 251 passing tests, including 19 boundary tests, and 27 matching workflow cases. Nine of the initial 16 boundary tests failed before fixes. The mutation example explains how a missing recording step in a test was discovered and corrected.
- Practice section: existing templates and worked examples, migration 0004, boundary tests, and refusal inspection replace the previous proposed-work wording.

## Evidence provenance

The reports describe tests on Windows 11 with Python 3.13.1 and 3.12.5, PostgreSQL 17.5, and Edge. They identify base `bb503c1` plus then-uncommitted changes, code identifier `7120d895e7dadd7c`, and cases identifier `769b7b6a1a06c2bf`. The reviewed repository commit contains those reports; it must not be described as independently tested by the author. No release tag or independent security sign-off is claimed.

## Carry into Chapter 9

Continue with a local release and operations rehearsal. Shared hosting, real records, external delivery, and a live model each need their own design, authority, and evidence.

1. Resolve database logging with the database owner. The temporary lower-verbosity experiment is not a completed configuration change or regression test. Consider diagnostic loss and other logging paths.
2. Name monitoring and retention owners for refusal records, diagnostics, exports, and other copies. Do not invent retention periods.
3. Keep the independent review record blank until a real review takes place. Identify the release and residual-risk decision-maker.
4. Demonstrate only recovery and deployment behaviour actually implemented and exercised. Do not invent incidents, restore results, user comprehension, or saved time.
5. Preserve remaining owner decisions: draft/note contributor review eligibility, the linked review cycle, service-confirmation meaning, and usability/value acceptance criteria.
6. Preserve known technical limits: practice identity, administrator-editable history, unchecked private text, semantic draft limits, request-rate controls, selective deletion, and production backups.

The chapter retains the six approved headings, five-phase teaching framework, simple-English story, and vendor comparisons. The fictional review dialogue illustrates evidence; it is not a report of a real independent review.

---

## Archived original implementation brief — superseded where stated above

The text below preserves the brief sent before Chapter 8 implementation. Its baseline counts, missing-artifact observations, and open decisions are historical, not current status.

# Chapter 8 author and implementation handoff

**Chapter:** Trust Has Boundaries — Security, Compliance, and Human Control.
**Date:** 31 December 2026.
**Purpose:** Prepare verifiable project artifacts for the Chapter 8 manuscript and return corrections based on actual implementation evidence. This is a new work brief, not a report of a completed security review.

## Read first

Follow repository instructions and inspect current HEAD before acting. Read docs/08-security.md, docs/threat-model.md, docs/15-project-status.md, docs/02-chapter-map.md, the Chapter 6 and Chapter 7 handoffs, the current evaluation scorecard, and relevant services and tests. Extend the one maintained application and existing threat model; do not create a competing security framework.

The manuscript preserves the six approved section headings:

1. 8.1 Map sensitive information, actors, trust boundaries, and plausible misuse
2. 8.2 Enforce permissions, tenant separation, and safe secrets handling
3. 8.3 Treat documents and tool responses as untrusted input
4. 8.4 Bound tool execution and preserve meaningful human control
5. 8.5 Agree governance: review authority, audit records, retention, and escalation
6. 8.6 Demonstrate denial and recovery paths with the appropriate specialists

## Baseline observed during authoring

Read public main on 31 December 2026. The expected chapters/ch08/README.md and docs/author-handoffs/ch08.md paths returned 404. No new repository implementation or test execution was performed in the authoring turn.

Existing reported state: M0–M4 and M6 local mock work exists; 230 automatic tests after Chapter 7; independent security review, human sessions, and held-out evaluation have not run. Chapter 7 run records reference base 303fef2 plus changes not committed at run time. Do not assume that base commit alone identifies the complete tested code. Resolve and record current HEAD and the tested code and cases for your work.

The manuscript treats the following as documented limitations:

- Anyone controlling the local practice environment can select another practice user. Role/team checks are not production authentication.
- Loopback binding and blocked hosted mode help limit exposure, but a local proxy can still expose the service.
- Application history and snapshot protections do not resist a database administrator.
- No live model, agent, real external message, real source connection, or production identity exists.
- A permission update at the last instant may escape the enqueue recheck. Same-transaction reads alone do not prove immediate revocation.
- Free-form follow-up wording is not checked for private information.
- A follow-up has an evidence identifier, not a full evidence copy.
- A request size cap does not limit request rate.
- Semantic draft limits BAD-13 and BAD-14 remain.
- Retention, production deletion, backup, and independent review are not established.
- Self-review after a role change and the linked review cycle require owner decisions.

## Intended work

Prepare the local teaching artifacts and investigate defensive correctness using invented data. Keep hosted mode blocked and preserve the mock provider and no-delivery boundary. Do not enable sign-in infrastructure, cloud services, live providers, real credentials, external messaging, or shared hosting merely to complete this chapter.

Create a Chapter 8 README with prerequisites, exercise steps, expected outcomes, limits, and links. Provide templates and worked examples for:

- trust-boundary-map.md: actors, assets, input and output paths, trusted authority, and actual versus future components. Include Mermaid source for precise diagrams.
- permission-matrix.md: role, team/resource scope, operation, allowed result, denied result, implementation location, test, and status. Cover list, detail, source, draft, revision/history, review, export, queue, and follow-up paths that actually exist.
- security-evidence.md: checks run, exact commands, environment, code/case versions, expected and observed results, failures, fixes, and tests not run.
- data-handling-register.md: DB records, source copies, snapshots, free text, exports, diagnostics, and proposed backups. Record purpose, readers, copies, retention owner, decision status, and actual deletion capability. Leave unknown periods undecided.
- review-record.md: scope, named reviewer, findings, evidence, residual risk, decision, date, review trigger. Leave sign-off blank until an actual review occurs.

Add a responsibility map and decision log. Align the five teaching phases with work in Discovery, Inception, Construction, Operation, and Maintenance. Do not describe this as a universal five-phase vendor standard; AWS AI-DLC uses Inception, Construction, and Operations.

## Tests and analysis to prioritise

Inspect coverage first. Reuse meaningful tests and add checks only for concrete gaps.

| Area | Evidence sought | Boundary |
|---|---|---|
| Cross-team access | Denied bodies, sources, exports, metadata, and unchanged state; permitted counterparts work | Do not infer full coverage from one denial or status code |
| Alternate entry points | Browser and API enforce the same service rules | Hiding a button is not permission enforcement |
| Lost permission | Caller and approver rechecks; stale tab and recovery behaviour | Analyse the exact authority decision point |
| Concurrency | Coordinated permission change versus enqueue; document locks and ordering | Do not claim the race fixed without evidence and agreed semantics |
| Source content | Harmless instruction-like and HTML markers remain inert; no new destination or effect | This is mock application testing, not live-model injection resistance |
| Logging | Marker values do not leak through normal and error paths being tested | Never use a real secret or customer record as a marker |
| Local configuration | Hosted/debug identity protections behave as documented | Do not expose the server to test shared use |
| Queue recovery | Lost-response replay has no duplicate effect and respects current access | Keep local queue state distinct from delivery |
| Input limits | Actual bounds and limit failures are documented | Size and rate are different controls |
| Audit/history | Actor, resource, version, outcome coverage; administrator limits | Application append-only is not tamper-proof |

Use established security libraries for defensive validation if needed. Do not execute untrusted scripts or payloads; invented inert markers suffice for document-handling checks.

If a defect clearly violates an already approved rule, make a focused reversible fix and record detection, correction, and regression evidence. Do not silently choose new business policies. For changes requiring a policy decision, provide options, consequences, and the owner needed. Keep unapproved behaviours as proposals.

## Questions requiring owners

1. Must a reviewer be a different person from the historical submitter, including after role changes? Is an exception ever allowed and by whom?
2. What are the precise permission-revocation semantics at action time? What ordering can the local implementation enforce, and what remains for an external identity system?
3. Who owns retention and deletion for each copy, including exports? No fixed retention period is authorised by this handoff.
4. Who is the actual security reviewer and release/risk authority? Do not invent names, approval, or independent assessment.
5. Should the linked review cycle be implemented? This brief does not settle its workflow rules.

The unresolved meaning of service confirmation reference and Chapter 7 usability/value thresholds remain open; do not erase them when adding security artifacts.

## Vendor comparisons in the manuscript

The manuscript compares approaches, not benchmarked vendor superiority:

- Microsoft: explicit identity verification, least privilege, and lifecycle governance.
- AWS: limited permissions, protected connections, secret lifecycle management; AWS AI-DLC phase attribution.
- OpenAI: limit consequences beyond input filtering.
- Anthropic: layered defenses and meaningful human oversight without assuming guarantees.
- Google: deterministic controls combined with model-based defenses where justified.
- OWASP: explicitly identified 2025 prompt-injection and excessive-agency entries as risk prompts, not certification.

Cloud services, row-level security, separate tenant stores, external audit collection, and model-based detectors are discussed as future options. Do not mark them installed or required for the local exercise.

## Return to the author

Create docs/author-handoffs/ch08.md with:

- Exact tested commit or explicit uncommitted-state identifiers; real tag only if one exists.
- What works, what is mocked, what is proposed, what remains absent.
- Commands and environments actually run; results and failure evidence.
- One concrete teaching incident if found, including how it was detected. Do not invent user feedback or reviewer dialogue.
- Section-by-section manuscript corrections with evidence paths.
- Open decisions, residual risks, independent review status, and next step.

Keep the first failing evidence before fixes. Report NOT RUN where appropriate. Passing tests do not establish healthcare compliance, production tenant isolation, successful user comprehension, or approval to deploy.

Do not rewrite the chapter index or manuscript. Do not send messages, publish a release, deploy, or create a tag without the applicable user authorisation. This authoring handoff itself does not grant those actions.
