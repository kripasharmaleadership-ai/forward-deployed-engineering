"""Steps that every change shares: who may act, repeated actions, and the list of actions."""

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel
from sqlalchemy.orm import Session

from asteria.domain.models import Role
from asteria.domain.packet import digest
from asteria.errors import ForbiddenActionError, InputError, KeyReusedError
from asteria.services.evidence import Access
from asteria.storage.tables import AuditEventRow, FollowUpRow, IdempotencyRow
from asteria.trace import trace_id


def now() -> datetime:
    return datetime.now(UTC)


def require(access: Access, role: Role) -> None:
    if access.role is not role:
        raise ForbiddenActionError(f"Only the {role.value} can do this.")


def clean_text(value: str, name: str, limit: int) -> str:
    text = value.replace("\r\n", "\n").strip()
    if len(text) > limit:
        raise InputError(f"The {name} is too long. The limit is {limit} characters.")
    if "\x00" in text:
        raise InputError(f"The {name} contains a character that cannot be saved.")
    return text


def repeated[T: BaseModel](
    session: Session,
    access: Access,
    action: str,
    resource: str,
    key: str,
    payload: dict[str, Any],
    kind: type[T],
) -> T | None:
    """The first outcome, if this person already did exactly this."""
    row = session.get(IdempotencyRow, (access.principal_id, action, resource, key))
    if row is None:
        return None
    if row.payload_hash != digest(payload):
        raise KeyReusedError("This action key was already used for something different.")
    return kind.model_validate(row.outcome)


def remember(
    session: Session,
    access: Access,
    action: str,
    resource: str,
    key: str,
    payload: dict[str, Any],
    outcome: BaseModel,
) -> None:
    session.add(
        IdempotencyRow(
            principal_id=access.principal_id,
            action=action,
            resource=resource,
            key=key,
            payload_hash=digest(payload),
            outcome=outcome.model_dump(mode="json"),
            created_at=now(),
        )
    )


def audit(
    session: Session,
    access: Access,
    event_type: str,
    revision: int | None = None,
    result: str = "SUCCEEDED",
    follow_up: FollowUpRow | None = None,
) -> None:
    session.add(
        AuditEventRow(
            request_id=access.request.request_id,
            team_id=access.request.team_id,
            actor_id=access.principal_id,
            event_type=event_type,
            revision=revision,
            follow_up_id=follow_up.follow_up_id if follow_up else None,
            follow_up_version=follow_up.version if follow_up else None,
            result=result,
            trace_id=trace_id(),
            created_at=now(),
        )
    )
