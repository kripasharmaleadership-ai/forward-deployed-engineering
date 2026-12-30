# Start here — feed the project to Claude Code

## What you need now

You already have VS Code and Claude Code. Open the extracted pack as your project root. Let Claude inspect available Python, Git, and Docker versions before installing anything. Do not paste credentials into chat, source files, screenshots, or book examples.

The first build requires no application model API key. Claude Code access does not establish that you have a separately configured or funded application API account. Leave live generation disabled until you choose it.

## First prompt: ready to paste

> Read CLAUDE.md, README.md, and docs/01-book-context.md through docs/15-project-status.md. Treat these as the project specification. Inspect the existing directory before changing it and preserve unrelated files. Build the Asteria Evidence Assistant in milestone order from docs/09-build-plan.md. Start with M0 and M1 only: establish the reproducible project skeleton, synthetic fixtures, local database, and verified setup instructions. Carry out implementation and meaningful checks rather than stopping at a proposal. Make reasonable reversible choices within the specification and record them. Do not create a remote repository, publish, deploy externally, make paid model calls, or alter account settings. If a required decision is missing, complete independent work and ask one focused question. Update docs/15-project-status.md with changed files, commands actually run, results, limitations, and the next milestone. Do not claim success for a check you did not run. Stop after reporting the M1 evidence so I can inspect the result.

## Continue prompt

> Read CLAUDE.md and docs/15-project-status.md, inspect the current code, and implement the next incomplete milestone in docs/09-build-plan.md. Preserve the agreed requirements and chapter mapping. Run the relevant tests and update the status, decision records, and reader instructions. Report observed results and remaining limitations. Stop at the milestone boundary. Do not perform paid or external actions unless I have explicitly authorised them.

## Review prompt

> Review the current milestone against its acceptance criteria and docs/10-testing-and-evaluation.md. Check source provenance, permission enforcement, failure states, reproducibility, and whether the README commands really work. Correct concrete defects, rerun affected checks, and report remaining gaps. Do not expand the scope or mark planned capabilities as implemented.

## Author handoff prompt

> Produce the author handoff described in docs/13-author-workflow.md. Include the commit identifier if available, actual tested commands, sample inputs and outputs, observed failures, and differences from the specification. Keep all examples synthetic. Do not write or rewrite the manuscript. Save the handoff as docs/author-handoffs/milestone-ID.md and update docs/15-project-status.md.

## Decisions that can wait

- GitHub account/organisation and repository URL: no invented remote.
- Live model ID, API budget, and approved credentials: needed only for the optional adapter trial.
- Hosting provider, domain, identity provider, and support owner: needed before external deployment.

Default to local mock mode if these are unanswered. Do not block M0–M4 on a cloud account or a publisher response.

## Bring back to the book-writing conversation

Share the updated status file, author handoff, relevant diagrams, and reproducible output samples. Chapters 1 and 2 establish the story; later manuscript examples will be aligned to the actual tested implementation. A plan alone is not evidence that the feature works.
