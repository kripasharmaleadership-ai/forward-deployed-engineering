# API and user interface contract

Implement `/api/v1` routes and document actual examples in generated OpenAPI and reader docs. The route names below are intended contracts; record any justified change.

| Method and route | Purpose | Main checks |
|---|---|---|
| GET /requests | List permitted requests with pagination | Team filtering; no global counts leaking other teams |
| GET /requests/{id} | Case details, source status and gaps | Backend role and team checks |
| POST /requests/{id}/drafts | Start generation; return attempt and draft if successful | Analyst; bounded input; idempotency key |
| GET /attempts/{id} | Generation outcome | Same team and role scope |
| GET /packets/{id}/revisions/{revision} | Immutable/current evidence view | Authorisation; source snapshot |
| PATCH /packets/{id}/draft | Edit permitted draft fields | Analyst; expected_revision; validation |
| POST /packets/{id}/submit | Submit snapshot for review | Analyst; idempotency key; gap acknowledgement |
| POST /packets/{id}/reviews | REVIEWED or RETURNED | Reviewer; submitted revision; reason for return |
| GET /packets/{id}/export | Download escaped HTML or JSON packet | Same access as view; safe attachment filename |
| GET /sources/{id}/excerpts/{excerpt_id} | Exact cited passage | Team permission and snapshot/version |
| GET /health/live | Process liveness | No secrets or internal errors |
| GET /health/ready | Database/config readiness | Sanitised failure state |

### What was built, and why it differs

- `expected_revision` became `expected_change`. It is a number that grows with every change, because two edits can happen inside one revision.
- `GET /packets/{id}/history` was added for the history view.
- A correction uses `POST /requests/{id}/drafts`. After a return, a successful draft starts the next revision.
- `POST /packets/{id}/reviews` also needs an `Idempotency-Key`.
- The passage route also needs `version` and `request_id`, because a passage is evidence only for one request.
- `PATCH /packets/{id}/draft` changes only the analyst's note. Statements come from a checked draft.
- A failed output check returns 502. Requests are not throttled, so 429 is not used.
- `GET /openapi.json` is at `/api/v1/openapi.json`. The interactive pages are off.

Use opaque IDs. A deliberate 404 response can conceal resource existence from unauthorised users; use it consistently. Distinguish forbidden action on a visible object (403) from unauthenticated access (401). Invalid payload 422; stale state/idempotency conflict 409; upstream unavailable 503; throttled requests 429. Include stable machine-readable error codes.

## Error envelope

Fields: code, message, next_action, retryable, trace_id. Never return stack traces, API keys, raw prompts, or full upstream responses.

Examples:
- SERVICE_DATE_UNKNOWN: “The service date is not confirmed. Keep this packet partial and ask the source owner for confirmation.” This is a business gap in a successful draft, not necessarily an HTTP failure.
- SOURCE_UNAVAILABLE: “The document service could not be reached. Your saved draft is unchanged. Try again later or contact support with this reference.”
- REVISION_CONFLICT: “This packet changed while you were editing. Reload the latest version before saving.”
- OUTPUT_VALIDATION_FAILED: “The draft could not be verified against its sources. No new draft was saved. Retry or prepare the packet manually.”

## UI screens

1. Request list: fictional banner, mock/live label, status, gaps, last update; filters with keyboard labels.
2. Request workspace: distinct received/service/effective dates; source availability; generate button; progress/failure state.
3. Packet workspace: statement beside cited excerpt; visible version and date; gaps and owners; excluded records with reasons; editable analyst notes clearly distinguished from model text.
4. Review view: submitted snapshot; partial/completeness label; return reason; review acknowledgement explicitly unrelated to claim approval.
5. History view: revisions and audit summary, with permissions preserved.

Use semantic HTML, visible focus, labels, readable contrast, text alongside colour, and an accessible status region for generation. Escape document content; never render model HTML directly. Browser actions need the same validation as API clients. Protect cookie-authenticated mutating routes against CSRF when that identity mechanism is introduced.

## Repeat and concurrent requests

Scope idempotency keys by principal, action and resource; persist request payload hash and outcome transactionally. Same key/same payload returns the prior effect; same key/different payload returns conflict. Expected revision checks and database constraints prevent race conditions. Do not rely on disabling a button to avoid duplicates.
