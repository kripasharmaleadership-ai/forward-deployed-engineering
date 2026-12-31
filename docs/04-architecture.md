# Architecture and implementation decisions

## Default design

Use Python with FastAPI, Pydantic contracts, SQLAlchemy and Alembic migrations, PostgreSQL, pytest, and a small server-rendered HTML interface using Jinja templates and minimal JavaScript. Use a virtual environment and a committed dependency lock. Select supported compatible versions at implementation time and record exact tested versions; do not use unpinned `latest` images.

Why: one primary programming language and one service keep the project understandable. PostgreSQL matches the book's planned data path and enables realistic transactions. Docker Compose provides a reproducible local database. The browser uses the same domain service as the API. Avoid a second frontend build system for the initial book edition.

## Component boundaries

```mermaid
flowchart TD
  UI[Browser interface] --> API[API and authorisation]
  API --> WORK[Evidence workflow]
  WORK --> SOURCE[Source connector]
  WORK --> MODEL[Provider adapter]
  WORK --> DB[PostgreSQL]
  SOURCE --> FIX[Versioned synthetic sources]
  MODEL --> MOCK[Deterministic mock]
  MODEL --> LIVE[Optional live provider]
```

Authorisation applies before source filtering and again when returning source details or exporting. A generation service receives only the permitted evidence set. All writes use transactions. A source snapshot and content hash identify what a packet actually used.

## Suggested source layout

- src/asteria/main.py: application entry point and configuration wiring.
- src/asteria/api/: routes, request/response schemas, principal resolution.
- src/asteria/domain/: policy selection, packet states, gaps, review rules.
- src/asteria/services/: orchestration, source validation, exports, action approval.
- src/asteria/adapters/: mock/live model providers and synthetic source connector.
- src/asteria/storage/: database models, repositories, migrations.
- src/asteria/web/: templates and static assets.
- tests/unit/, tests/integration/, tests/e2e/: separate behaviour levels.
- evaluations/: labelled fixtures, runner, reports, optional Promptfoo configuration. See the [evaluation guide](../evaluations/README.md).
- sample-data/: synthetic originals and manifest; no real data.
- deployment/: Dockerfiles, compose, deployment checklist, local incident scripts.

## Contracts

Source connector returns typed records with stable IDs, versions, team scope, availability, timestamps, content hashes, and provenance. Pagination uses stable cursor ordering. Retries are bounded; duplicate items are deduplicated by ID/version, not discarded solely because text matches.

Provider interface: generate(packet_context) -> DraftResult. DraftResult contains claim statements with allowed excerpt IDs and exact supporting quotes, unresolved gaps, provider mode, model/config identifier, and usage if available. Provider adapter cannot write to the database or call tools.

Generation request returns an attempt ID. For the first local edition, a bounded synchronous provider call is acceptable; persist the attempt before calling and finalise after validation. On restart, mark abandoned pending attempts interrupted and allow an explicit retry. Do not claim a durable task queue exists. Add a queue only if measured need justifies it.

## Policy selection

A deterministic rule selects by request type, confirmed service date, team permission, and version interval. Zero matches means missing/unknown applicability; multiple matches means conflict. An LLM must not choose between contradictory policy rules. Details and dates are defined in docs/05-data-and-fixtures.md.

## Decisions to record

Create numbered ADR files in docs/decisions/ with Status, Context, Options, Decision, Consequences, Evidence, and Revisit trigger. Initial ADRs: modular monolith; PostgreSQL; deterministic policy rules; offline-first mock provider; server-rendered UI; local dev identity; immutable packet revisions; no real external actions. These are specification defaults until implemented and tested.

Do not change this stack casually. If installation or compatibility blocks it, document evidence and propose the smallest substitute without silently rewriting the book's teaching path.
