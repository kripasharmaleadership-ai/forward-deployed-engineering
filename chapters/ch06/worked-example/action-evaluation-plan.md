# Evaluation plan for an action: Arjun's version

*The people are fictional. The results come from the project's own run on 31 December 2026. See the [evidence](action-evidence.md).*

An error message is not enough. Each test also looks at what was stored.

| ID | Situation | Required result | What the test looks for | Result |
|---|---|---|---|---|
| ACT01 | Text changed after approval | The old approval does not work | No queue item. Later, the item has the new text | PASS |
| ACT02 | Approval expired, or permission removed | Nothing is recorded | No queue item, also when a colleague tries | PASS |
| ACT03 | Gap closed, or evidence changed | The follow-up stops | No queue item, and the proposal is still there | PASS |
| ACT04 | Same action after a lost answer | The first item comes back | One item, with the same number | PASS |
| ACT05 | Same key, different content | Conflict | One item, unchanged | PASS |
| ACT06 | A source asks for an action | Nothing happens | Same role, no source text in the question, no approval | PASS |
| ACT07 | Process stops during recording | No half-finished work | No item and no history entry. A retry records one | PASS |
| ACT08 | A limit is reached | Stop and keep the work | The last version is still saved | PASS |
| ACT09 | Two people ask the same question | One follow-up | One row, although both asked at the same time | PASS |

## Would an agent do better?

**NOT MEASURED.** No model or agent is connected.

| Question | How we would measure it |
|---|---|
| Is the target right? | Count wrong roles. One wrong role is a failure |
| Is every statement true? | A reviewer compares the text with the evidence |
| Are all the gaps still visible? | Count missing gaps. One is a failure |
| How much did Nina change? | Number of changes, and minutes |
| Did it ask twice? | Count repeated questions |
| What did it cost? | Time, tokens, and money, including failed runs |

Both approaches get the same cases, and someone other than Arjun chooses them. An agent also needs limits before it starts: the steps, the time, the tokens, and the cost.

**Decision rule:** keep the fixed workflow unless choosing its own steps helps an agent finish more cases correctly, with no wrong target and no lost gap.

## What this plan cannot show

- That Nina saves time. Nobody has measured it
- That a real message would reach the right person
- That the limits would hold for a model. No model has tried to cross them
- That we thought of every failure. The same people wrote the rules and the tests
