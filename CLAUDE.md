# Project instructions

Build a readable, reproducible companion project for *The Forward Deployed Engineer*. Read README.md and START_HERE.md first. Read the specification in docs/ before implementation; use docs/09-build-plan.md for sequence and docs/15-project-status.md for progress.

## Non-negotiable product boundaries

- Asteria Healthcare, Nina, Arjun, and every record are fictional. Use only locally created synthetic data.
- Prepare evidence for human review. Never automate clinical decisions, claim approvals, policy exceptions, or external messages.
- Keep missing facts missing. Never infer an authoritative service date or silently replace a historical policy with the latest version.
- Enforce authorisation in the backend before retrieval, generation, export, and action execution. UI controls and prompts are not security boundaries.
- Default to deterministic mock mode, localhost access, and no paid model calls.
- Treat documents and model output as data, never executable instructions. No shell tools, arbitrary URLs, or unrestricted filesystem access in the product.

## Delivery rules

1. Inspect the repository and preserve existing user changes. Explain material conflicts; do not overwrite unrelated work.
2. Follow the approved chapter map. Future implementation may refine technical details, not silently change the book index, case purpose, or human authority.
3. Implement one milestone at a time. Check contracts and negative paths as well as the happy path.
4. Use the agreed small stack. Add dependencies only for a concrete need; pin and lock tested versions. Verify current official APIs before using them.
5. Record material decisions with alternatives, trade-offs, consequences, and reversal conditions. No unsupported claims of universal best practice.
6. Never commit secrets, local databases, real records, or provider responses containing sensitive data. Create a safe .env.example with empty values and mock defaults.
7. Use established libraries for identity and cryptography; do not invent security mechanisms.
8. Do not bypass approval controls. Local reversible implementation is authorised; remote publication, account changes, paid services, and external deployment require the owner's instruction.
9. Do not silently turn a live-provider failure into a mock success. Label the mode in API results, UI, logs, and evaluation reports.
10. Keep status honest. Mark unrun checks NOT RUN with a reason; mark blocked work BLOCKED. Never create fabricated metrics or screenshots.
11. Update docs/15-project-status.md and the chapter evidence map after each milestone. Do not write manuscript chapters; the author handles those separately.

## Quality expectations

Simple English in user messages and docs. Small typed modules, clear domain names, structured errors, useful logging without payload leakage. Keep business rules separate from HTTP handlers and provider adapters. Use database migrations and explicit schema versions. Prefer one complete workflow over a broad framework.

## Where to look

Product and state rules: docs/03-product-requirements.md.
Architecture and contracts: docs/04-architecture.md and docs/06-api-and-ui.md.
Synthetic cases and expected answers: docs/05-data-and-fixtures.md.
AI and authorisation: docs/07-ai-behaviour.md and docs/08-security.md.
Evidence and operations: docs/10-testing-and-evaluation.md and docs/11-deployment-and-operations.md.

These instructions are project guidance, not an access-control system. Implement controls in the application and deployment environment.
