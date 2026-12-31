# 0008: Repeated clicks and old copies are different problems

- **Status:** Accepted

**Context:** A person may click twice. Two people may edit the same draft.

**Decision:** Every packet has a `change` number that grows with each change. An edit must send the number it started from. Drafts, submissions, and reviews also send a key that names one intended action. The key and its result are saved in the same transaction as the change.

- Same key, same content: the first result is returned.
- Same key, different content: refused.
- Old change number: refused, and nothing is overwritten.

Each change locks the request first, so two changes to one packet run one after the other. No lock is held while a draft is being written.

**Options not chosen:** Disabling the button, because it does not protect the API. The revision number alone, because two edits can happen inside one revision.

**Consequences:** Clients must send both values. A failed action does not use up its key.

**Evidence:** Tests send the same submission four times at once, and two first drafts at once.

**Revisit when:** Waiting for a lock becomes visible to users, or old keys need to be deleted.
