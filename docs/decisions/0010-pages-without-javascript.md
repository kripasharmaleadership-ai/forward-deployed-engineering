# 0010: Pages from the server, without JavaScript

- **Status:** Accepted for local use

**Context:** Readers should be able to follow one request from a button to the database.

**Decision:** The server makes the pages with Jinja templates and ordinary forms. The pages and the API call the same service. The pages load nothing from the internet and block all scripts.

The practice user is kept in a cookie, so the server refuses changes that come from another site. The server listens on this computer only, and there is no setting to change that.

**Consequences:** Every action loads a page. The interactive API page is turned off because it needs scripts from the internet. The API description is still available as JSON.

**Evidence:** `tests/integration/test_web.py`.

**Revisit when:** A real sign-in is added, or a task needs live updates.
