# Comparison plan: Arjun's version

*Fictional teaching example. **Nothing here has been measured.***

## What we compare

| Approach | What it is | What it can tell us |
|---|---|---|
| Today's process | An analyst prepares the packet by hand | How much effort and rework exists now |
| Fixed template | The mock in this project | Whether the packet structure helps. It is also the technical baseline |
| Live model | Not connected, and not approved | Whether a model improves on the template |

A passing test of the mock shows that the workflow works. It says nothing about the quality of a model.

## Cases

- Routine requests, older policy versions, unknown dates, and records from another request
- Every approach gets the same permitted records
- Someone other than Arjun chooses a second set. Nobody uses it to improve the prompt

The invented requests in this project can test the method. They are too few, and too tidy, to support a claim about the department.

## Questions for the reviewer

The reviewer is not told which approach wrote the packet.

| Question | How it is recorded |
|---|---|
| Can you find the source of each statement? | Yes or no for each statement |
| Does the quote support the statement? | Supported, partly, or not supported, with a reason |
| Is every known gap still visible? | Count of missing gaps. More than zero is a failure |
| Is the reason for the policy version clear? | Yes or no, with a comment |
| How much did you correct? | Number of changes and minutes |

Use the [Chapter 2 definitions](../../ch02/worked-example/baseline-plan.md) for effort, waiting, and rework.

## Agree before any live model is used

| Item | Decision | Owner |
|---|---|---|
| Permitted data | Open. Invented records only until then | Data owner, not yet identified |
| Approved environment | Open | Technology lead |
| Cost limit and waiting time | Open | Operations manager |
| What result is good enough | Open. Agree it before seeing any result | Reviewer and operations manager |

Record the provider, model, prompt version, settings, and case version for every run.

## Decision rule

Keep the template unless the model gives a clear benefit on the agreed questions, loses no gap, and stays within the agreed cost. Better wording alone is not enough.

## Results

NOT MEASURED
