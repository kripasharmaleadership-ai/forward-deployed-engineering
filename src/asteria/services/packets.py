"""The packet workflow: draft, submit, review, correct. The rules live here, not in the web page.

Every change locks the request row first, so two changes to one packet cannot run together.
"""

import uuid
from collections.abc import Callable, Collection
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel
from sqlalchemy import Engine, func, select, update
from sqlalchemy.orm import Session

from asteria.adapters.provider import DraftProvider
from asteria.deadline import DeadlinePassed, within
from asteria.domain.draft import check_claims, check_draft, context_for
from asteria.domain.evidence import EXCLUDED_BY_HAND, GapKind
from asteria.domain.models import DocumentType, Role
from asteria.domain.packet import (
    RULE,
    Claim,
    Completeness,
    Exclusion,
    Lifecycle,
    PacketGap,
    Snapshot,
    take_snapshot,
)
from asteria.errors import (
    AsteriaError,
    ContentWithheldError,
    EvidenceChangedError,
    ForbiddenActionError,
    GapsNotAcknowledgedError,
    InputError,
    InvalidStateError,
    NotEvidenceError,
    NotFoundError,
    OutputValidationError,
    ProviderUnavailableError,
    RevisionConflictError,
    SourceNotCheckedError,
)
from asteria.services.actions import audit, clean_text, now, remember, repeated, require
from asteria.services.evidence import Access, EvidenceService
from asteria.storage.tables import (
    AuditEventRow,
    GenerationAttemptRow,
    PacketRevisionRow,
    PacketRow,
    RequestRow,
    ReviewRow,
)
from asteria.telemetry import step

MAX_TEXT = 2000
DRAFT_LIMIT = 5.0  # seconds. Chosen for practice. A live model needs its own value.
WITHHELD = "The details are no longer available to you."


@dataclass(frozen=True)
class LeaveOut:
    """An analyst's choice not to use one record."""

    document_id: str
    version: int
    reason: str

    @property
    def label(self) -> str:
        return f"{self.document_id} v{self.version}"


class Outcome(BaseModel):
    """What an action did. A repeated action returns the first outcome again."""

    packet_id: str
    request_id: str
    revision: int
    change: int
    lifecycle: Lifecycle
    completeness: Completeness
    attempt_id: str | None = None


class ReviewView(BaseModel):
    outcome: Literal["REVIEWED", "RETURNED"]
    reason: str
    reviewer_id: str
    created_at: datetime


class PacketView(BaseModel):
    packet_id: str
    request_id: str
    revision: int
    latest_revision: int
    change: int
    lifecycle: Lifecycle
    completeness: Completeness
    provider_mode: str
    snapshot: Snapshot
    claims: list[Claim]
    analyst_note: str
    note_by: str | None
    acknowledged_gaps: list[str]
    created_by: str
    created_at: datetime
    submitted_by: str | None
    submitted_at: datetime | None
    review: ReviewView | None
    newer_sources: list[str]
    evidence_changed: bool
    content_withheld: bool


class RevisionSummary(BaseModel):
    revision: int
    lifecycle: Lifecycle
    completeness: Completeness
    created_by: str
    created_at: datetime
    submitted_at: datetime | None
    review: ReviewView | None


class AuditView(BaseModel):
    event_type: str
    actor_id: str
    revision: int | None
    follow_up_id: str | None
    follow_up_version: int | None
    result: str
    created_at: datetime


class HistoryView(BaseModel):
    packet_id: str
    request_id: str
    revisions: list[RevisionSummary]
    events: list[AuditView]


class AttemptView(BaseModel):
    attempt_id: str
    request_id: str
    mode: str
    config_version: str
    status: Literal["PENDING", "SUCCEEDED", "FAILED"]
    failure_code: str | None
    started_at: datetime
    finished_at: datetime | None


class RequestItem(BaseModel):
    request_id: str
    received_at: datetime
    service_date: str | None
    service_date_status: str
    packet_id: str | None
    revision: int | None
    lifecycle: Lifecycle | None
    completeness: Completeness | None
    open_gaps: int | None
    updated_at: datetime | None


