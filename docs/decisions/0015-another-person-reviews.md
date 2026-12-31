# 0015: Another person reviews

- **Status:** Accepted by the project owner, 31 December 2026

**Context:** A person has one role. If Nina submitted a packet and later became a reviewer, she could review her own work. We tried it, and it worked. The requirements did not say whether that is right.

**Options:** Allow it and show it in the history; refuse it; refuse it, with an exception that a named person can approve.

**Decision:** Nobody may finish or return a review of a packet if they submitted any revision of it. There is no exception in this version. The application compares the reviewer with the saved submitters, because a check of today's role is not enough. The page explains the reason and suggests another reviewer.

**Consequences:** A team needs a second person who can review. If the only reviewer submitted the packet, it waits. Someone who prepared a draft or wrote a note, but did not submit, is not stopped. The history shows what they did.

**Evidence:** SEC01, WF-26, and the [first run](../../evaluations/reports/ch08-first-run.md), where WF-26 failed.

**Revisit when:** A team has one reviewer, or the workflow owner wants to include people who only edited. An exception needs a named person, a reason, and an end date.
