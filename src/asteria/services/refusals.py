"""Refused attempts: who, what action, and when. Never what was asked for or what it contains."""

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from asteria.services.actions import now
from asteria.storage.tables import PrincipalRow, RefusalRow
from asteria.trace import trace_id

UNKNOWN = "unknown"


def record_refusal(engine: Engine, principal_id: str, action: str, code: str) -> None:
    """Save one refusal by itself, because the refused action saved nothing."""
    with Session(engine) as session, session.begin():
        # The name comes from the caller and could hold anything, so keep only a name we know.
        known = session.get(PrincipalRow, principal_id) is not None
        session.add(
            RefusalRow(
                actor_id=principal_id if known else UNKNOWN,
                action=action,
                code=code,
                trace_id=trace_id(),
                created_at=now(),
            )
        )


def recent_refusals(engine: Engine, limit: int) -> list[RefusalRow]:
    with Session(engine) as session:
        newest = select(RefusalRow).order_by(RefusalRow.refusal_id.desc()).limit(limit)
        return list(session.scalars(newest))