class RequestPage(BaseModel):
    items: list[RequestItem]
    next_after: str | None


class PacketService:
    def __init__(
        self,
        engine: Engine,
        evidence: EvidenceService,
        provider: DraftProvider,
        draft_limit: float = DRAFT_LIMIT,
    ) -> None:
        self._engine = engine
        self._evidence = evidence
        self._provider = provider
        self._draft_limit = draft_limit

    # Reading

    def role(self, principal_id: str) -> Role:
        """For choosing which buttons to show. Every action checks the role again."""
        with Session(self._engine) as session:
            return self._evidence.principal(session, principal_id).role

    def requests(self, principal_id: str, *, after: str = "", limit: int = 20) -> RequestPage:
        with Session(self._engine) as session:
            principal = self._evidence.principal(session, principal_id)
            rows = session.scalars(
                select(RequestRow)
                .where(RequestRow.team_id.in_(principal.teams), RequestRow.request_id > after)
                .order_by(RequestRow.request_id)
                .limit(limit + 1)
            ).all()
            items = [self._request_item(session, principal.role, row) for row in rows[:limit]]
            return RequestPage(
                items=items, next_after=items[-1].request_id if len(rows) > limit else None
            )

    def packet_for(self, principal_id: str, request_id: str) -> PacketView | None:
        """The packet for a request, or None if there is nothing this person may open yet."""
        with Session(self._engine) as session:
            access = self._evidence.authorise(session, principal_id, request_id)
            packet = _packet(session, request_id)
            row = _latest(session, packet, access.role) if packet else None
            return self._packet_view(session, access, packet, row) if packet and row else None

    def packet(self, principal_id: str, packet_id: str, revision: int | None = None) -> PacketView:
        with Session(self._engine) as session:
            access, packet = self._open(session, principal_id, packet_id)
            if revision is None:
                row = _latest(session, packet, access.role)
            else:
                row = session.get(PacketRevisionRow, (packet_id, revision))
            if row is None or not _may_see(access.role, row):
                raise NotFoundError("This packet was not found.")
            return self._packet_view(session, access, packet, row)

    def history(self, principal_id: str, packet_id: str) -> HistoryView:
        with Session(self._engine) as session:
            access, packet = self._open(session, principal_id, packet_id)
            rows = [r for r in _revisions(session, packet_id) if _may_see(access.role, r)]
            if not rows:
                raise NotFoundError("This packet was not found.")
            seen = {r.revision for r in rows}
            events = session.scalars(
                select(AuditEventRow)
                .where(AuditEventRow.request_id == packet.request_id)
                .order_by(AuditEventRow.event_id)
            )
            return HistoryView(
                packet_id=packet_id,
                request_id=packet.request_id,
                revisions=[
                    RevisionSummary(
                        revision=r.revision,
                        lifecycle=Lifecycle(r.lifecycle),
                        completeness=Completeness(r.completeness),
                        created_by=r.created_by,
                        created_at=r.created_at,
                        submitted_at=r.submitted_at,
                        review=_review(session, r),
                    )
                    for r in rows
                ],
                events=[
                    AuditView(
                        event_type=e.event_type,
                        actor_id=e.actor_id,
                        revision=e.revision,
                        follow_up_id=e.follow_up_id,
                        follow_up_version=e.follow_up_version,
                        result=e.result,
                        created_at=e.created_at,
                    )
                    for e in events
                    if access.role is Role.ANALYST
                    or e.revision in seen
                    or e.event_type.startswith("FOLLOW_UP")
                ],
            )

    def attempt(self, principal_id: str, attempt_id: str) -> AttemptView:
        with Session(self._engine) as session:
            row = session.get(GenerationAttemptRow, attempt_id)
            if row is None:
                raise NotFoundError("This attempt was not found.")
            try:
                access = self._evidence.authorise(session, principal_id, row.request_id)
            except NotFoundError:
                raise NotFoundError("This attempt was not found.") from None
            if access.role is not Role.ANALYST:
                raise NotFoundError("This attempt was not found.")
            return AttemptView.model_validate(row, from_attributes=True)

    def export(self, principal_id: str, packet_id: str, revision: int | None = None) -> PacketView:
        """The same checks as `packet`, and a record that someone took a copy."""
        view = self.packet(principal_id, packet_id, revision)
        with Session(self._engine) as session, session.begin():
            access, _ = self._open(session, principal_id, packet_id)
            audit(session, access, "EXPORTED", view.revision)
        return view

    # Changing

    def draft(
        self,
        principal_id: str,
        request_id: str,
        *,
        key: str,
        expected_change: int | None = None,
        leave_out: list[LeaveOut] | None = None,
    ) -> Outcome:
        """Prepare a draft. After a return, this starts the next revision.

        `leave_out` replaces the list of records left out by hand. None keeps the current list.
        """
        payload = {
            "expected_change": expected_change,
            "leave_out": None if leave_out is None else [vars(i) for i in leave_out],
        }
        with Session(self._engine) as session, session.begin():
            access = self._evidence.authorise(session, principal_id, request_id, lock=True)
            require(access, Role.ANALYST)
            if done := repeated(session, access, "draft", request_id, key, payload, Outcome):
                return done
            packet, current = _for_drafting(session, request_id, expected_change)
            snapshot = self._snapshot(session, access, current, leave_out)
            attempt = GenerationAttemptRow(
                attempt_id=uuid.uuid4().hex,
                request_id=request_id,
                started_by=principal_id,
                mode=self._provider.mode,
                config_version=self._provider.config_version,
                status="PENDING",
                failure_code=None,
                started_at=now(),
                finished_at=None,
            )
            session.add(attempt)
            attempt_id = attempt.attempt_id

        # No lock is held while the provider works.
        try:
            claims = check_draft(self._generate(snapshot), snapshot)
            with step("draft.save"), Session(self._engine) as session, session.begin():
                access = self._evidence.authorise(session, principal_id, request_id, lock=True)
                require(access, Role.ANALYST)
                done = repeated(session, access, "draft", request_id, key, payload, Outcome)
                if done:
                    _finish(session, attempt_id, "REPEATED_REQUEST")
                    return done
                packet, current = _for_drafting(session, request_id, expected_change)
                outcome = self._save_draft(session, access, packet, current, snapshot, claims)
                outcome.attempt_id = attempt_id
                _finish(session, attempt_id, None)
                audit(session, access, "DRAFT_PREPARED", outcome.revision)
                remember(session, access, "draft", request_id, key, payload, outcome)
                return outcome
        except Exception as error:
            code = error.code if isinstance(error, AsteriaError) else "INTERNAL"
            if isinstance(error, OutputValidationError):
                code = error.reason
            with Session(self._engine) as session, session.begin():
                _finish(session, attempt_id, code)
                access = replace(access, request=session.get_one(RequestRow, request_id))
                audit(session, access, "DRAFT_PREPARED", None, result="FAILED")
            raise

    def _generate(self, snapshot: Snapshot) -> str:
        """Ask once. If the answer is late, it is thrown away and nothing is saved."""
        with step("draft.generate", provider_mode=self._provider.mode):
            try:
                return within(
                    self._draft_limit, lambda: self._provider.generate(context_for(snapshot))
                )
            except DeadlinePassed:
                raise ProviderUnavailableError("The draft took too long, so it was stopped.") from (
                    None
                )

    def save_note(
        self, principal_id: str, packet_id: str, *, expected_change: int, note: str
    ) -> Outcome:
        """Save the analyst's own words. They stay separate from the source-backed statements."""
        text = clean_text(note, "note", MAX_TEXT)
        with Session(self._engine) as session, session.begin():
            access, packet = self._open(session, principal_id, packet_id, lock=True)
            require(access, Role.ANALYST)
            row = _draft_row(session, packet, expected_change)
            row.analyst_note = text
            row.note_by = principal_id if text else None
            packet.change += 1
            audit(session, access, "NOTE_SAVED", row.revision)
            return _outcome(packet, row)

    def submit(
        self,
        principal_id: str,
        packet_id: str,
        *,
        key: str,
        expected_change: int,
        acknowledged_gaps: list[str],
    ) -> Outcome:
        payload = {
            "expected_change": expected_change,
            "acknowledged_gaps": sorted(set(acknowledged_gaps)),
        }

        def act(session: Session, access: Access, packet: PacketRow) -> Outcome:
            row = _draft_row(session, packet, expected_change)
            saved = Snapshot.model_validate(row.snapshot)
            current = self._snapshot(session, access, row, None)
            if any(g.kind is GapKind.NOT_CHECKED for g in current.gaps):
                raise SourceNotCheckedError(
                    "We could not check the document service, so we do not know what is missing."
                )
            if current.fingerprint() != saved.fingerprint():
                raise EvidenceChangedError("The evidence changed after this draft was prepared.")
            check_claims(tuple(Claim.model_validate(c) for c in row.claims), saved)
            if set(acknowledged_gaps) != {g.gap_id for g in saved.gaps}:
                raise GapsNotAcknowledgedError(
                    "This packet has gaps that nobody has confirmed."
                    if saved.gaps
                    else "The confirmed gaps do not match this packet."
                )
            row.lifecycle = Lifecycle.SUBMITTED
            row.acknowledged_gaps = [g.gap_id for g in saved.gaps]
            row.submitted_by = principal_id
            row.submitted_at = now()
            packet.change += 1
            audit(session, access, "SUBMITTED", row.revision)
            return _outcome(packet, row)

        return self._once(principal_id, packet_id, Role.ANALYST, "submit", key, payload, act)

    def review(
        self,
        principal_id: str,
        packet_id: str,
        *,
        key: str,
        revision: int,
        outcome: Literal["REVIEWED", "RETURNED"],
        reason: str = "",
    ) -> Outcome:
        """Finish checking one exact revision. This never approves a claim or closes a request."""
        text = clean_text(reason, "reason", MAX_TEXT)
        payload = {"revision": revision, "outcome": outcome, "reason": text}

        def act(session: Session, access: Access, packet: PacketRow) -> Outcome:
            if outcome == "RETURNED" and not text:
                raise InputError("Write a reason so the analyst knows what to correct.")
            row = session.get_one(PacketRevisionRow, (packet_id, packet.revision))
            if row.revision != revision or row.lifecycle != Lifecycle.SUBMITTED:
                raise InvalidStateError("This revision is not waiting for a review.")
            if _submitted_any(session, packet_id, principal_id):
                raise ForbiddenActionError(
                    "You submitted this packet, so someone else must review it.",
                    "Ask another reviewer in your team to review it.",
                )
            view = self._packet_view(session, access, packet, row)
            if outcome == "REVIEWED" and view.content_withheld:
                raise ContentWithheldError("You can no longer see everything in this packet.")
            session.add(
                ReviewRow(
                    packet_id=packet_id,
                    revision=revision,
                    reviewer_id=principal_id,
                    outcome=outcome,
                    reason=text,
                    created_at=now(),
                )
            )
            row.lifecycle = Lifecycle(outcome)
            packet.change += 1
            audit(session, access, outcome, revision)
            return _outcome(packet, row)

        return self._once(principal_id, packet_id, Role.REVIEWER, "review", key, payload, act)

    def submitted(self, principal_id: str, packet_id: str) -> bool:
        """Did this person submit any revision? If so, they may not review the packet."""
        with Session(self._engine) as session:
            self._open(session, principal_id, packet_id)
            return _submitted_any(session, packet_id, principal_id)

    def interrupt_unfinished(self) -> int:
        """At start-up, close attempts that were cut off. Nothing will finish them now."""
        with Session(self._engine) as session, session.begin():
            closed = session.scalars(
                update(GenerationAttemptRow)
                .where(GenerationAttemptRow.status == "PENDING")
                .values(status="FAILED", failure_code="INTERRUPTED", finished_at=now())
                .returning(GenerationAttemptRow.attempt_id)
            )
            return len(closed.all())

    # Shared steps

    def evidence_now(self, session: Session, access: Access) -> Snapshot:
        """Today's evidence, without the records that the analyst left out by hand."""
        packet = _packet(session, access.request.request_id)
        current = (
            session.get_one(PacketRevisionRow, (packet.packet_id, packet.revision))
            if packet
            else None
        )
        return self._snapshot(session, access, current, None)

    def _once(
        self,
        principal_id: str,
        packet_id: str,
        role: Role,
        action: str,
        key: str,
        payload: dict[str, Any],
        act: Callable[[Session, Access, PacketRow], Outcome],
    ) -> Outcome:
        """Do an action and remember its key in one transaction, so neither is saved alone."""
        with Session(self._engine) as session, session.begin():
            access, packet = self._open(session, principal_id, packet_id, lock=True)
            require(access, role)
            if done := repeated(session, access, action, packet_id, key, payload, Outcome):
                return done
            outcome = act(session, access, packet)
            remember(session, access, action, packet_id, key, payload, outcome)
            return outcome

    def _open(
        self, session: Session, principal_id: str, packet_id: str, *, lock: bool = False
    ) -> tuple[Access, PacketRow]:
        request_id = session.scalar(
            select(PacketRow.request_id).where(PacketRow.packet_id == packet_id)
        )
        try:
            if request_id is None:
                raise NotFoundError("")
            access = self._evidence.authorise(session, principal_id, request_id, lock=lock)
        except NotFoundError:
            raise NotFoundError("This packet was not found.") from None
        # Read the packet only after the lock, so that its numbers are current.
        return access, session.get_one(PacketRow, packet_id)

    def _snapshot(
        self,
        session: Session,
        access: Access,
        current: PacketRevisionRow | None,
        leave_out: list[LeaveOut] | None,
    ) -> Snapshot:
        """Copy the evidence that the request's own team may see, whoever is asking."""
        moment = now()
        teams = [access.request.team_id]
        kept = {}
        if current:
            saved = Snapshot.model_validate(current.snapshot)
            kept = {e.label: e for e in saved.exclusions if e.excluded_by != RULE}
        by_hand = kept if leave_out is None else {}
        for item in leave_out or []:
            reason = clean_text(item.reason, "reason", MAX_TEXT)
            if not reason:
                raise InputError("Write a reason for leaving out this record.")
            old = kept.get(item.label)
            by_hand[item.label] = (
                old
                if old and old.reason == reason
                else Exclusion(
                    document_id=item.document_id,
                    version=item.version,
                    reason_code=EXCLUDED_BY_HAND,
                    reason=reason,
                    excluded_by=access.principal_id,
                    excluded_at=moment,
                )
            )
        if leave_out:
            before = self._evidence.view(session, teams, access.request).report
            allowed = {d.label for d in before.used if d.document_type is not DocumentType.POLICY}
            if not by_hand.keys() <= allowed:
                raise NotEvidenceError(
                    "Only a record that is used for this request can be left out by hand."
                )
        view = self._evidence.view(
            session, teams, access.request, {k: e.reason for k, e in by_hand.items()}
        )
        return take_snapshot(
            view.report,
            source_checked=view.source_checked,
            source_checked_at=view.last_success_at,
            by_hand=by_hand,
            now=moment,
        )

    def _save_draft(
        self,
        session: Session,
        access: Access,
        packet: PacketRow | None,
        current: PacketRevisionRow | None,
        snapshot: Snapshot,
        claims: tuple[Claim, ...],
    ) -> Outcome:
        if packet is None:
            packet = PacketRow(
                packet_id=uuid.uuid4().hex,
                request_id=access.request.request_id,
                revision=1,
                change=0,
            )
            session.add(packet)
            session.flush()
        elif current and current.lifecycle == Lifecycle.RETURNED:
            packet.revision += 1
        content = {
            "completeness": snapshot.completeness,
            "provider_mode": self._provider.mode,
            "snapshot": snapshot.model_dump(mode="json"),
            "claims": [c.model_dump(mode="json") for c in claims],
        }
        if current and current.lifecycle == Lifecycle.DRAFT:
            row = current
            for name, value in content.items():
                setattr(row, name, value)
        else:
            # The analyst's note moves to the new revision. The returned one keeps its own copy.
            row = PacketRevisionRow(
                packet_id=packet.packet_id,
                revision=packet.revision,
                lifecycle=Lifecycle.DRAFT,
                analyst_note=current.analyst_note if current else "",
                note_by=current.note_by if current else None,
                acknowledged_gaps=[],
                created_by=access.principal_id,
                created_at=now(),
                submitted_by=None,
                submitted_at=None,
                **content,
            )
            session.add(row)
        packet.change += 1
        return _outcome(packet, row)

    def _packet_view(
        self, session: Session, access: Access, packet: PacketRow, row: PacketRevisionRow
    ) -> PacketView:
        saved = Snapshot.model_validate(row.snapshot)
        claims = [Claim.model_validate(c) for c in row.claims]
        # The newest version of a document decides who may see it, also inside an old packet.
        newest = {
            d.document_id: d.version
            for d in session.scalars(self._evidence.newest([access.request.team_id]))
        }
        shown, claims, withheld = _withhold(saved, claims, newest.keys())
        changed = False
        if row.lifecycle == Lifecycle.DRAFT:
            changed = (
                self._snapshot(session, access, row, None).fingerprint() != saved.fingerprint()
            )
        return PacketView(
            packet_id=packet.packet_id,
            request_id=packet.request_id,
            revision=row.revision,
            latest_revision=packet.revision
            if access.role is Role.ANALYST
            else max(r.revision for r in _revisions(session, packet.packet_id) if _submitted(r)),
            change=packet.change,
            lifecycle=Lifecycle(row.lifecycle),
            completeness=Completeness(row.completeness),
            provider_mode=row.provider_mode,
            snapshot=shown,
            claims=claims,
            analyst_note=row.analyst_note,
            note_by=row.note_by,
            acknowledged_gaps=row.acknowledged_gaps,
            created_by=row.created_by,
            created_at=row.created_at,
            submitted_by=row.submitted_by,
            submitted_at=row.submitted_at,
            review=_review(session, row),
            newer_sources=[
                f"{s.document_id} v{newest[s.document_id]}"
                for s in shown.sources
                if s.document_type is not DocumentType.POLICY and newest[s.document_id] > s.version
            ],
            evidence_changed=changed,
            content_withheld=withheld,
        )

    def _request_item(self, session: Session, role: Role, row: RequestRow) -> RequestItem:
        packet = _packet(session, row.request_id)
        latest = _latest(session, packet, role) if packet else None
        updated = None
        if latest:
            updated = session.scalar(
                select(func.max(AuditEventRow.created_at)).where(
                    AuditEventRow.request_id == row.request_id,
                    AuditEventRow.revision == latest.revision,
                    AuditEventRow.event_type != "EXPORTED",
                )
            )
        return RequestItem(
            request_id=row.request_id,
            received_at=row.received_at,
            service_date=row.service_date.isoformat() if row.service_date else None,
            service_date_status=row.service_date_status,
            packet_id=latest.packet_id if latest else None,
            revision=latest.revision if latest else None,
            lifecycle=Lifecycle(latest.lifecycle) if latest else None,
            completeness=Completeness(latest.completeness) if latest else None,
            open_gaps=len(latest.snapshot["gaps"]) if latest else None,
            updated_at=updated,
        )


