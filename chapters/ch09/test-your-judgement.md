# Test your judgement

Decide what is wrong with each suggestion, and what you would do instead.

1. **Manager:** "95 percent of the answers arrive in 20 milliseconds. Release it." Every answer was a refusal.
2. **Engineer:** "The old image is still here, so we can always go back."
3. **Colleague:** "The source is down. Show the latest saved document, and leave out the warning, because it only worries people."
4. **Analyst:** "It stopped while I was recording the follow-up. I will record it again."
5. **Engineer:** "The application log is clean. Close the finding about the database log."
6. **Support:** "The health check is red, so restart everything."
7. **Arjun:** "The backup ran every night without an error, so we are safe."
8. **Engineer:** "The three runs had a p99 of 180, 210, and 150. So our p99 is 180."

<details>
<summary><b>Show the answers</b></summary>

**1. Nobody did any work.** A refusal is quick. Ask for the journey that is missing: an analyst who opens a request and finds the right evidence. Our load test counts an answer only if it contains what the person needed.

**2. The image is not the only thing that changed.** First find out if the old version works with the new tables. If a field was removed, it does not. Then compare a repair with a restore, and ask who may accept lost work. Also ask what protection the old version lacks. In our rehearsal the old version worked, but it stopped recording refused attempts.

**3. Nina would believe that the evidence was checked today.** She might tell a source owner that a document is missing, when nobody could look. Show the saved document, when it was last checked, and that the last check did not finish.

**4. She does not know if the first one was saved.** Reload and look first. If the application sends the same action key again, it returns the first result and creates nothing new. If her access was removed in the meantime, she is refused, also for an action that succeeded.

**5. That is another log.** The database administrator owns this one. To close it we need an agreed setting, the marker test repeated with that setting, and proof that the log still helps to find a fault. The short setting hides the row, but also details that help with a diagnosis. And it does not cover every path: text inside a statement is still written.

**6. Find out what the check asks.** If the database is down, restarting the application repairs nothing and destroys evidence. Repair the part that failed, then run the journey.

**7. Only a restore shows that a backup works.** Restore it into a separate database, compare the content, and open it as Nina and as another team. Our first attempt produced no file at all.

**8. You cannot average percentiles.** Put the observations of all runs together, and calculate again. Show the separate runs too, because the difference between them is information.

</details>
