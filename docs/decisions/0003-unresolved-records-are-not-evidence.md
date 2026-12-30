# 0003: Unresolved records are not evidence

- **Status:** Accepted for the teaching project

**Context:** A user may be allowed to see a record that belongs to another request, or to no known request.

**Options:** Use every visible record; match by similarity; use only records with a confirmed request number.

**Decision:** Use a record only when its newest version names this request. Leave out the others and give a reason. If the user may not see a record, do not mention it at all.

**Consequences:** Some useful records will wait for a person. A restricted record can cause a gap that the user cannot fully explain, so the gap names someone to ask.

**Evidence:** `tests/integration/test_evidence.py` covers wrong requests, unresolved references, and restricted records.

**Revisit when:** The source provides a maintained link between cases and requests.
