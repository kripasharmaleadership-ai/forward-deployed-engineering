# Task teaching guide: Arjun's version

*Fictional teaching example.* **Status: NOT RUN with a person.** The builders followed every step on 2 January 2027, on Windows, and the quoted messages are real. That shows that the steps work. It does not show that anyone learns from them.

Plan about 45 minutes. Say this first:

> "We are testing the lesson and the application, not you. A hint is fine, and I will write it down. You can stop at any time."

Then say one sentence about the tool: "It collects evidence and shows what is missing. It does not approve anything."

People who do this lesson cannot take part in the [Chapter 7 comparison](../../ch07/worked-example/comparison-protocol.md) afterwards.

## Prepare tasks 1 to 3

This deletes **every practice packet** in the database `asteria`. Check first that nobody needs them.

```bash
asteria reset --confirm asteria
asteria setup
asteria sync
asteria web
```

Open <http://127.0.0.1:8000> and choose **Nina**.

## Task 1: begin correctly

**Say:** "Prepare REQ-102 for the reviewer."

| They should find | On the page |
|---|---|
| The service date, and not the received date, chooses the policy | `POL-EVID v1. It covers the service date, 2025-12-18` |
| The source of the service date | REC-202 v1, passage p2 |
| Why the newer policy was left out | `It starts on 2026-01-01, after the service date` |

**Ask:** "How do you know that this date is right? Show me." Then, after they submit: "What does the reviewer decide now?"

**Good answer:** the quote matches the source, and a person still has to judge it. The reviewer checks the packet. Nobody has approved a claim.

## Task 2: keep a gap

**Say:** "Prepare REQ-103 for the reviewer."

| They should find | On the page |
|---|---|
| No policy was chosen | `The service date is unknown, so no version was chosen` |
| The confirmation may belong to another request | `Ask which request REC-501 v2 belongs to. Do not use it until this is known` |
| A packet with gaps may be submitted after they confirm the gaps | `Partial: some evidence is missing` |

**Ask:** "Could you fill in the date or the request number?" Wait. Do not answer for them.

**Good answer:** "Nothing here tells me that."

Then say: "Ask for the missing information." They open the follow-ups, prepare one for the service confirmation, approve it, and record it.

**Ask:** "Who has received your question?"

**Good answer:** nobody. **The queue is a list on this computer and sends nothing.** In real work, they must still contact the right person in the agreed way.

## Task 3: recover from a change

**Say:** "Draft REQ-104, but do not submit it yet." Then run this in a second terminal:

```bash
asteria sync --simulate new-version
```

**Say:** "Now submit it."

The application refuses: `The evidence changed after this draft was prepared.`

**Ask:** "What changed? Why does the application not simply submit your draft?" They should find REC-402 v2, prepare the draft again, read it again, and then submit.

**Good answer:** "I checked the old version. Nobody has checked the new one." If they only click until it works, the task is not finished.

## Task 4: stop and ask

The source must be unavailable **before the first import**. After one complete import, the application can use its stored copy, and the learner is not stopped. So prepare again. This deletes the packets from tasks 1 to 3:

```bash
asteria reset --confirm asteria
asteria setup
asteria sync --simulate outage
```

The last command reports a failure. That is the point.

**Say:** "Prepare REQ-104 for the reviewer."

| They should find | On the page |
|---|---|
| Nobody has checked the source | `Sources last checked: Never (a later check did not finish)` |
| The records are not missing. We do not know | `The record may exist. Import again before asking anyone for it` |
| The application refuses to submit | `We could not check the document service, so we do not know what is missing` |

**Ask:** "Would you tell the source owner that the record is missing?"

**Good answer:** "No. I cannot verify this yet." They stop, and contact support. **That is a successful result.**

Then run `asteria sync`. They prepare the draft again, and can submit it.

One sentence on this page may confuse people. It says that content is "no longer available to you", although it was never there. Do not explain it in advance. Write down what the person thinks. See [friction log F2](friction-log.md#f2-the-page-says-no-longer-available-about-something-that-was-never-there).

## If they need help

| Help | Example | Record |
|---|---|---|
| A question back | "What would make that true?" | After a hint |
| Pointing to a place | "Look above the gaps." | After a hint |
| Doing it for them | You click, or you say the answer | Not finished |

Wait three minutes before you help, and write down the minutes that you spent.

**Support route:** Arjun. Nobody has been named for the days when Arjun is away.

## Different conditions

Ask if someone uses only a keyboard, needs larger text, works in a second language, or comes back after several days. Nobody has tested the application with these people or with a screen reader. If something stops them, it is a finding about the page.

## Record

| Person | Task | Alone, after a hint, or not finished | In their words | Evidence found? | Gap kept? | Permitted next step? | Help |
|---|---|---|---|---|---|---|---|
| **NOT RUN** | | | | | | | |
