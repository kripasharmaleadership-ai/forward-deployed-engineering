# Workflow acceptance: Arjun's version

*Fictional teaching example. The IDs link to the [product requirements](../../../docs/03-product-requirements.md). The [evidence file](implementation-evidence.md) shows which checks were run.*

The application checks permission at every step, not only when a page opens.

## REQ-104: routine, returned, and corrected

| Step | Who may do it | What changes | Evidence that it worked | If it fails |
|---|---|---|---|---|
| Open the request | Analyst or reviewer in the team | Nothing | December service date, POL-EVID v1, and the reason REC-403 was left out | Another team sees "not found" (AC04) |
| Prepare a draft | Analyst | Draft, revision 1 | Each statement has a quote and its source (AC01) | The attempt is recorded and any saved draft stays (AC05, AC06) |
| Submit | Analyst | Draft becomes Submitted | Nobody can edit revision 1 | An old page or changed evidence is refused, with the next step (AC10) |
| Return | Reviewer | Submitted becomes Returned | The reason is visible to Nina | A return without a reason is refused (AC07) |
| Correct | Analyst | New draft, revision 2 | Revision 1 and its reason are unchanged | If the new draft fails, revision 2 does not start |
| Finish the review | Reviewer | Submitted becomes Reviewed | The page says that this does not approve a claim | An analyst cannot do this |

## REQ-103: evidence is missing

| Step | Who may do it | What changes | Evidence that it worked | If it fails |
|---|---|---|---|---|
| Prepare a draft | Analyst | Draft, revision 1, **partial** | The date is unknown and no policy is chosen (AC02). REC-501 is left out | As above |
| Confirm each gap | Analyst | Nothing until the packet is submitted | Two gaps, each with an owner and a next action | A missing confirmation stops the submission (AC11) |
| Submit | Analyst | Draft becomes Submitted, still partial | The reviewer sees the word "partial" and both gaps | If the evidence changed, Nina drafts and confirms again |
| Finish the review | Reviewer | Submitted becomes Reviewed, still partial | The gaps are still open. REQ-103 is not closed | As above |

## Failures to test

| Situation | Expected result | What happens to saved work |
|---|---|---|
| The same action is sent twice | One effect, and the same answer (AC08) | Unchanged |
| The same key is used for a different action | Refused | Unchanged |
| Two people edit the same draft | The older copy is refused | The newer work stays. The refused text stays in the box |
| The draft has an altered quote, or a source that does not exist | The whole draft is refused | The saved draft stays |
| A draft uses the received date as the service date | Refused, even if the quote is real | The saved draft stays |
| The document service cannot be reached | A packet with an unchecked item cannot be submitted | The draft stays |
| The analyst leaves out a required record | The gap opens and the packet is partial (AC15) | The reason and the analyst's name are kept |
| A source gets a new version after submission | The packet keeps its text and says that a newer version exists | Unchanged |

## Two results that are easy to confuse

| | Partial packet | Failed draft |
|---|---|---|
| Example | The service date is unknown | The draft invents a service date |
| Is it an error? | No. The gap is a fact about the case | Yes |
| What is saved? | A draft with a visible gap | Only a record of the attempt |
