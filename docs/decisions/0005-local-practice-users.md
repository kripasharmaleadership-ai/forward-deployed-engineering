# 0005: Practice users for local use only

- **Status:** Accepted for local use

**Context:** Permission rules need different users, but the project has no sign-in yet.

**Options:** Build sign-in now; ignore permissions; use invented users on one computer.

**Decision:** The `--as` option chooses an invented user. The database, not the command, holds each user's role and teams. The settings allow only a database on the same computer.

**Consequences:** Anyone using the computer can choose any user. This is practice, not security. Permission checks still run in the backend, so a real sign-in can replace the option later.

**Evidence:** Tests cover other teams, the operator role, unknown users, and remote database settings.

**Revisit when:** Anyone else can reach the application. A real identity provider is needed before that.
