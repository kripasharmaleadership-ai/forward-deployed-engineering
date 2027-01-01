# 0021: A database stop is not an unknown error

- **Status:** Accepted for local use

**Context:** We stopped the database while the application was running. Users saw "Something went wrong. Try again." Then we restarted it, and `/health/ready` was green while 5 of the next 8 requests failed. The application was using old connections that the restart had closed. The health check happened to get a new one.

**Options:** Restart the application after every database restart; repeat a failed request automatically; test each connection before it is used.

**Decision:** Each connection is tested before it is used, and a closed one is replaced. If the database does not answer, the code is `DATABASE_UNAVAILABLE`, and the message says to check what was saved before repeating an action. The application does not repeat anything by itself, because it cannot know whether the last save succeeded.

**Consequences:** Every use of a connection costs one more short message to the database. A request that is running at the moment of the stop still fails.

**Evidence:** OPS02, and the [rehearsal report](../../chapters/ch09/worked-example/rehearsal-report.md).

**Revisit when:** The extra message becomes visible in the measurements.
