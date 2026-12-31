# Test your judgement

Decide what is wrong with each suggestion, and what you would do instead.

1. **Developer:** "All 228 tests pass, so it is correct. We can skip the cases."
2. **Developer:** "This case fails. The application looks right to me, so I changed the expected result."
3. **Manager:** "All 25 workflow cases match. Tell the sponsor that the workflow is 100% reliable."
4. **Engineer:** "The message now contains the right words, and a test checks them. So users understand it."
5. **Analyst:** "I tried it with my colleague and it was much faster. Put 'saves 50%' in the report."
6. **Developer:** "I corrected the problem that this case found. Now the case proves that the correction works everywhere."

<details>
<summary><b>Show the answers</b></summary>

**1. Tests ask whether the code follows our rules.** They do not ask whether the rules are complete. In this project, all 228 tests passed while the application told Nina to approve something that had been cancelled.

**2. First find out which one is wrong.** Sometimes the case is wrong. In this project WF-22 had a mistake, and the application was right. Write down the reason, keep the first report, and check that the requirement supports the change. "It looks right to me" is not a reason.

**3. It means 25 of 25 chosen examples.** The people who built the application wrote them, and some led to corrections. Say how many cases there were, who wrote them, and that held-out cases were not run.

**4. The test shows that the words are there.** It cannot show that Nina understands them. Ask people to read the message and say what they would do. That has not been done.

**5. Two people, no agreed measure, and no record of mistakes.** The second attempt is often faster because people have learned the task. Follow the [protocol](worked-example/comparison-protocol.md), report every result, and count mistakes as well as minutes.

**6. The case has become a regression check.** It shows that this problem has not returned. It cannot show that similar problems are gone. In this project, one misleading message was corrected, and later cases found two more. Use new cases, written by someone else.

</details>
