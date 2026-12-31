"""Routes under /api/v1. Every route needs a practice user, and the service checks permission."""

from datetime import date, datetime
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Header, Query, Response
from pydantic import BaseModel, ConfigDict, Field

from asteria.api.common import ErrorBody, Evidence, FollowUps, Packets, User, export_name
from asteria.services.follow_ups import FollowUpOutcome, FollowUpPage, FollowUpView, Queue
from asteria.services.packets import (
    AttemptView,
    HistoryView,
    LeaveOut,
    Outcome,
    PacketView,
    RequestPage,
)
from asteria.web.pages import render_export

ERRORS: dict[int | str, dict[str, Any]] = {
    code: {"model": ErrorBody} for code in (401, 403, 404, 409, 422, 502, 503)
}
router = APIRouter(prefix="/api/v1", responses=ERRORS)

Key = Annotated[
    str,
    Header(
        alias="Idempotency-Key",
        min_length=8,
        max_length=100,
        description="Names one intended action. Send the same key when you repeat it.",
    ),
]
Text = Annotated[str, Field(max_length=2000)]
Id = Annotated[str, Field(min_length=1, max_length=100)]


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LeaveOutBody(Body):
    document_id: Id
    version: Annotated[int, Field(ge=1)]
    reason: Text


class DraftBody(Body):
    expected_change: int | None = None
    leave_out: Annotated[list[LeaveOutBody], Field(max_length=50)] | None = None


class NoteBody(Body):
    expected_change: int
    analyst_note: Text


class SubmitBody(Body):
    expected_change: int
    acknowledged_gaps: Annotated[list[Id], Field(max_length=50)] = []


class ReviewBody(Body):
    revision: Annotated[int, Field(ge=1)]
    outcome: Literal["REVIEWED", "RETURNED"]
    reason: Text = ""


class ProposeBody(Body):
    gap_id: Id


class WordingBody(Body):
    expected_change: int
    body: Text


class ApproveBody(Body):
    version: Annotated[int, Field(ge=1)]
    digest: Id


class EnqueueBody(Body):
    version: Annotated[int, Field(ge=1)]


class CancelBody(Body):
    expected_change: int


class UsedRecord(BaseModel):
    document: str
    document_type: str
    passages: list[dict[str, str]]


class LeftOutRecord(BaseModel):
    document: str
    reason_code: str
    reason: str


class GapBody(BaseModel):
    kind: str
    item: str
    owner: str
    next_action: str


class RequestDetail(BaseModel):
    request_id: str
    received_at: datetime
    service_date: date | None
    service_date_status: str
    policy: str | None
    policy_reason: str
    completeness: Literal["COMPLETE", "PARTIAL"]
    source_checked: bool
    source_checked_at: datetime | None
    used: list[UsedRecord]
    left_out: list[LeftOutRecord]
    gaps: list[GapBody]
    packet_id: str | None


class Excerpt(BaseModel):
    document: str
    passage_id: str
    text: str
    source_system: str
    content_hash: str
    retrieved_at: datetime
    newer_version: int | None


