# Chapter 11 author handoff

Date: 2 January 2027
Reviewed repository commit: 8f17949ab27e150a6b7f622bd46e45aaf729edfb
Chapter: Leave Without Leaving a Dependency — Handoff and Reuse

## Story and scope

Meera is a new fictional prospective maintainer. She asks Arjun how to respond to a source failure, revealing that instructions and authority are different. The chapter follows the approved six-section index: ownership, exercises, maintenance, reuse boundaries, product feedback and a second context, and closure. Its ending prepares Chapter 12's truthful career evidence. No independent handoff is claimed.

The main AI-DLC focus is Maintenance with continuing Operation, returning to earlier phases when evidence requires it. The five names are the book's map, not an industry-mandated standard.

## Current project facts

There is no chapters/ch11 directory at the reviewed commit. A general handoff rehearsal template exists in docs/12-discovery-and-handoff.md. Chapter 9 provides builder recovery evidence and a runbook that no independent maintainer has followed. Chapter 10's materials exist, but participant exercises and adoption results remain NOT RUN. Production identity, hosting, regular backup service, support arrangements, and a live model are absent. The Chapter 10 UI/process proposals remain unbuilt.

## Proposed artifacts

Create chapters/ch11/README.md, templates and clearly labelled worked examples for:

1. ownership-and-support.md — scope, role, named primary/backup, authority, support hours/timezone, response versus recovery expectations, reporting and escalation. NOT AGREED where unaccepted.
2. maintainer-exercise.md — person/role, environment/commit, task, start state, permitted actions, stop conditions, documents used, assistance, verification, outcome, gap and next owner. Include source recovery and a bounded change. Actual result fields remain NOT RUN.
3. maintenance-register.md — data/source, policy, permissions, dependencies/runtime, database/backup, templates, runbooks and personnel; conditional prompt/model rows for a future authorised adapter. Include triggers, owners, checks, and recovery decisions.
4. reuse-decision.md — candidate capability, contract, local rules, data/permission boundary, sharing rights, second context, tests, maintenance owner, package/template/pattern trade-off.
5. handoff-acceptance.md — accepted scope/version, exercises, authority and support, unresolved risks, restrictions, transition and exit. Distinguish local training acceptance from production readiness.
6. open-risks-and-exit.md — condition, impact, owner, action/restriction, evidence and review date; access, account and retention inventory. No fabricated approvals.

Reuse existing runbooks and evidence rather than creating contradictory recovery instructions. Link precise files and prerequisites. A copy of a prior successful builder result is not a new maintainer result.

## Exercise design

Use invented data on an isolated disposable environment. State reset/destructive effects prominently and require target verification. Do not add live fault injection into shared systems. The source exercise should distinguish never imported from failed refresh after stored evidence. The maintainer should use status and the read-only journey check, preserve state, follow documented code-specific responses, and escalate outside authority. Do not add --write to the journey check without explicitly treating it as a state-changing exercise.

Use three recorded stages: demonstrated by builder, performed with assistance, independent attempt. No person means NOT RUN. A correct decision to stop can be a successful outcome. Record hints instead of hiding them.

A possible change exercise is Chapter 10 P2: separate not-imported messaging from removed-access messaging, without revealing hidden documents. It remains a proposal. Agree scope before implementation, preserve permission tests, and report before/after evidence. Do not alter expected tests just to match behaviour.

Restore and rollback exercises must state the actual proven limits. Image rollback remains unproven. Old code that runs but loses safeguards is not an accepted recovery option. A backup inside a container is not a durable service. Do not claim all data migrations roll back transactionally.

## Reuse exercise

The second context is a fictional purchasing workflow, not a customer. It requires complete evidence before submission, unlike the Asteria teaching rule that allows acknowledged gaps. Start with a paper contract and invented fixtures. Test the rule difference and separation of records, views and counts if implementation is agreed. Do not build a generic platform by default or change Asteria's current behaviour to fit the second context.

## Tools and limits

Use existing pytest, labelled-case runner and GitHub Actions where applicable. Promptfoo is optional future tooling for an explicitly authorised model evaluation; it is not integrated here. Do not add provider keys, an agent, live messaging, a public deployment, or real customer data for this exercise.

## Return to the author

Provide the exact commit and artifact paths; separate built, proposed, observed by builders, observed by an independent person, and NOT RUN. Report assistance, environment, test scope, errors, corrections and open decisions. Never turn a generated transcript into a human exercise result. Include what the receiving person could not do or was not authorised to do. These limitations are useful chapter evidence.
