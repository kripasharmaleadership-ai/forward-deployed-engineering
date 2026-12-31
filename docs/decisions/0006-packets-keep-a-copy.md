# 0006: A packet keeps a copy of its evidence

- **Status:** Accepted

**Context:** A reviewer must see exactly what the analyst sent. Source records can change, move to another request, or become restricted.

**Options:** Point to the current records; point to stored versions; copy the evidence into the revision.

**Decision:** Each revision holds a copy of the sources, exclusions, gaps, and policy result. After submission a database trigger allows only one change: from submitted to reviewed or returned. A correction is a new revision.

The copy contains only what the request's own team may see. This keeps an analyst with wider access from passing on a restricted record.

**Consequences:** Text is stored more than once. A packet can show text that is no longer current, so the page says when a newer version exists. Permission is checked again at every view. If a document is later restricted, it is taken out of the view and the page says that something is not shown. The stored copy remains, so a real system would need a rule for deleting it.

**Evidence:** `tests/integration/test_packets.py`.

**Revisit when:** Packets become large, or a retention rule requires deletion.
