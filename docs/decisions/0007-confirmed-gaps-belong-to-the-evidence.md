# 0007: Confirmed gaps belong to the evidence that was shown

- **Status:** Accepted

**Context:** An analyst may submit a partial packet after confirming its gaps. The evidence can change between the draft and the submission.

**Options:** One checkbox for the whole packet; confirm each gap; let a confirmation stay valid after a change.

**Decision:** The analyst confirms each gap. Its ID is made from its content. At submission the application collects the evidence again. If anything differs from the draft, it asks for a new draft.

If a required item could not be checked, submission stops. A person can accept a known gap, but not a search that never finished.

**Consequences:** A small change at the source can mean one more step for the analyst. A long outage blocks new submissions that need the unchecked record. A packet whose evidence was already stored can still be sent, and it shows when the source was last checked.

**Evidence:** `tests/integration/test_packets.py`.

**Revisit when:** Analysts often have to prepare a draft again for changes that do not matter.
