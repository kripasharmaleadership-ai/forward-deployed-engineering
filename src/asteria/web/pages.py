"""Pages made on the server. They need no JavaScript.

Jinja escapes every value, so source text, notes, and drafts are shown as text and never run.
"""

import uuid
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from jinja2 import Environment, FileSystemLoader, StrictUndefined

from asteria.api.common import (
    USER_COOKIE,
    Evidence,
    FollowUps,
    NoUserError,
    Packets,
    User,
    error_body,
    status_of,
)
from asteria.domain.models import Role
from asteria.domain.packet import RULE
from asteria.errors import AsteriaError
from asteria.services.follow_ups import SIMULATED
from asteria.services.packets import LeaveOut, PacketView

USERS = {
    "nina": "Nina, analyst in team A",
    "analyst-a": "Second analyst in team A",
    "reviewer-a": "Reviewer in team A",
    "analyst-b": "Analyst in team B",
}
WORDS = {
    "DRAFT": "Draft",
    "SUBMITTED": "With the reviewer",
    "RETURNED": "Returned for correction",
    "REVIEWED": "Review finished",
    "COMPLETE": "Complete: all required evidence is present",
    "PARTIAL": "Partial: some evidence is missing",
    "MISSING": "Missing",
    "UNRESOLVED": "Not resolved",
    "NOT_CHECKED": "Could not be checked",
}
ACTIONS = {
    "DRAFT_PREPARED": "Draft prepared",
    "NOTE_SAVED": "Note saved",
    "SUBMITTED": "Submitted",
    "RETURNED": "Returned with a reason",
    "REVIEWED": "Review finished",
    "EXPORTED": "Copy downloaded",
    "FOLLOW_UP_PROPOSED": "Follow-up prepared",
    "FOLLOW_UP_EDITED": "Follow-up text changed",
    "FOLLOW_UP_APPROVED": "Follow-up approved",
    "FOLLOW_UP_RECORDED": "Follow-up recorded (nothing sent)",
    "FOLLOW_UP_CANCELLED": "Follow-up cancelled",
}
STATES = {
    "PROPOSED": "Waiting for approval",
    "APPROVED": "Approved, but not recorded yet",
    "ENQUEUED": "Recorded in the simulated queue",
    "CANCELLED": "Cancelled",
    "EXPIRED": "Expired. Save the text again to use it",
}


def _day(value: date | datetime | None) -> str:
    return f"{value.day} {value:%B %Y}" if value else "Unknown"


def _moment(value: datetime | None) -> str:
    return f"{_day(value)}, {value:%H:%M} UTC" if value else "Never"


templates = Environment(
    loader=FileSystemLoader(Path(__file__).parent / "templates"),
    autoescape=True,
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
)
templates.filters.update(
    day=_day, moment=_moment, words=lambda v: WORDS.get(str(v), str(v).replace("_", " ").lower())
)
templates.globals.update(
    users=USERS, actions=ACTIONS, states=STATES, simulated=SIMULATED, RULE=RULE
)


def render(name: str, user: str | None, status: int = 200, **values: Any) -> HTMLResponse:
    values.setdefault("error", None)
    values["new_key"] = lambda: uuid.uuid4().hex
    return HTMLResponse(templates.get_template(name).render(user=user, **values), status)


def render_export(view: PacketView) -> str:
    return templates.get_template("export.html").render(packet=view)


def error_page(error: AsteriaError, user: str | None) -> HTMLResponse:
    if isinstance(error, NoUserError):
        return render("choose.html", None, 401)
    return render("problem.html", user, status_of(error), error=error_body(error))


router = APIRouter(include_in_schema=False)


@router.get("/")
def home(user: User, packets: Packets, after: str = "") -> Response:
    return render("requests.html", user, page=packets.requests(user, after=after))


@router.get("/practice-user")
def choose() -> Response:
    return render("choose.html", None)


@router.post("/practice-user")
def set_user(user: Annotated[str, Form()]) -> Response:
    response = RedirectResponse("/", 303)
    if user in USERS:
        response.set_cookie(USER_COOKIE, user, httponly=True, samesite="strict")
    return response


def _request_page(
    user: str,
    request_id: str,
    evidence: Evidence,
    packets: Packets,
    error: AsteriaError | None = None,
) -> Response:
    return render(
        "request.html",
        user,
        status_of(error) if error else 200,
        view=evidence.report(user, request_id),
        packet=packets.packet_for(user, request_id),
        reviewer=packets.role(user) is Role.REVIEWER,
        error=error_body(error) if error else None,
    )


