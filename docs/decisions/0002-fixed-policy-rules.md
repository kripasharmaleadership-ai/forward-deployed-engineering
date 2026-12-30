# 0002: Choose policy versions with fixed rules

- **Status:** Accepted for the teaching project. In the story, the policy owner has not confirmed the rule

**Context:** A packet must explain which policy version applies.

**Options:** A model chooses; a fixed rule chooses; a person always chooses.

**Decision:** Compare the confirmed service date with each version's dates. Choose a version only when exactly one matches. An unknown date, no match, or several matches choose nothing.

**Consequences:** Results are repeatable and easy to explain. Each new request type needs its own confirmed rule.

**Evidence:** `tests/unit/test_policy.py` checks the first and last days, missing and disputed dates, no match, and conflicts.

**Revisit when:** A rule depends on more than one date.
