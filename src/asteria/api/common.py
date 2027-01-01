"""Shared by the API and the web pages: who is asking, and how errors are reported."""

import re
from typing import Annotated

from fastapi import Depends, Header, Request
from pydantic import BaseModel

from asteria import errors
from asteria.services.evidence import EvidenceService
from asteria.services.follow_ups import FollowUpService
from asteria.services.packets import PacketService
from asteria.trace import trace_id

USER_COOKIE = "asteria_practice_user"
STATUS = {
    errors.InputError: 422,
    errors.GapsNotAcknowledgedError: 422,
    errors.NotFoundError: 404,
    errors.NotEvidenceError: 422,
    errors.ForbiddenActionError: 403,
    errors.ContentWithheldError: 409,
    errors.RevisionConflictError: 409,
    errors.InvalidStateError: 409,
    errors.EvidenceChangedError: 409,
    errors.KeyReusedError: 409,
    errors.ApprovalError: 409,
    errors.ProposalExpiredError: 409,
    errors.GapClosedError: 409,
    errors.DuplicateFollowUpError: 409,
    errors.LimitReachedError: 409,
    errors.SourceNotCheckedError: 503,
    errors.ProviderUnavailableError: 503,
    errors.DatabaseUnavailableError: 503,
    errors.OutputValidationError: 502,
}


class NoUserError(errors.AsteriaError):
    code = "NO_PRACTICE_USER"
    next_action = "Choose an invented user, such as nina."


class ErrorBody(BaseModel):
    code: str
    message: str
    next_action: str
    retryable: bool
    trace_id: str


def error_body(error: errors.AsteriaError) -> ErrorBody:
    return ErrorBody(
        code=error.code,
        message=error.message,
        next_action=error.next_action,
        retryable=error.retryable,
        trace_id=trace_id(),
    )


def status_of(error: errors.AsteriaError) -> int:
    return 401 if isinstance(error, NoUserError) else STATUS.get(type(error), 500)


def practice_user(request: Request, x_practice_user: Annotated[str | None, Header()] = None) -> str:
    """A choice, not a sign-in. The database still decides what this user may do."""
    user = x_practice_user or request.cookies.get(USER_COOKIE)
    if not user:
        raise NoUserError("No practice user was chosen.")
    return user


def packet_service(request: Request) -> PacketService:
    service: PacketService = request.app.state.packets
    return service


def evidence_service(request: Request) -> EvidenceService:
    service: EvidenceService = request.app.state.evidence
    return service


def follow_up_service(request: Request) -> FollowUpService:
    service: FollowUpService = request.app.state.follow_ups
    return service


User = Annotated[str, Depends(practice_user)]
Packets = Annotated[PacketService, Depends(packet_service)]
Evidence = Annotated[EvidenceService, Depends(evidence_service)]
FollowUps = Annotated[FollowUpService, Depends(follow_up_service)]


def export_name(request_id: str, revision: int, kind: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9-]", "_", request_id)[:60]
    return f"packet-{safe}-revision-{revision}.{kind}"
