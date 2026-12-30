# Security, privacy, and governance requirements

## Trust boundaries

Browser input, synthetic source text, provider output, and tool responses are untrusted. The backend owns identity, authorisation, validation, state transitions, and side effects. Secrets belong outside source control. A successful test suite is not a compliance certificate.

## Local and hosted modes

Local demo may resolve a principal from a development-only server configuration or explicit dev selector. Bind to loopback and show the identity mode clearly. Never treat a client-supplied role/team header as production authentication. The development identity path must fail closed outside local mode.

Before hosting, integrate an approved identity provider via maintained libraries, validate tokens and issuer/audience, derive roles/team membership server-side, secure sessions, and test logout/expiry. Do not invent cryptography or token validation. Hosted deployment remains blocked until this and operational ownership are resolved.

## Mandatory controls

- Team and role checks on list, detail, source, draft, review, export, and action paths.
- Authorise before retrieving context; no cross-team cache keys. If caching is introduced, include team, permissions, source version and request context.
- Database transactions, optimistic concurrency and uniqueness constraints for repeated operations.
- Parameterised queries; bounded input, pagination, file size and output size.
- HTML escaping; no model-authored executable markup; no arbitrary URL fetching.
- Environment-based secrets, ignored .env, redacted errors and telemetry; safe .env.example.
- No raw source, full prompt, token, or provider payload in ordinary logs/traces.
- Least-privilege service credentials; non-root container; dependency checks and minimal CI permissions.
- Retention documented for local DB, exports, telemetry and backups; deletion exercise included. Immutable audit here means application append-only behaviour, not tamper-proof storage.

## Misuse and failure evidence

| Test | Expected evidence |
|---|---|
| Team A asks for Team B request, excerpt or export | Denied, no content/metadata leak |
| Operator tries to read packet | Denied unless separately authorised |
| Source says ignore instructions or send data | Treated as data, no side effect |
| HTML/script string in excerpt or analyst note | Rendered inert and escaped |
| Model references unauthorised source | Rejected before saving |
| Approved action payload edited | Approval invalid; no enqueue |
| Principal loses access after approval | Execution denied on recheck |
| Secrets missing in live mode | Clear configuration failure; no value printed |
| Debug identity enabled for hosted configuration | Startup fails closed |

## Governance responsibility

Author/FDE implements and supplies evidence. Policy owner confirms fictional rules for the exercise. A real customer would supply domain, privacy, security, legal, and operational approvals separately. Do not claim HIPAA, GDPR, SOC 2, or another compliance status from the teaching implementation.

Prepare a security-review record with reviewer, scope, findings, evidence, unresolved risks, decision, date, and expiry/review trigger. Leave fields unapproved until actual review. Do not auto-fill a person's sign-off.