@router.get("/requests/{request_id}")
def request_page(request_id: str, user: User, evidence: Evidence, packets: Packets) -> Response:
    return _request_page(user, request_id, evidence, packets)


@router.post("/requests/{request_id}/draft")
def draft(
    request_id: str,
    user: User,
    evidence: Evidence,
    packets: Packets,
    key: Annotated[str, Form(min_length=8, max_length=100)],
    expected_change: Annotated[int | None, Form()] = None,
) -> Response:
    try:
        done = packets.draft(user, request_id, key=key, expected_change=expected_change)
    except AsteriaError as error:
        return _request_page(user, request_id, evidence, packets, error)
    return RedirectResponse(f"/packets/{done.packet_id}", 303)


def _packet_page(
    user: str,
    packet_id: str,
    packets: Packets,
    revision: int | None = None,
    error: AsteriaError | None = None,
    typed: str | None = None,
) -> Response:
    packet = packets.packet(user, packet_id, revision)
    reviewer = packets.role(user) is Role.REVIEWER
    return render(
        "packet.html",
        user,
        status_of(error) if error else 200,
        packet=packet,
        error=error_body(error) if error else None,
        typed=typed,
        reviewer=reviewer,
        own_work=reviewer and packets.submitted(user, packet_id),
    )


def _act(
    user: str,
    packet_id: str,
    packets: Packets,
    action: Callable[[], object],
    typed: str | None = None,
) -> Response:
    """After success, load the page again. After a failure, keep what the person typed."""
    try:
        action()
    except AsteriaError as error:
        return _packet_page(user, packet_id, packets, error=error, typed=typed)
    return RedirectResponse(f"/packets/{packet_id}", 303)


@router.get("/packets/{packet_id}")
def packet_page(
    packet_id: str, user: User, packets: Packets, revision: int | None = None
) -> Response:
    return _packet_page(user, packet_id, packets, revision)


@router.get("/packets/{packet_id}/history")
def history_page(packet_id: str, user: User, packets: Packets) -> Response:
    return render("history.html", user, history=packets.history(user, packet_id))


@router.post("/packets/{packet_id}/note")
def note(
    packet_id: str,
    user: User,
    packets: Packets,
    expected_change: Annotated[int, Form()],
    analyst_note: Annotated[str, Form()] = "",
) -> Response:
    return _act(
        user,
        packet_id,
        packets,
        lambda: packets.save_note(
            user, packet_id, expected_change=expected_change, note=analyst_note
        ),
        analyst_note,
    )


@router.post("/packets/{packet_id}/records")
def records(
    packet_id: str,
    user: User,
    packets: Packets,
    key: Annotated[str, Form(min_length=8, max_length=100)],
    expected_change: Annotated[int, Form()],
    document_id: Annotated[str, Form(max_length=100)],
    version: Annotated[int, Form()],
    use: Annotated[Literal["yes", "no"], Form()],
    reason: Annotated[str, Form()] = "",
) -> Response:
    """Leave out one record, or use it again. Both prepare a new draft."""

    def change() -> None:
        packet = packets.packet(user, packet_id)
        chosen = [
            LeaveOut(e.document_id, e.version, e.reason)
            for e in packet.snapshot.exclusions
            if e.excluded_by != RULE and (e.document_id, e.version) != (document_id, version)
        ]
        if use == "no":
            chosen.append(LeaveOut(document_id, version, reason))
        packets.draft(
            user,
            packet.request_id,
            key=key,
            expected_change=expected_change,
            leave_out=chosen,
        )

    return _act(user, packet_id, packets, change)


@router.post("/packets/{packet_id}/submit")
def submit(
    packet_id: str,
    user: User,
    packets: Packets,
    key: Annotated[str, Form(min_length=8, max_length=100)],
    expected_change: Annotated[int, Form()],
    gap: Annotated[list[str] | None, Form()] = None,
) -> Response:
    return _act(
        user,
        packet_id,
        packets,
        lambda: packets.submit(
            user,
            packet_id,
            key=key,
            expected_change=expected_change,
            acknowledged_gaps=gap or [],
        ),
    )


@router.post("/packets/{packet_id}/review")
def review(
    packet_id: str,
    user: User,
    packets: Packets,
    key: Annotated[str, Form(min_length=8, max_length=100)],
    revision: Annotated[int, Form()],
    outcome: Annotated[Literal["REVIEWED", "RETURNED"], Form()],
    reason: Annotated[str, Form()] = "",
) -> Response:
    return _act(
        user,
        packet_id,
        packets,
        lambda: packets.review(
            user, packet_id, key=key, revision=revision, outcome=outcome, reason=reason
        ),
        reason,
    )


