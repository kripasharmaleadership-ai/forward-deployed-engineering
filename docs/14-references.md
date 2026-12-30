# Official references and verification notes

These are reference starting points, not copied implementation recipes or endorsements. Current APIs, model IDs, package versions and deployment options must be checked when implementing. Do not claim all linked products are used or tested.

## Checked for this pack on 30 December 2026

- Claude Code project memory/instructions: https://code.claude.com/docs/en/memory — informs use of a concise root CLAUDE.md and linked project context. Instructions do not replace executable controls.
- FastAPI official documentation: https://fastapi.tiangolo.com/ — reference for the selected Python service and validation interface.
- Claude structured outputs: https://platform.claude.com/docs/en/build-with-claude/structured-outputs — consult current SDK/model support when implementing the optional adapter. Format validation does not establish semantic correctness.

## Official starting points to verify during implementation

| Topic | Reference |
|---|---|
| Python | https://docs.python.org/3/ |
| PostgreSQL | https://www.postgresql.org/docs/ |
| SQLAlchemy | https://docs.sqlalchemy.org/ |
| Alembic | https://alembic.sqlalchemy.org/ |
| Pydantic | https://docs.pydantic.dev/ |
| pytest | https://docs.pytest.org/en/stable/ |
| Git | https://git-scm.com/doc |
| GitHub Actions | https://docs.github.com/en/actions |
| Docker Compose | https://docs.docker.com/compose/ |
| Promptfoo | https://www.promptfoo.dev/docs/getting-started/ |
| OpenTelemetry | https://opentelemetry.io/docs/ |
| k6 | https://grafana.com/docs/k6/latest/ |
| Langfuse, optional | https://langfuse.com/docs |
| draw.io | https://www.drawio.com/docs/ |
| OWASP GenAI guidance | https://genai.owasp.org/ |

## Book methodology references

These support discussion, not mandatory implementation frameworks. Consult the originals before making specific attribution claims.

- AWS AI-DLC: https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/
- Anthropic FDE engagement guidance: https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents
- OpenAI practical agent guide: https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf
- Google Cloud evaluation documentation: https://cloud.google.com/vertex-ai/generative-ai/docs/models/evaluation-overview
- GOV.UK discovery: https://www.gov.uk/service-manual/agile-delivery/how-the-discovery-phase-works
- GOV.UK contextual research: https://www.gov.uk/service-manual/user-research/contextual-research-and-observation

Maintain an implementation reference log: URL, date checked, capability used, selected version, verification command/result, and changes needed when upstream documentation differs. Use primary sources for technical claims. Do not add a vendor badge or compliance assertion based on reading a guide.
