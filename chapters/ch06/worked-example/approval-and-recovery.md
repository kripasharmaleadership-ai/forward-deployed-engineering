# Approval and recovery: Arjun's version

*Fictional teaching example. The rules below work in this project, except the last section.*

## States

```mermaid
stateDiagram-v2
    [*] --> Proposed
    Proposed --> Approved: Analyst approves this version
    Approved --> Proposed: Someone changes the text
    Approved --> Recorded: Every check passes again
    Proposed --> Cancelled
    Approved --> Cancelled
    Recorded --> Cancelled
```

| State | What it means | What it does **not** mean |
|---|---|---|
| Proposed | The text is waiting for a person | Someone has agreed to it |
| Approved | A person approved this exact version | It is in the queue |
| Recorded | One item is in the local list | It was sent, received, or answered |
| Cancelled | Nobody should act on it | It never existed. The history keeps it |
| Expired | 24 hours have passed without recording it | The question is wrong. Saving the text again starts a new version |

## What an approval covers

- **Approved by:** an analyst in the team, by name
- **Exact content:** request, gap, role, text, the state of the evidence, and the time limit
- **Valid for:** 24 hours from when that version was written

The application makes a short code, called a digest, from this content. The digest shows whether something changed. It does not give permission. The application still checks who approved and whether they may.

| If this changes | What happens |
|---|---|
| One word in the text | New version. It needs a new approval |
| The evidence for the request | Recording stops. Nina reads the request, then saves a new version |
| The gap closes | Recording stops. The follow-up is not needed |
| The approver loses permission | Recording stops, even if a colleague presses the button |
| 24 hours pass | Recording stops. Nina saves the text again and approves it |

## Repeated actions

| Situation | Result | What prevents a second item |
|---|---|---|
| The same click arrives twice | The first item is returned | The action key |
| Two people ask the same question | The second person sees the first follow-up | One open follow-up for each gap |

These are different problems. A new key is not a reason to ask again.

## If the process stops

| Where it stops | What is saved | What a retry does |
|---|---|---|
| Before the item is saved | The approval. No queue item | Checks everything again, then records it |
| After it is saved, before Nina sees the answer | The item and its result | Returns the same item |

This works because everything is saved in one database transaction. A real email service would not share that transaction. The same promise would then need a new design.

## Evidence that arrives after a review

**Agreed in the story, and not built.** When new evidence arrives for a reviewed packet:

- An authorised analyst reads the evidence and starts a new review cycle by hand.
- The new packet links to the old one. The old packet never changes.
- The new gaps and statements get their own review.
- No model and no follow-up can start a cycle.

Until it is built, Nina keeps the reviewed packet and handles the new evidence outside the assistant. See [decision 0014](../../../docs/decisions/0014-a-new-linked-review-cycle.md).