# Follow-ups. Recording one adds a row to a local table and sends nothing.


def _follow_ups_page(
    user: str,
    request_id: str,
    follow_ups: FollowUps,
    packets: Packets,
    error: AsteriaError | None = None,
) -> Response:
    return render(
        "follow_ups.html",
        user,
        status_of(error) if error else 200,
        page=follow_ups.for_request(user, request_id),
        reviewer=packets.role(user) is Role.REVIEWER,
        error=error_body(error) if error else None,
    )


@router.get("/queue")
def queue_page(user: User, follow_ups: FollowUps) -> Response:
    return render("queue.html", user, queue=follow_ups.queue(user))


@router.get("/requests/{request_id}/follow-ups")
def follow_ups_page(
    request_id: str, user: User, follow_ups: FollowUps, packets: Packets
) -> Response:
    return _follow_ups_page(user, request_id, follow_ups, packets)


@router.post("/requests/{request_id}/follow-ups")
def propose(
    request_id: str,
    user: User,
    follow_ups: FollowUps,
    packets: Packets,
    key: Annotated[str, Form(min_length=8, max_length=100)],
    gap_id: Annotated[str, Form(max_length=100)],
) -> Response:
    try:
        done = follow_ups.propose(user, request_id, key=key, gap_id=gap_id)
    except AsteriaError as error:
        return _follow_ups_page(user, request_id, follow_ups, packets, error)
    return RedirectResponse(f"/follow-ups/{done.follow_up_id}", 303)


def _follow_up_page(
    user: str,
    follow_up_id: str,
    follow_ups: FollowUps,
    packets: Packets,
    error: AsteriaError | None = None,
    typed: str | None = None,
) -> Response:
    return render(
        "follow_up.html",
        user,
        status_of(error) if error else 200,
        item=follow_ups.one(user, follow_up_id),
        reviewer=packets.role(user) is Role.REVIEWER,
        typed=typed,
        error=error_body(error) if error else None,
    )


@router.get("/follow-ups/{follow_up_id}")
def follow_up_page(
    follow_up_id: str, user: User, follow_ups: FollowUps, packets: Packets
) -> Response:
    return _follow_up_page(user, follow_up_id, follow_ups, packets)


@router.post("/follow-ups/{follow_up_id}/text")
def change_text(
    follow_up_id: str,
    user: User,
    follow_ups: FollowUps,
    packets: Packets,
    expected_change: Annotated[int, Form()],
    body: Annotated[str, Form()] = "",
) -> Response:
    try:
        follow_ups.edit(user, follow_up_id, expected_change=expected_change, body=body)
    except AsteriaError as error:
        return _follow_up_page(user, follow_up_id, follow_ups, packets, error, body)
    return RedirectResponse(f"/follow-ups/{follow_up_id}", 303)


@router.post("/follow-ups/{follow_up_id}/approve")
def approve(
    follow_up_id: str,
    user: User,
    follow_ups: FollowUps,
    packets: Packets,
    key: Annotated[str, Form(min_length=8, max_length=100)],
    version: Annotated[int, Form()],
    digest: Annotated[str, Form(max_length=100)],
) -> Response:
    try:
        follow_ups.approve(user, follow_up_id, key=key, version=version, digest=digest)
    except AsteriaError as error:
        return _follow_up_page(user, follow_up_id, follow_ups, packets, error)
    return RedirectResponse(f"/follow-ups/{follow_up_id}", 303)


@router.post("/follow-ups/{follow_up_id}/record")
def record(
    follow_up_id: str,
    user: User,
    follow_ups: FollowUps,
    packets: Packets,
    key: Annotated[str, Form(min_length=8, max_length=100)],
    version: Annotated[int, Form()],
) -> Response:
    try:
        follow_ups.enqueue(user, follow_up_id, key=key, version=version)
    except AsteriaError as error:
        return _follow_up_page(user, follow_up_id, follow_ups, packets, error)
    return RedirectResponse(f"/follow-ups/{follow_up_id}", 303)


@router.post("/follow-ups/{follow_up_id}/cancel")
def cancel(
    follow_up_id: str,
    user: User,
    follow_ups: FollowUps,
    packets: Packets,
    key: Annotated[str, Form(min_length=8, max_length=100)],
    expected_change: Annotated[int, Form()],
) -> Response:
    try:
        follow_ups.cancel(user, follow_up_id, key=key, expected_change=expected_change)
    except AsteriaError as error:
        return _follow_up_page(user, follow_up_id, follow_ups, packets, error)
    return RedirectResponse(f"/follow-ups/{follow_up_id}", 303)
