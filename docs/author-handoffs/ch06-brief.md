# Chapter 6 author handoff

## Baseline and evidence boundary

Manuscript: When AI Can Act — Set Limits on Agents.
Reviewed repository commit: `f75262dff6293c97428ac540af8a6a77aafa3296`.

The Chapter 5 local web/API packet workflow and deterministic mock exist. Its implementation report records 175 tests; these were not independently rerun during authoring. The action queue described in Chapter 6 does not exist at this snapshot. No live model, real source, production identity, external message, or deployment is implied.

## Story developments

Nina asks for help preparing follow-ups for the gaps in REQ-103. Arjun separates drafting, approval, and execution. The initial recommendation is a fixed workflow with a local simulated follow-up queue, not an autonomous agent. A later model or agent comparison needs separate authorisation and evidence.

New fictional owner decision: preserve a reviewed packet unchanged and allow an authorised analyst to explicitly start a new, linked review cycle when new evidence arrives. The operations manager and reviewer agree this in the story. This is a proposed extension requiring its own decision record, requirements, and tests. It is not implemented and must not be silently added as part of queue execution. A manual process can bridge the gap meanwhile.

## Gate and implementation order

The existing build plan puts M4 evaluation before M6 simulated actions. Preserve that gate. Chapter 7 explains evaluation in more depth, but reading order is not implementation permission. Do not treat the existing test count as evidence for new action controls.

Read current repository instructions and resolve contracts against the latest implementation before making changes. Complete M4 evidence, then the bounded M6 simulation. No live provider or MCP server is required for this exercise.

## Proposed action contract

- Read permitted evidence through the existing service.
- Prepare one proposal per run for a known request/gap and allowed target role.
- Include only the minimum evidence necessary. No arbitrary destination or external address.
- Store proposal version, exact text, target, request, source snapshot, creator, expiry, state, and approval identity.
- Approval binds to the exact version. Editing text or target, changed evidence, expired approval, or lost permission blocks execution or requires renewed review.
- The model cannot approve, widen scope, choose a new tool, or create an approval token.
- Execution rechecks current authority and state, then transactionally records one local queue item, consumes approval, and records the result.
- Scope action keys by actor, action, and request. Same key/same content returns prior result; same key/different content conflicts.
- Treat business duplicates separately: two new proposals with different keys may ask for the same evidence. Define outstanding-item and reminder rules with the owner.
- Retain clear states. Enqueued is not sent, delivered, answered, or gap resolved.
- Preserve local-only practice identity. A practice user selector is not production authentication.
- Display “Simulated — nothing sent”. No external delivery, browser automation, shell execution, or arbitrary tool executor.
- Bound work by steps, time, input/output sizes, retries, and proposal expiry. Later live trials also need token and cost limits. Do not loop while waiting for human approval.

## Required evidence

Test altered/expired approvals, denied access, changed evidence, resolved gaps, repeated requests, conflicting keys, crash/restart recovery, source instructions attempting to widen authority, and exhausted budgets. Inspect database effects as well as error messages. Include concurrent approval/edit/execute tests appropriate to the implementation.

Confirm that a failed or stopped action preserves the existing packet and proposal history. Include both retry duplicates and independently proposed business duplicates. A new-cycle extension requires its own history/access tests and must never mutate the old reviewed snapshot.

Report actual commands, environments, results, skipped checks, known limits, and resulting commit. Do not claim model-quality improvement or measured time saving from a mock simulation.

## Manuscript and reference approach

Chapter 6 uses official guidance from Anthropic, OpenAI, Microsoft, Google, AWS, and MCP. The sources support specific principles; the Asteria architecture is the book's application of those principles, not a shared vendor standard or endorsement. Keep vendor comparisons tied to customer need and trade-offs.

Suggested exercise outputs: `action-brief.md`, `tool-contracts.md`, `approval-and-recovery.md`, and `action-evaluation-plan.md`. They are proposed outputs, not existing files in the reviewed snapshot.

No repository files were changed or committed during this authoring turn.
