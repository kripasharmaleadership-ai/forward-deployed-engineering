# Friction log: Arjun's version

This log has two parts, and they must not be mixed. **The first part is real.** The builders found it in the application on 2 January 2027. **The second part is invented**, to show how to write about people. No participant has used the application.

## Part 1: found by the builders

### F1: the reviewer cannot see that work has started

- **Source:** found by the builders, in the application at commit `1879120`.
- **What happened:** Nina had submitted REQ-104 and had a draft for REQ-103. At the same moment, the reviewer's list showed REQ-103 as "None yet" and "Not drafted".

| Nina sees | The reviewer sees |
|---|---|
| ![Nina's list: REQ-103 is a draft with two open gaps, and REQ-104 is with the reviewer](screens/list-as-nina.png) | ![The reviewer's list: REQ-103 shows no packet, and REQ-104 is with the reviewer](screens/list-as-reviewer.png) |

- **What a person said:** nothing yet. Nobody was asked.
- **Possible cause of a second list:** the reviewer wants to know what is coming, and the application does not say.
- **Another possible cause:** the reviewer only wants to know what is ready. The list already shows "With the reviewer", but in the order of request numbers. It has no filter, and it does not show how long a packet has waited.
- **A third one:** the manager reads the spreadsheet, and the reviewer does not need it.
- **Reproduce it:** [step 1 of Part B](../README.md#1-look-at-the-queue-as-two-people).
- **Next check:** ask the reviewer to show how they chose their last packet, before we show them any screen.
- **Owner:** workflow owner, not named.
- **Decision or change:** none. Hiding draft content from the reviewer is a rule, and we keep it. A [proposal](proposed-changes.md#p1-show-the-reviewer-what-is-waiting) shows status without content.
- **How we will verify it:** the reviewer finds the next packet without the spreadsheet.
- **State:** open.

### F2: the page says "no longer available" about something that was never there

- **Source:** found by the builders.
- **What happened:** after an import that failed on an empty database, the draft for REQ-104 said: "Some content of this packet is no longer available to you, so it is not shown." Lower down, it correctly said that the records could not be checked.
- **Why:** the same sentence is used when access is removed. Here the hidden item was POL-EVID v2. The application knows from the setup that this version exists, but it had not imported the document. It treats "not imported" and "no longer allowed" alike.
- **Risk:** a person may think that someone removed their access, and ask the wrong team.
- **Another possibility:** nobody reads the sentence, because the gaps below are clear.
- **Reproduce it:** [task 4 of the teaching guide](task-teaching-guide.md#task-4-stop-and-ask).
- **Next check:** ask two learners what the sentence means. Do not help.
- **Owner:** Arjun.
- **Decision or change:** [proposed](proposed-changes.md#p2-say-not-checked-yet-and-not-no-longer-available), not built.
- **State:** open.

### F3: an outage does not always stop the work

- **Source:** found by the builders.
- **What happened:** after one complete import, we simulated an outage. Packets for REQ-102, REQ-105, REQ-106, and REQ-118 could still be submitted. The page showed "a later check did not finish".
- **Is it a problem?** Not by our rules: the stored evidence is complete, and the page says when it was last checked. But nobody has said how old a check may be.
- **Next check:** ask the workflow owner which age is too old. We do not know the answer.
- **Owner:** workflow owner, not named.
- **Decision or change:** none. It is a question about the process, and not a bug.
- **State:** open.

## Part 2: INVENTED examples

**These people and words do not exist.** They show the form of a useful entry.

### X1: the status is written twice (INVENTED)

- **What happened:** after she submitted a packet, Nina opened the spreadsheet and entered the same status.
- **What the person said:** "If I stop updating it, someone asks me for an update."
- **Another possible cause:** her manager counts the rows at the end of the week.
- **Next check:** watch the reviewer choose the next packet. Ask the manager what they read.
- **Owner:** workflow owner.
- **Decision or change:** the reviewer and the workflow owner write down the minimum information that they need. The spreadsheet stays until then.
- **How we will verify it:** Nina and the reviewer finish one invented request without the second entry, and nobody asks for an update.
- **State:** open.

### X2: a learner thinks that the question was sent (INVENTED)

- **What happened:** a learner recorded a follow-up, closed the page, and said that they were waiting for the answer.
- **What the person said:** "I recorded it, so it is on its way."
- **Another possible cause:** the lesson used the word "ask". The page itself says "Simulated — nothing sent".
- **Next check:** repeat the lesson without the word "ask". If the next person still believes it, the page needs another change.
- **Owner:** Arjun.
- **State:** open.

### X3: a colleague opens every source twice (INVENTED)

- **What happened:** the colleague opened each source in the application, and again in the old system.
- **What the person said:** "Last month it showed me an old version."
- **Another possible cause:** a habit from a time when copies were often out of date.
- **Next check:** show the line "Sources last checked", and ask if it answers the question. Find the packet from last month.
- **Owner:** Arjun.
- **State:** open.

## Words to avoid

| Instead of | Write |
|---|---|
| "Users do not trust AI" | "One learner could not say whether the draft used the latest evidence" |
| "She refuses to use it" | "She left the page after the gap appeared, and used the spreadsheet" |
| "Training issue" | What the person expected, and what the page said |

Write a number of people only if you observed them.

## Where to report

For this project, use the [issue form](https://github.com/kripasharmaleadership-ai/forward-deployed-engineering/issues) with invented data. A public issue is never the place for a real record, a real name, or a screenshot from work. Report those in the approved system of the customer, and describe the same problem here with an invented request.
