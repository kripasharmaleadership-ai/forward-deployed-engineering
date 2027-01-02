# Proposed changes

**Status: PROPOSED. Nothing on this page is built.** In the story, the workflow owner has agreed only to define what the reviewer needs. Each idea waits for evidence from people.

None of these changes may weaken a permission, an approval, or a check in order to raise a completion rate.

## P1: show the reviewer what is waiting

**Problem:** [F1](friction-log.md#f1-the-reviewer-cannot-see-that-work-has-started). The list is in the order of request numbers, has no filter, and does not show how long a packet has waited.

**Build it only if** a reviewer shows that they use the spreadsheet to choose the next packet.

**It is accepted when:**

1. The reviewer can show only packets with the state "With the reviewer", with the longest wait first.
2. Each row shows when the packet was submitted, and how many gaps are open.
3. A packet that the same person submitted is marked, because they may not review it.
4. Another team's requests never appear, in the list or in a count. A test shows it.
5. The list changes no packet, and sends nothing.
6. A reviewer who has not seen the page finds the next packet without help, and without the spreadsheet.

**Decide first:** may a reviewer see that a draft **exists**? Today they see "None yet". If the owner agrees, show only "In preparation". The content stays hidden, and a test shows that.

**Not included:** assigning a packet to a person, reminders, and a connection to the spreadsheet.

**What it costs:** one more view to maintain. Number 2 needs only data that we already store.

## P2: say "not checked yet", and not "no longer available"

**Problem:** [F2](friction-log.md#f2-the-page-says-no-longer-available-about-something-that-was-never-there).

**It is accepted when:**

1. If the application has never imported a document, the draft says that the document could not be checked yet.
2. If access was removed, the page says what it says today. It does not reveal which document it was.
3. One test covers each case. The Chapter 8 tests still pass.
4. Two learners can say what happened, in their own words.

Be careful with number 2. A more helpful message must not tell a person that a hidden document exists.

## P3: agree one status record

**This is a change to the process, and needs no code.**

**It is accepted when:**

1. The workflow owner has written which record counts, and from what point a status is reliable. Our suggestion is the moment when the analyst submits.
2. Everyone who reads the spreadsheet has been asked what they need from it.
3. One invented request goes from Nina to the reviewer and back, without a second entry.
4. Everybody who reads the old record knows the date of the change. The spreadsheet can still be read, but not changed.
5. Someone is named who checks for missed work in the first two weeks.

**Go back if** one packet waits because nobody saw it.

## Order

P3 first, because it may be enough. P1 only if the reviewer needs more than the list already shows. P2 is small, and independent of the others.

## Not proposed

| Idea | Why not now |
|---|---|
| An agent that keeps both lists the same | Nobody has decided which list wins |
| A dashboard for adoption | Nobody has done the first measurement |
| A tool for usage analytics | It adds a destination for data, and no open question needs it |
| A stronger model | The problem is a handoff, and there is no model here |
