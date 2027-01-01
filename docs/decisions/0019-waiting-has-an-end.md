# 0019: Waiting has an end, and only one part repeats

- **Status:** Accepted for local use. The numbers are practice values, not agreed targets

**Context:** An import limited the pauses between attempts, but not the time inside one attempt. A source that never answered would have held the import for ever. A slow draft had no limit either.

**Options:** Trust each adapter to stop itself; limit each attempt only; limit each attempt and the whole task.

**Decision:**

| Work | One attempt | Whole task | Attempts |
|---|---|---|---|
| Import documents | 2 seconds | 20 seconds | 3 for each page |
| Prepare a draft | 5 seconds | The same | 1. A person decides whether to try again |

Only the importer repeats an attempt. A draft, a save, and a review are never repeated automatically.

Python cannot stop a call that is running, so the call may finish later. Its answer is thrown away. This is safe because a source or a provider only returns text, and the caller saves it. Never use this limit for an action with an effect.

**Consequences:** After a timeout, the source may still be working on the old request while we send a new one. Each abandoned call keeps a thread until it ends. The time for the database is not limited here, only checked between the steps.

**Evidence:** OPS01.

**Revisit when:** A real source or model is connected. Use its own connection and request limits too, count its built-in retries, and agree the values with its owner.
