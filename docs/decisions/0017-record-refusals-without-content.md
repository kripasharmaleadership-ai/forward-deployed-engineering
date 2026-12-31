# 0017: Record refusals without content, and name the follow-up in the history

- **Status:** Accepted by the project owner, 31 December 2026

**Context:** The history said that a follow-up was recorded, but not which one or which version. A refused attempt left no record at all.

**Options for refusals:** Record nothing; record the full address and the item; record only who, what kind of action, and when.

**Decision:**

- The history keeps the ID and the version of the follow-up. Actions from before this change show "Not recorded". We did not fill them in with a guess.
- A refusal ("not found", or the wrong person for this action) adds one row to a separate table: who, the kind of action, the code, the time, and a reference. It does not include the address, the ID of the item, or any text.
- A name that we do not know is saved as "unknown", because someone could type anything there.
- The person sees the same answer as before. If the refusal cannot be saved, the person is still refused, and the log says so.

**Consequences:** `asteria refusals` can show that one person was refused many times. It cannot show which packet they wanted, or whether it exists. A simple typing mistake is also in the list. Refused commands, requests without a user, and addresses that match no page are not included. The list grows without a limit.

**Evidence:** SEC04 and SEC06.

**Revisit when:** Someone owns this list and its period, or the security team needs more detail. Then decide where to keep it, because it would be more sensitive.
