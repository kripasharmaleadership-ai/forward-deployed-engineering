# User journeys: Arjun's version

*Fictional teaching example. These journeys describe the result people need. They are not a finished design.*

**The boundary for all three:** the assistant prepares evidence, and an authorised person reviews it.

## Journey 1: Prepare a packet with enough evidence

- **User:** Analyst
- **Starts when:** the analyst opens an assigned request.
- **Must already be true:** the analyst is allowed to see the request and its records.
- **Steps:**
  1. Check that each record belongs to this request.
  2. Gather the permitted sources.
  3. Choose the policy version, and record the reason and the passage that supports it.
  4. Explain any relevant record that was left out.
  5. Send the packet to the reviewer.
- **If something goes wrong:** if evidence is missing, continue with Journey 2.
- **Responsibility passes to:** the reviewer, when the packet is sent.
- **Ends when:** an authorised reviewer has a packet whose important statements can be checked.
- **Based on:** REQ-101, DISC-02, and DISC-04
- **Still to confirm:** the rule for choosing a policy, and the reviewer's checks.

## Journey 2: Continue safely when evidence is missing

- **User:** Analyst
- **Starts when:** a required item is missing or not confirmed.
- **Must already be true:** the analyst can see which items are required.
- **Steps:**
  1. Record what is available and what is missing.
  2. Check whether someone has already asked for it.
  3. Ask the right owner for it.
  4. Leave the case with a visible status, owner, and next step.
  5. When the evidence arrives, repeat the checks it affects.
- **If something goes wrong:** if a source cannot be reached, say so. "The service is unavailable" does not mean "the record does not exist". Keep the work, and tell the analyst whether to try again.
- **Responsibility passes to:** the evidence owner for the missing item. The analyst still follows the case.
- **Ends when:** the gap is filled and the checks are repeated, or the case is visibly waiting with a named owner. A packet with a gap is never shown as complete.
- **Based on:** REQ-103, DISC-01, and DISC-03
- **Still to confirm:** when a reviewer will accept a packet with a visible gap.

## Journey 3: Return and correct a disputed packet

- **User:** Reviewer, then analyst
- **Starts when:** the reviewer finds a gap or contradiction.
- **Must already be true:** the reviewer can see the packet and its sources.
- **Steps:**
  1. The reviewer returns the packet with a specific reason.
  2. The analyst sees what needs correction, without repeating unrelated work.
  3. The analyst corrects the packet and sends it again.
  4. The earlier version and the reason stay in the history.
- **If something goes wrong:** a dispute about policy goes to the policy owner. The analyst and the assistant do not settle it.
- **Responsibility passes to:** the analyst, then back to the reviewer.
- **Ends when:** the reviewer can check the corrected packet and see what changed.
- **Based on:** REQ-102 and DISC-02
- **Still to confirm:** who will review packets, and how long history must be kept.

## Who checked these journeys

| Person | What they checked | What they raised |
|---|---|---|
| Nina | Preparation steps | A missing date does not always block the whole packet |
| Reviewer | The handoff and the return route | Nothing recorded |
| Source owner | Which information can be supplied | Nothing recorded |
| Proposed support contact | What happens when a service fails | Users must be able to tell missing evidence from an unavailable service |
