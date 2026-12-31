# 0009: Check every draft, including the mock

- **Status:** Accepted for the mock provider

**Context:** A draft may come from a template today and from a model later. Neither may invent evidence.

**Decision:** Every provider returns JSON, and one function checks it. The application refuses the whole draft if it finds an unknown field, a source outside the packet, an altered quote, a wrong known date, a wrong policy version, a chosen policy without its passage, or words that state a decision on a claim.

Gaps are not part of a provider's answer. They come from the rules, so a provider cannot remove one.

A failed attempt is recorded separately and leaves the saved draft alone. Statements cannot be edited by hand. The analyst adds a note, which is shown with their name.

**Consequences:** The date check reads common English and ISO forms. It refuses a numeric date such as 03/04/2026, because it can mean two days. Unusual wording can still pass. A real quote beside an unrelated sentence also passes, and a test records this limit. A reviewer must still read the meaning.

**Evidence:** `tests/unit/test_draft_checks.py` and the bad drafts in the [evaluation](../../evaluations/README.md). The first evaluation run found that short dates and decision words could pass. Both were corrected.

**Revisit when:** A live model is connected, or reviewers find an error that these checks missed.
