# 0001: One Python service with PostgreSQL

- **Status:** Accepted for the teaching project

**Context:** Readers need code they can follow and rules they can test.

**Options:** One service; several small services; files or SQLite instead of a database server.

**Decision:** One Python package with separate folders for rules, adapters, services, and storage. PostgreSQL stores the data. FastAPI will be added when there is an API to build. Until then, the project uses commands.

**Consequences:** Readers must run PostgreSQL. In return, constraints, transactions, and row locks behave as they would in a real service.

**Evidence:** The tests run against PostgreSQL 17, including its constraints.

**Revisit when:** One part needs to be released or scaled on its own.
