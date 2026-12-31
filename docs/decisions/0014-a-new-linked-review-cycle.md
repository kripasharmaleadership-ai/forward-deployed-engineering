# 0014: New evidence after a review starts a new, linked cycle

- **Status:** Agreed in the story. **Not built**

**Context:** A reviewer can finish the review of a partial packet. The missing evidence may arrive later. Today a reviewed packet cannot be opened again, and a request can have only one packet.

**Options:** Change the reviewed packet; open the same packet again; start a new review cycle that links to it.

**Decision:** In Chapter 6, the operations manager and the reviewer choose a new, linked cycle. The reviewed packet never changes. An authorised analyst reads the new evidence and starts the cycle by hand. The new gaps and statements get their own review. A model, an import, or a follow-up cannot start one.

**Consequences:** The basis of the first review stays visible. The data model must allow more than one cycle for a request. Until then, the analyst handles late evidence outside the assistant.

**Evidence needed before this is "done":**

- The old packet, its review, and its export are the same before and after.
- Only an analyst in the team can start a cycle, and only after a finished review.
- Two people who start one at the same time make one cycle.
- The link is visible from both packets, with the same access checks.

**Still to decide:** Must the evidence have changed before a cycle can start? Who tells the first reviewer?

**Revisit when:** The owner asks for this work. It must not be added as part of the follow-up queue.
