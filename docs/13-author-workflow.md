# Git, publication, and author handoff

## Local repository

If the folder is not already a Git repository, initialise local Git when implementation begins. Preserve any existing repository. Use small reviewable commits for milestones; never rewrite user history. No remote is assumed. Ask for the actual remote URL only when publication is requested.

Create .gitignore covering .env and secret files, virtual environments, local DB files, caches, logs, generated temporary reports, and local exports. Keep a redacted .env.example, migration history, dependency lock, synthetic fixtures and meaningful test expectations tracked. Verify staged files before committing.

## Publication checklist

- Owner confirms repository account, visibility and right to publish all content.
- Choose code licence and sample-data/documentation terms explicitly. Do not invent an MIT/Apache grant or reuse the book's rights notice as a software licence.
- No real records, employer code, credentials or confidential screenshots.
- Fresh-clone setup tested; CI passing; known issues documented.
- README distinguishes mock, live, simulated action and hosted capabilities.
- SECURITY.md contains a real owner-approved reporting channel; do not invent an address.
- CONTRIBUTING.md explains scope, test commands, synthetic data and review expectations.
- Verify the actual GitHub URL before adding it to the manuscript.

## Release model

One maintained application, immutable edition/checkpoint tags and a chapter-evidence manifest. Keep post-publication updates separate from the edition used in print. Never move a published tag silently. Record corrective releases and errata.

Proposed checkpoint names are in docs/02-chapter-map.md; none exist yet. Create tag only when matching artefacts are implemented and checked. Do not label the entire finished application as an early chapter's build without explaining what is already present.

## Author handoff after each milestone

Create docs/author-handoffs/milestone-ID.md with:
1. Milestone and code commit if available; date and environment.
2. What actually works, what is mocked, and what remains unimplemented.
3. Exact setup/test/demo commands actually run and observed outcomes.
4. Fixture IDs and representative inputs/outputs safe for publication.
5. Diagrams/screenshots from actual implementation; captions and accessibility text.
6. Decisions and differences from the specification, with reasons.
7. Failure example and recovery steps relevant to the next chapter.
8. Chapter sections affected; proposed manuscript correction, without changing the index.
9. Remaining owner decisions and blockers.

Book writing will continue in a separate conversation. Update this handoff and docs/15-project-status.md so the author can use verified facts rather than rely on a coding session's memory.

## Diagrams

Use Mermaid source in Markdown for exact technical diagrams; optional draw.io source may accompany it. Show current workflow separately from future architecture. Export colour diagrams with readable labels for 7 × 10-inch pages, but do not claim print readiness until rendered in the manuscript. No diagram should imply a component exists when it is only planned.
