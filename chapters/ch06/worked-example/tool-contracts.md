# Tool contracts: Arjun's version

*Fictional teaching example. The operations below exist in this project.*

The application works out who is asking. No operation accepts a role, a team, an email address, or a web address from the caller.

## Read the gaps

| Question | Answer |
|---|---|
| What is its one job? | Show the open gaps and follow-ups for one request |
| Who may use it? | Analysts and reviewers in the request's team |
| What does it change? | Nothing |
| What must it never do? | Search other requests, or show that a hidden record exists |

## Prepare a proposal

| Question | Answer |
|---|---|
| What is its one job? | Write one question for one gap |
| Who may use it? | An analyst in the request's team |
| What does it accept? | A gap from the list, and an action key |
| What does it change? | It saves version 1 of a proposal |
| What must it never do? | Approve, record, send, or choose another role |
| What if it is sent again? | The same key returns the first proposal |

| It refuses when | What Nina can do next |
|---|---|
| The gap changed or closed | Reload the request |
| We could not check for the record | Wait until the import finishes. A failed search is not a missing record |
| Someone already started one for this gap | Open it, or cancel it first |

## Change the text

Saves a new version of up to 600 characters. The approval of the old version does not move to it. A proposal can have ten versions.

## Approve

| Question | Answer |
|---|---|
| What is its one job? | Save who approved which exact version |
| What does it accept? | The version, and a code made from the content on the screen |
| What must it never do? | Add anything to the queue |

It refuses if the text, the evidence, or the gap changed after the page was opened, or if the proposal is more than 24 hours old.

Nina may approve her own proposal, because nothing leaves the computer. **This must be decided again before any real message.**

## Record in the queue

| Question | Answer |
|---|---|
| What is its one job? | Add one approved item to a local list |
| What does it accept? | The approved version, and an action key |
| What does it change? | One queue item, the state, and the history, all saved together |
| What must it never do? | Send anything, close the gap, or change a packet |
| What if it is sent again? | The same key returns the first item. A different key is refused |

It checks everything again: the caller, the approver, the version, the time, the gap, and the evidence.

## Cancel

Takes a follow-up out of the queue and keeps it in the history. After that, a new follow-up for the same gap is possible.

## Operations that we will not build

| Operation | Why not |
|---|---|
| "Do any action" with a free choice of target | Nina could not know what she was approving, and we could not test it |
| Send an email | Nobody has approved a channel, a recipient, or the use of the data |
| Close a gap when the question is recorded | A question is not evidence |
| An MCP server | Only our own application needs these operations today |

## The test for every contract

Imagine that a stranger calls the operation directly. The rules must still hold. They do, because they are in the service and in the database, not in a page or a prompt.
