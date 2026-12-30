# Chapter 3: Make a Promise You Can Keep

*Scope the First Release*

The operations manager wants to see something on Friday. The source connection will not be ready. In this exercise you turn a full inbox into a promise that the team can keep, and a demonstration that does not pretend to be more than it is.

**You need:** Chapter 3, your Chapter 2 discovery pack, a text editor, a web browser, and about two and a half hours. You do not need to write code or have an AI account. If you skipped Chapter 2, use [Arjun's discovery brief](../ch02/worked-example/discovery-brief.md).

**You will practise:** comparing options, choosing where AI does and does not belong, writing checks people can agree on, and saying no without closing the door.

## Start with the raw material

| File | What it is |
|---|---|
| [inbox.md](inbox.md) | Requests, news, and suggestions that reached Arjun by Thursday afternoon |
| [ai-draft-backlog.md](ai-draft-backlog.md) | A backlog written by an AI assistant. Some of it is wrong |

## Build the scoping pack

Copy the [templates](templates/) folder to a place of your own. Finish each file before you open Arjun's version.

| Step | Question to answer | Template | Arjun's version |
|---|---|---|---|
| 1 | Which task comes first, and which parts need AI? | [Options and approach](templates/options-and-approach.md) | [Options and approach](worked-example/options-and-approach.md) |
| 2 | How should the policy version be chosen? | [Policy decision](templates/decisions/001-policy-selection.md) | [Policy decision](worked-example/decisions/001-policy-selection.md) |
| 3 | What exactly are we promising? | [Engagement charter](templates/engagement-charter.md) | [Engagement charter](worked-example/engagement-charter.md) |
| 4 | What do we build, and in what order? | [First-release backlog](templates/first-release-backlog.md) | [First-release backlog](worked-example/first-release-backlog.md) |
| 5 | What will Friday prove? | [Demonstration plan](templates/demonstration-plan.md) | [Demonstration plan](worked-example/demonstration-plan.md) |

Then try [Test your judgement](test-your-judgement.md).

## Try the Friday demonstration

The [demo](demo/friday-demo.html) is one web page with invented records. It has no server, database, source connection, or AI model. Its buttons only change what is on the page.

![The Friday demo showing request REQ-104, with a banner that says the records are invented and the connection is simulated](demo/saved-example-req-104.png)

GitHub shows the code of an HTML file, not the page. To use the demo, download or clone the repository and open `chapters/ch03/demo/friday-demo.html` in your browser.

1. Open **REQ-104**. Find the record that was left out, and the reason.
2. Send the packet to the reviewer. Switch to the reviewer's view and return it.
3. Switch back, correct the packet, and send it again. Check that the history keeps both revisions.
4. Open **REQ-103**. Try to finish it. What does the page tell you to do instead?

Now write two lists: what this demo proves, and what it does not. Compare them with the [demonstration plan](worked-example/demonstration-plan.md).

## Check your work

Give your pack to a colleague. Ask them:

1. What are we promising for Friday, and what are we not promising?
2. Which checks must pass before we accept the first version?
3. Which decisions are agreed, and which are only proposed?
4. What would make us pause?
5. Who can approve the use of real records?

If two people give different answers, the promise is not clear yet.

## One more problem

Late on Thursday, the source owner sends an [example response](source-sample.json) from the document service. Compare the three documents. Can you tell which request each one belongs to?

Write down the question you would ask before anyone builds the connection. [Chapter 4](../ch04/README.md) begins there.
