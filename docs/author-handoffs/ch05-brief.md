# Chapter 5 author handoff

Companion to The Forward Deployed Engineer Chapter 5, The First Useful Version — Build the Whole Workflow.

## Reviewed baseline

Repository commit: `9d919304add719671790d930df04862098ff65a5`.

The repository contains the Chapter 4 exercise, project foundation, synthetic source connector, CLI evidence and passage views, PostgreSQL storage, and unit/integration tests. The connector evidence report records 93 tests passing on the author's local Windows setup, with Python 3.12 and 3.13 checks. This authoring review inspected code and documentation but did not independently rerun those tests. Containers, macOS, and Linux remain unverified according to the report.

No API, web UI, packet workflow, runtime provider, production sign-in, or deployment exists at that commit. Chapter 5 describes planned M2/M3 behaviour. Do not mark it implemented because it appears in the manuscript.

## Friday's demonstration outcome

This is a new fictional story continuation, not a real user study or measured result. Record it separately from the original pre-demo plan.

- Friday is 6 March 2026. Nina, the operations manager, the reviewer, and Arjun attend.
- Arjun labels the page as a prepared illustration with invented data, no real source connection, and no runtime model.
- Nina tries the page herself.
- REQ-104: the reviewer requests the omitted policy passage, returns the illustrated packet with a reason, and Nina corrects the prepared second revision. The illustrated original history remains.
- REQ-103: Nina explains the missing service date, acknowledges that gaps remain, and identifies the next evidence owner. No date is borrowed from another request.
- The existing Thursday partial-packet decision is reaffirmed: review acknowledgement is neither complete evidence nor claim approval.
- The operations manager agrees to build the bounded local synthetic workflow. No pilot, shared deployment, measured saving, or live-model trial is agreed.
- Real-source mapping and customer policy confirmation remain open. Invented rules remain clearly labelled teaching rules.

## Important implementation distinction

Friday's missing policy passage is a deliberate paper-demo defect. Normal drafting must not intentionally generate missing/invalid citations to recreate it. Detectable citation failures stop before submission. Test return/correction using an otherwise valid packet that needs clearer explanation or an analyst note. Preserve the requested human review capability.

## M2 and M3 scope

Use the repository's existing architecture and requirements; inspect current CLAUDE.md and project guidance before implementation.

1. Extend the evidence service rather than duplicate its permission/request rules in browser code.
2. Add packet drafts, immutable submitted snapshots, review reasons, correction revisions, and permitted history views.
3. Keep lifecycle and completeness separate. Require acknowledgement of the current gap set before partial submission. Define what invalidates acknowledgement.
4. Add repeat-submission protection and expected-revision conflict handling. Do not rely on disabled buttons.
5. Introduce the intended API and local web UI with explicit schemas and error responses.
6. Add a deterministic mock provider using permitted snapshot passages. Track attempts separately from successful drafts.
7. Validate structure, permitted citation identities, exact quotations, deterministic facts, forbidden fields, and preservation of domain gaps. Human semantic review remains necessary.
8. Do not overwrite a valid saved draft when an attempt fails.
9. Keep analyst notes distinct from source-backed statements. Escape source and generated text; do not render generated HTML.
10. Preserve the local-practice identity limitation. A user selector is not authentication. Bind the practice web server to loopback; do not expose it as a shared service.
11. No live provider, external messages, autonomous actions, or deployment in this scope. No silent mock substitution for future live-provider failures.
12. Keep denied record metadata out of errors, exports, exclusions, and ordinary logs.

## Evidence to return after implementation

- Actual setup and launch commands for the reader's environment, plus known untested environments.
- Changed files and migrations; dependencies added and tested lock updates.
- Tests run and results; tests not run and reasons.
- Routine REQ-104 path: inspect evidence, draft, submit, return with reason, correct new revision, inspect history.
- Partial REQ-103 path: unknown date and unresolved REC-501 relationship preserved, current gaps acknowledged before submission, review does not close the underlying case.
- Negative evidence: wrong-request content excluded; restricted content not disclosed; fabricated/altered quotes rejected; failed attempts preserve saved draft; repeated submissions have one effect; stale edits conflict; submitted revisions immutable.
- Screenshots labelled local synthetic/mock, with no claims of a real pilot or model-quality evaluation.
- Update project status and author handoff using the resulting commit. Do not create a checkpoint tag before its stated verification is complete.

## Suggested Chapter 5 exercise files

`friday-demo-outcome.md`, `workflow-acceptance.md`, `baseline-comparison-plan.md`, `implementation-evidence.md`.

These are proposed outputs. No Chapter 5 files were committed during manuscript authoring. The repository and earlier chapter documents were not changed.
