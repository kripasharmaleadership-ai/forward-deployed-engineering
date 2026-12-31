# 0012: Follow-ups use a fixed workflow, not an agent

- **Status:** Accepted for the local simulation

**Context:** Nina wants help with follow-ups for missing evidence. The steps are known: read the gap, write a question, ask a person, and record it.

**Options:** A fixed workflow; one agent that chooses its next step; several agents.

**Decision:** Build a fixed workflow. Templates write the first text, and a person approves it. No model takes part. The pages and the API call the same service. There is no MCP server and no agent framework, because no other client needs these operations.

**Consequences:** The result is predictable and easy to test. The wording is plain, and Nina may want to change it. A situation that we did not plan needs new code.

**Evidence:** The [Chapter 6 action brief](../../chapters/ch06/worked-example/action-brief.md). No agent has been compared with this workflow.

**Revisit when:** Real cases need different steps each time across several approved sources. Then compare an agent with this workflow on the same cases. Another application that needs these operations is a reason to consider MCP.
