# Maintenance register: Arjun's version

*The application and its checks are real. The people are fictional, and **no row has an owner who accepted it**. The column shows the role that should decide.*

| What can change | Trigger | How we notice today | Role | Checks | If it goes wrong |
|---|---|---|---|---|---|
| **Source and data** | A new field, a changed version, a deletion, or a failed import | `asteria status` shows a code. **Nobody is warned.** Deleted documents are not noticed | Source owner, maintainer | `asteria sync --from-start`, `pytest tests/integration/test_sync.py`, the journey | Keep the stored copy. Follow the [runbook](../../ch09/worked-example/incident-runbook.md) |
| **Policy rules** | A new version, overlapping dates, or a new rule for partial packets | Somebody tells us | Policy and workflow owners | A dated example for each side of the change, and `python evaluations/run.py --name ...` | Old packets keep their copy. Correct with a new version |
| **Roles and access** | A person joins, leaves, or changes team | Somebody tells us | Security owner | `pytest tests/integration/test_boundaries.py`, and one permitted and one refused journey | Stop that use first, then investigate |
| **Packages and Python** | A security correction, or a version that is no longer supported | **Nothing tells us.** There is no automatic alert | Maintainer | Update both lock files, then every test, the evaluation, and the container job | Go back to the old lock files |
| **Database and backup** | A new migration, a new PostgreSQL version, or a changed procedure | The setup step fails | Maintainer, database administrator | Migrate a copy, compare the tables, then restore into a separate database | Repair forward, or restore and lose newer work. Decide **before** the change |
| **Draft template** | New words, or a new kind of statement | A person reads the draft | Workflow owner | `tests/unit/test_draft_checks.py`, the bad drafts in the evaluation, and a reader | Saved packets do not change |
| **GitHub checks** | A pinned action or image becomes old | The run fails, or GitHub shows a notice | Maintainer | One run on a branch | Go back to the earlier pin |
| **Runbook and people** | A new code, a new person, or a contact who leaves | An exercise, or a real problem | Service owner | Another person follows the changed page | Keep the old page until the new one is tried |
| **Prompt and model** | **There is none.** Only after a separate decision | | Workflow, security, and budget owners | The same cases for old and new: support for facts, gaps, refusals, time, and cost. Count provider errors separately | The fixed template stays available |

## Something that is waiting already

Every test run prints this notice from a package that we use for testing:

> Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.

Nothing is broken today. A later version of Starlette may stop working with our tests. It is a good first maintenance task, because it changes only the tools for testing. The maintainer should read the release notes of both packages before choosing a version.

## A green check is not the whole answer

- It belongs to one commit. It says nothing about your branch.
- Look at what ran. The scorecard shows the number of tests and the cases. Ask why, if the number goes down.
- The checks cannot tell you if a person knows when to stop.

## Example: an argument for one change

| Question | P2, the confusing message |
|---|---|
| What is wrong? | A person reads that their access was removed. In fact, the document was never imported |
| What should happen? | The page says that the document has not been checked |
| What must stay true? | Nobody learns that a hidden document exists. Nobody can submit while the source is unchecked |
| Which evidence? | One test for each case, unchanged permission tests, and two people who explain the sentence |
| How do we go back? | The earlier code. No tables change |
| State | **PROPOSED, not built** |
