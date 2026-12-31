# Test your judgement

Decide what is wrong with each suggestion, and what you would do instead.

1. **Developer:** "Let the model read the request and decide which team the person belongs to."
2. **Engineer:** "The screen says 'not found'. The packet text is only in the log, so the boundary works."
3. **Manager:** "All 251 tests are green. Mark the security review as approved."
4. **Engineer:** "We check Nina's permission inside the transaction, so nobody can use it after it is removed."
5. **Team lead:** "Nina is a reviewer now, and she knows this packet best. She submitted it last week."
6. **Support:** "Someone was refused. Save the address and the packet, so that we can see what they wanted."
7. **Analyst:** "I deleted the packet, so the customer's information is gone."

<details>
<summary><b>Show the answers</b></summary>

**1. A model can suggest, but it is not a source of authority.** Membership must come from a trusted system that the organisation controls, such as its identity service. In this project it comes from a database table, and the practice user is only a choice.

**2. The information got out, so the boundary failed.** A refusal is more than one message. Check the answer, downloads, stored data, and logs. In this project the application's log is clean, but we found that the database can write a refused row to **its** log.

**3. The tests are evidence, not a reviewer.** They were written by the people who built the application. The name, the decision, and the date must come from someone who did the review. Until then, leave them blank.

**4. A check and a save are two moments.** We removed Nina's permission between them, and the item was still recorded. Now the check also holds her access row until the item is saved. So the change that is saved first wins. If the removal comes second, the item stays, because she had permission when it was recorded.

**5. A review is a second look, and she would look at her own work.** The project owner decided that nobody may review a packet that they submitted, also after a change of role. A check of her role today is not enough. The application must compare her with the people who submitted.

**6. That would copy the protected information to a new place.** Record who, what kind of action, and when. A reference connects it to other records. If someone needs more detail, a person with permission can investigate.

**7. Look for the other copies.** There may be downloads, backups, a copied source text, and the original in the source system. In this project nobody can delete one packet at all, and a downloaded file is outside our control. Someone must own each copy.

</details>