def _withhold(
    saved: Snapshot, claims: list[Claim], visible: Collection[str]
) -> tuple[Snapshot, list[Claim], bool]:
    """Take out records that this team may no longer see, and say that something was taken out."""
    hidden = {s.label for s in saved.sources if s.document_id not in visible}
    hidden |= {e.label for e in saved.exclusions if e.document_id not in visible}
    if not hidden:
        return saved, claims, False
    gaps = tuple(
        PacketGap(**{**g.model_dump(), "next_action": WITHHELD})
        if any(label in g.next_action for label in hidden)
        else g
        for g in saved.gaps
    )
    shown = saved.model_copy(
        update={
            "sources": tuple(s for s in saved.sources if s.label not in hidden),
            "exclusions": tuple(e for e in saved.exclusions if e.label not in hidden),
            "gaps": gaps,
        }
    )
    kept = [c for c in claims if not any(q.label in hidden for q in c.citations)]
    return shown, kept, True


def _packet(session: Session, request_id: str) -> PacketRow | None:
    return session.scalar(select(PacketRow).where(PacketRow.request_id == request_id))


def _revisions(session: Session, packet_id: str) -> list[PacketRevisionRow]:
    query = select(PacketRevisionRow).where(PacketRevisionRow.packet_id == packet_id)
    return list(session.scalars(query.order_by(PacketRevisionRow.revision)))


