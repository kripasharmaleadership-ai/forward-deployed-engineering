# 0011: A date is disputed when the confirmation disagrees

- **Status:** Accepted for the invented data

**Context:** The first evaluation run found that a request could say 18 December 2025 while its confirmation said 9 January 2026. The packet used the first date and was called complete. All the tests passed.

**Options:** Trust the request system; trust the confirmation; ask a person.

**Decision:** If a confirmation states a service date that is different, impossible, or written in an unclear way, the application treats the date as disputed. It chooses no policy, opens a gap, and asks the source owner. It never picks a date.

**Consequences:** One wrong record can stop a routine request until someone answers. The rule reads only passages that mention a service. A date such as 03/04/2026 is always unclear, because countries read it differently. The request list still shows the date from the request system. The request page and the packet show that it is disputed.

**Evidence:** Cases DEV-16 and DEV-17, `tests/unit/test_dates.py`, and `tests/unit/test_evidence_rules.py`.

**Revisit when:** The source supplies the service date as a separate field. Then compare the fields and stop reading the text.