@router.get("/requests")
def list_requests(
    user: User,
    packets: Packets,
    after: Annotated[str, Query(max_length=100)] = "",
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> RequestPage:
    return packets.requests(user, after=after, limit=limit)


@router.get("/requests/{request_id}")
def get_request(request_id: str, user: User, evidence: Evidence, packets: Packets) -> RequestDetail:
    view = evidence.report(user, request_id)
    report, request = view.report, view.report.request
    packet = packets.packet_for(user, request_id)
    return RequestDetail(
        request_id=request.request_id,
        received_at=request.received_at,
        service_date=request.service_date,
        service_date_status=request.service_date_status,
        policy=report.policy.selected.label if report.policy.selected else None,
        policy_reason=report.policy.reason,
        completeness="COMPLETE" if report.complete else "PARTIAL",
        source_checked=view.source_checked,
        source_checked_at=view.last_success_at,
        used=[
            UsedRecord(
                document=d.label,
                document_type=d.document_type,
                passages=[{"passage_id": p.passage_id, "text": p.text} for p in d.passages],
            )
            for d in report.used
        ],
        left_out=[
            LeftOutRecord(document=i.label, reason_code=i.reason_code, reason=i.reason)
            for i in report.left_out
        ],
        gaps=[
            GapBody(kind=g.kind, item=g.item, owner=g.owner, next_action=g.next_action)
            for g in report.gaps
        ],
        packet_id=packet.packet_id if packet else None,
    )


@router.post("/requests/{request_id}/drafts", status_code=201)
def prepare_draft(
    request_id: str, body: DraftBody, key: Key, user: User, packets: Packets
) -> Outcome:
    leave_out = None
    if body.leave_out is not None:
        leave_out = [LeaveOut(i.document_id, i.version, i.reason) for i in body.leave_out]
    return packets.draft(
        user, request_id, key=key, expected_change=body.expected_change, leave_out=leave_out
    )


@router.get("/attempts/{attempt_id}")
def get_attempt(attempt_id: str, user: User, packets: Packets) -> AttemptView:
    return packets.attempt(user, attempt_id)


@router.get("/packets/{packet_id}/revisions/{revision}")
def get_revision(packet_id: str, revision: int, user: User, packets: Packets) -> PacketView:
    return packets.packet(user, packet_id, revision)


@router.get("/packets/{packet_id}/history")
def get_history(packet_id: str, user: User, packets: Packets) -> HistoryView:
    return packets.history(user, packet_id)


@router.patch("/packets/{packet_id}/draft")
def edit_draft(packet_id: str, body: NoteBody, user: User, packets: Packets) -> Outcome:
    return packets.save_note(
        user, packet_id, expected_change=body.expected_change, note=body.analyst_note
    )


@router.post("/packets/{packet_id}/submit")
def submit_packet(
    packet_id: str, body: SubmitBody, key: Key, user: User, packets: Packets
) -> Outcome:
    return packets.submit(
        user,
        packet_id,
        key=key,
        expected_change=body.expected_change,
        acknowledged_gaps=body.acknowledged_gaps,
    )


@router.post("/packets/{packet_id}/reviews")
def review_packet(
    packet_id: str, body: ReviewBody, key: Key, user: User, packets: Packets
) -> Outcome:
    return packets.review(
        user,
        packet_id,
        key=key,
        revision=body.revision,
        outcome=body.outcome,
        reason=body.reason,
    )


@router.get("/packets/{packet_id}/export", response_class=Response)
def export_packet(
    packet_id: str,
    user: User,
    packets: Packets,
    kind: Annotated[Literal["json", "html"], Query(alias="format")] = "json",
    revision: int | None = None,
) -> Response:
    view = packets.export(user, packet_id, revision)
    name = export_name(view.request_id, view.revision, kind)
    if kind == "json":
        content, media = view.model_dump_json(indent=2), "application/json"
    else:
        content, media = render_export(view), "text/html; charset=utf-8"
    return Response(
        content,
        media_type=media,
        headers={"Content-Disposition": f'attachment; filename="{name}"'},
    )


@router.get("/sources/{document_id}/excerpts/{passage_id}")
def get_excerpt(
    document_id: str,
    passage_id: str,
    version: int,
    request_id: str,
    user: User,
    evidence: Evidence,
) -> Excerpt:
    """One exact passage, if it is evidence for this request today."""
    view = evidence.passage(user, request_id, document_id, version, passage_id)
    return Excerpt(**vars(view))


# Follow-ups. No route here, or anywhere else, sends a message.


@router.get("/queue")
def get_queue(user: User, follow_ups: FollowUps) -> Queue:
    return follow_ups.queue(user)


@router.get("/requests/{request_id}/follow-ups")
def list_follow_ups(request_id: str, user: User, follow_ups: FollowUps) -> FollowUpPage:
    return follow_ups.for_request(user, request_id)


@router.post("/requests/{request_id}/follow-ups", status_code=201)
def propose_follow_up(
    request_id: str, body: ProposeBody, key: Key, user: User, follow_ups: FollowUps
) -> FollowUpOutcome:
    return follow_ups.propose(user, request_id, key=key, gap_id=body.gap_id)


@router.get("/follow-ups/{follow_up_id}")
def get_follow_up(follow_up_id: str, user: User, follow_ups: FollowUps) -> FollowUpView:
    return follow_ups.one(user, follow_up_id)


@router.patch("/follow-ups/{follow_up_id}")
def edit_follow_up(
    follow_up_id: str, body: WordingBody, user: User, follow_ups: FollowUps
) -> FollowUpOutcome:
    return follow_ups.edit(user, follow_up_id, expected_change=body.expected_change, body=body.body)


@router.post("/follow-ups/{follow_up_id}/approve")
def approve_follow_up(
    follow_up_id: str, body: ApproveBody, key: Key, user: User, follow_ups: FollowUps
) -> FollowUpOutcome:
    return follow_ups.approve(user, follow_up_id, key=key, version=body.version, digest=body.digest)


@router.post("/follow-ups/{follow_up_id}/enqueue")
def enqueue_follow_up(
    follow_up_id: str, body: EnqueueBody, key: Key, user: User, follow_ups: FollowUps
) -> FollowUpOutcome:
    """Record an approved follow-up in the local queue. Nothing is sent."""
    return follow_ups.enqueue(user, follow_up_id, key=key, version=body.version)


@router.post("/follow-ups/{follow_up_id}/cancel")
def cancel_follow_up(
    follow_up_id: str, body: CancelBody, key: Key, user: User, follow_ups: FollowUps
) -> FollowUpOutcome:
    return follow_ups.cancel(user, follow_up_id, key=key, expected_change=body.expected_change)