def _submitted_any(session: Session, packet_id: str, principal_id: str) -> bool:
    return any(r.submitted_by == principal_id for r in _revisions(session, packet_id))


def _submitted(row: PacketRevisionRow) -> bool:
    return row.lifecycle != Lifecycle.DRAFT


def _may_see(role: Role, row: PacketRevisionRow) -> bool:
    """A reviewer sees what was submitted, not work in progress."""
    return role is Role.ANALYST or _submitted(row)


def _latest(session: Session, packet: PacketRow, role: Role) -> PacketRevisionRow | None:
    rows = [r for r in _revisions(session, packet.packet_id) if _may_see(role, r)]
    return rows[-1] if rows else None


def _for_drafting(
    session: Session, request_id: str, expected_change: int | None
) -> tuple[PacketRow | None, PacketRevisionRow | None]:
    packet = _packet(session, request_id)
    if (packet.change if packet else None) != expected_change:
        raise RevisionConflictError
    if packet is None:
        return None, None
    current = session.get_one(PacketRevisionRow, (packet.packet_id, packet.revision))
    if current.lifecycle == Lifecycle.REVIEWED:
        raise InvalidStateError(
            "The review of this packet is finished, so it cannot be drafted again.",
            "The reviewed packet stays as it is. If new evidence arrived, tell your team lead. "
            "This version cannot start a new review.",
        )
    if current.lifecycle not in (Lifecycle.DRAFT, Lifecycle.RETURNED):
        raise InvalidStateError("This packet was already submitted, so it cannot be drafted again.")
    return packet, current


def _draft_row(session: Session, packet: PacketRow, expected_change: int) -> PacketRevisionRow:
    if packet.change != expected_change:
        raise RevisionConflictError
    row = session.get_one(PacketRevisionRow, (packet.packet_id, packet.revision))
    if row.lifecycle != Lifecycle.DRAFT:
        raise InvalidStateError("Only a draft can be changed or submitted.")
    return row


def _outcome(packet: PacketRow, row: PacketRevisionRow) -> Outcome:
    return Outcome(
        packet_id=packet.packet_id,
        request_id=packet.request_id,
        revision=row.revision,
        change=packet.change,
        lifecycle=Lifecycle(row.lifecycle),
        completeness=Completeness(row.completeness),
    )


def _review(session: Session, row: PacketRevisionRow) -> ReviewView | None:
    review = session.get(ReviewRow, (row.packet_id, row.revision))
    return ReviewView.model_validate(review, from_attributes=True) if review else None


def _finish(session: Session, attempt_id: str, failure_code: str | None) -> None:
    attempt = session.get_one(GenerationAttemptRow, attempt_id)
    attempt.status = "FAILED" if failure_code else "SUCCEEDED"
    attempt.failure_code = failure_code
    attempt.finished_at = now()
