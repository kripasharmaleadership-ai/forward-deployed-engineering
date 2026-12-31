# 0013: An approval belongs to one exact text

- **Status:** Accepted for the local simulation

**Context:** Nina may approve a follow-up and then change it. The evidence, her permission, or the gap can also change before it is recorded.

**Options:** One "approved" checkbox; approve and record in one step; approve a saved version and check again before recording.

**Decision:** Every change of text makes a new version, and an approval names one version. Recording is a separate step. It locks the request and checks again the caller, the approver, the version, the 24-hour limit, the gap, and the evidence. The queue item, the state, the history, and the result of the action key are saved together.

- The role comes from the gap, and nobody can type another one.
- Each gap has one open follow-up. A new one is possible after the first is cancelled or expires before it is recorded.
- An analyst may approve their own proposal, because nothing leaves the computer.
- "Expired" is worked out from the time. Nothing has to run every day to update it.

The database also refuses a queue item without an approval of the same version, a second open item for the same gap, and changes to saved versions and approvals.

**Options not chosen:** A signed token that carries the approval, because the database already holds it. A reminder, because nobody has agreed when one is permitted.

**Consequences:** Two clicks instead of one. Any change to the evidence for the request stops the follow-up, even if the change does not matter to the question. The application saves a code for the evidence, not a copy, so it can show that the evidence changed but not what it was.

**Evidence:** `tests/integration/test_follow_ups.py`, and ACT01 to ACT09 in the [scorecard](../../evaluations/reports/m6-run.md).

**Revisit when:** A real message could be sent. Then decide again who may approve, confirm each recipient, and design recovery for a service that does not share our database transaction.
