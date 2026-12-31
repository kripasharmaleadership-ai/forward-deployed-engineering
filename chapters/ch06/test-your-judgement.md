# Test your judgement

Decide what is wrong with each suggestion, and what you would do instead.

1. **Developer:** "Nina approved the follow-up and then corrected one sentence. The old approval is close enough."
2. **Engineer:** "The request timed out. Create a new key and send it again, to be safe."
3. **Analyst:** "My colleague asked for this confirmation yesterday, but my follow-up has its own number. It is not a duplicate."
4. **Manager:** "The follow-up is in the queue, so mark the gap as closed."
5. **Manager:** "New evidence arrived for a packet that was already reviewed. Update the packet. It is quicker."
6. **Sponsor:** "Let an agent keep trying until the evidence is complete."

<details>
<summary><b>Show the answers</b></summary>

**1. Nina approved the old words, and nothing else.** Save the correction as a new version and ask her to approve it. The application must check this. A person who is in a hurry will not notice.

**2. A timeout does not mean that nothing happened.** The item may already be saved. Send the same key again. If the item exists, you get it back. If it does not, the application checks everything and records it once. In this project, a new key is refused after the item is recorded. In a system without that check, it could create a second item.

**3. The numbers are different, but the question is the same.** An action key stops a repeated click. It does not know what two people intend. That needs a business rule: one open follow-up for each gap, visible to the team. Whoever owns the process decides when a reminder is permitted.

**4. A question is not an answer.** In this project, nobody has even received it. The gap closes when permitted evidence arrives and the rules accept it.

**5. The review was about the old evidence.** If you change the packet, nobody can show what the reviewer checked. Keep it, and let an authorised analyst start a new review cycle that links to it. A model or a follow-up must not start one.

**6. Another person must answer, and more attempts will not make them reply.** Prepare one follow-up, stop, and wait. Waiting for a person should not use a running model. If you ever test an agent, set its limits for steps, time, and cost first.

</details>
