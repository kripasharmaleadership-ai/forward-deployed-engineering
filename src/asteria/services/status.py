"""What works now, for the person who runs the service. Counts and codes, never content."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import Engine, func, select, text
from sqlalchemy.orm import Session

from asteria import __version__
from asteria.storage.tables import (
    GenerationAttemptRow,
    PacketRevisionRow,
    QueueItemRow,
    SyncStateRow,
)


@dataclass(frozen=True)
class Status:
    release: str
    tables: str
    source_checked: bool
    problem: str
    last_success_at: datetime | None
    packets: str
    queued: int
    failed_drafts: str


def read_status(engine: Engine, source: str) -> Status:
    with Session(engine) as session:
        state = session.get(SyncStateRow, source)
        if state is None:
            problem = "No import has run yet."
        elif state.last_result == "RUNNING":
            problem = "An import is running, or it was cut off."
        else:
            problem = f"The last import stopped: {state.failure_code}."
        counts = session.execute(
            select(PacketRevisionRow.lifecycle, func.count())
            .group_by(PacketRevisionRow.lifecycle)
            .order_by(PacketRevisionRow.lifecycle)
        ).all()
        failed = session.execute(
            select(GenerationAttemptRow.failure_code, func.count())
            .where(
                GenerationAttemptRow.status == "FAILED",
                GenerationAttemptRow.started_at > datetime.now(UTC) - timedelta(days=1),
            )
            .group_by(GenerationAttemptRow.failure_code)
            .order_by(GenerationAttemptRow.failure_code)
        ).all()
        queued = select(func.count()).where(QueueItemRow.cancelled_at.is_(None))
        return Status(
            release=__version__,
            tables=str(session.scalar(text("SELECT version_num FROM alembic_version"))),
            source_checked=state is not None and state.last_result == "SUCCEEDED",
            problem=problem,
            last_success_at=state.last_success_at if state else None,
            packets=", ".join(f"{count} {name.lower()}" for name, count in counts),
            queued=session.scalar(queued) or 0,
            failed_drafts=", ".join(f"{count} {code}" for code, count in failed),
        )
