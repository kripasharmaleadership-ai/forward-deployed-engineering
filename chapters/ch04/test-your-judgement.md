# Test your judgement

Decide what is missing from each conclusion, and what you would do next.

1. **Colleague:** "The source returned an empty list after a permission error. Show 'No documents supplied'."
2. **Colleague:** "Version 2 arrived after Nina sent the packet. Replace the old quotation automatically."
3. **Engineer:** "REC-501 has a service date two days after the one in REQ-104. It is probably the same case. Link them."
4. **Manager:** "All the tests pass, so the source connection is ready."

<details>
<summary><b>Show the answers</b></summary>

**1. An empty list is not proof.** The search did not finish with the right access, so we do not know what exists. Tell the user: "We could not check the document service. Your work is unchanged. Contact support." Record the permission error for the engineer. Trying the same request again will not help.

**2. The reviewer would no longer see what Nina sent.** Keep the submitted packet and its quotation. Show that a newer version exists. If the change matters, the reviewer returns the packet, and Nina corrects a new revision. Someone still has to decide whether every new version needs another review.

**3. A likely match is still a guess.** Similar dates do not show who the record belongs to, and neither would a model's confidence. Ask the request-system owner for a maintained link between cases and requests. Until then, leave the record out and keep the gap visible.

**4. The tests used an invented service.** They show that our code handles the situations we thought of. They do not show that the real service uses these fields, allows this access, or behaves this way when it is busy. Say what passed, then list what has not been tested.

</details>
