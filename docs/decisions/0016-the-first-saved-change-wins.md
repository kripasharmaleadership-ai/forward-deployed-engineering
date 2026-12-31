# 0016: The change that is saved first wins

- **Status:** Accepted by the project owner, 31 December 2026, for the local database

**Context:** Before an item is recorded, the application checks the access of the caller and the approver. We removed that access after the check and before the save, and the item was still recorded. Doing both steps in one transaction did not stop this, because nothing held the person's access row.

**Options:** Leave it as a known limit; check a second time, which only makes the gap shorter; hold the access row until the item is saved; run every transaction in the strictest database mode and repeat the ones that fail.

**Decision:** Every change holds the caller's access row (`FOR SHARE`) until it is saved. Recording a follow-up also holds the approver's row. So there are only two orders:

- **The removal is saved first:** nothing is recorded, and the person sees a refusal.
- **The record is checked first:** the removal waits for a moment and is then saved. The item stays, because the person had access when it was recorded.

Two people can work at the same time, because these holds do not block each other.

**Consequences:** A removal can wait for a short time. This covers changes, and not reading: a page or a download that has already started can still finish. It works only because the access rules and the queue are in the same database.

**Evidence:** SEC02. Each order is tested for the approver and for a colleague. Without the lock, all four tests fail.

**Revisit when:** An identity service holds the access rules, or an action has an effect in another system. A local lock cannot cover either of them. Agree with the identity and security teams how fast a removal must work, and test that.
