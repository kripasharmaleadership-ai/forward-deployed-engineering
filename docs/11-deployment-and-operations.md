# Deployment, operations, and maintenance

## Lifecycle placement

Discovery/Inception identify hosting constraints, identity, data boundaries and support ownership. Construction packages the service and rehearses staging/rollback. Operation deploys a controlled version, enables users, monitors and recovers. Maintenance releases changes through the same tests. Chapter 9 teaches this in depth; no need to defer operational design until then.

## Local reference environment

Docker Compose: application and PostgreSQL with persistent local volume. Keep database port exposure local or disabled outside development. Use a non-root app container, pinned base image, environment configuration, health checks and migrations. No credentials in Dockerfile/build args/image layers. Provide a safe reset command with guardrails and explicit data-loss confirmation.

Document exact native and Docker commands after testing them. Validate the author's Mac environment first when accessible; report Windows/Linux as untested until verified. A container that builds is not automatically a successful application deployment.

## CI

On pull requests: formatting/lint/type checks, unit tests, PostgreSQL integration tests, mock evaluations, package/container build as practical. Minimise workflow permissions and pin third-party actions to reviewed immutable revisions. Pull-request CI must not expose secrets to untrusted code. Live API evaluation is separate, opt-in and budget-controlled.

## External deployment readiness

Prepare configuration and runbook, but do not provision infrastructure from this pack alone. Required owner decisions: target platform/account/region, spend limit, domain/TLS, approved identity provider, secrets store, network rules, backup destination, retention, incident owner and support hours. Replace dev identity before network exposure. Keep all data synthetic in the public demo.

## Release and rollback

Version code, dependencies, migrations, fixture schema, prompts and model config. Build a tagged image. Rehearse migration and smoke tests, then a small controlled rollout. Keep an earlier image/config available. Separate deployment from enabling all users.

Database changes need a compatibility plan: prefer additive migrations; test old/new version compatibility. Application rollback cannot automatically undo destructive schema changes. Backup/restore or a forward fix may be required. Never claim rollback readiness without a rehearsal.

## Observability

OpenTelemetry instrumentation should record trace ID, route, duration, result code, provider mode and bounded technical attributes. Do not include source text, prompts, tokens, user names or full case IDs as metric labels. Keep metrics low-cardinality. Correlate internal events through opaque IDs with controlled access.

Track availability, errors, source failures, generation validation failures, completed packets, returned packets and latency distribution. Task-level outcomes supplement endpoint health. p95/p99 need an adequate stated sample; k6 runs must target the local demo or an explicitly authorised environment with a bounded rate and duration.

## Incident exercise

Inject a synthetic connector outage. Observe SOURCE_UNAVAILABLE, preserved draft and trace. Communicate impact and workaround, restore connector, retry safely, verify no duplicate effects, and record timeline. Separately inject slow provider behaviour to distinguish average latency from tail experience. No real customer or production endpoint is used.

Runbook fields: symptom; impact; owner; diagnostic steps; safe action; rollback/restore condition; user message; recovery verification; escalation; follow-up tests. Create runbooks for database unavailable, provider unavailable, invalid output spike, source version change and failed migration.

## Maintenance and handoff

Rehearse backup and restore to a separate database, verify counts/hashes and access rules, and document measured recovery time for the test environment only. Update dependencies/model/prompt through regression checks. Train a second maintainer using a deliberate failure without Arjun's intervention. Record unresolved risks and owner acknowledgements rather than declaring the service self-sufficient.
