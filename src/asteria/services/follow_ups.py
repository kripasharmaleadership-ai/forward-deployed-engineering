"""Propose a follow-up, approve its exact text, and record it in a local queue.

This is a simulation. Nothing in this module, or anywhere in this project, sends a message.
Approving and recording are separate steps, and recording checks everything again.
"""

import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from pydantic import BaseModel
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from asteria.domain.evidence import GapKind
from asteria.domain.follow_up import (
    MAX_BODY,
    MAX_VERSIONS,
    TARGETS,
    VALID_FOR,
    FollowUpState,
    follow_up_text,
    proposal_digest,
)
from asteria.domain.models import Role
from asteria.domain.packet import PacketGap
from asteria.errors import (
    ApprovalError,
    DuplicateFollowUpError,
    EvidenceChangedError,
    GapClosedError,
    InputError,
    InvalidStateError,
    LimitReachedError,
    NotFoundError,
    ProposalExpiredError,
    RevisionConflictError,
    SourceNotCheckedError,
)
from asteria.services.actions import audit, clean_text, now, remember, repeated, require
from asteria.services.evidence import Access, EvidenceService
from asteria.services.packets import WITHHELD, PacketService
from asteria.storage.tables import (
    FollowUpApprovalRow,
    FollowUpRow,
    FollowUpVersionRow,
    QueueItemRow,
    RequestRow,
    SourceVersionRow,
)

SIMULATED = "Simulated — nothing sent"
# What to do next. The usual advice for these errors is about packets.
SAVE_AGAIN = "Read the request again. Then save the text and approve it, or cancel the follow-up."
RELOAD = "Reload the follow-up to see its current state."


class FollowUpOutcome(BaseModel):
    follow_up_id: str
    request_id: str
    version: int
    change: int
    state: FollowUpState
    queue_item_id: str | None = None
    delivery: str = SIMULATED


class FollowUpView(BaseModel):
    follow_up_id: str
    request_id: str
    gap_item: str
    target: str
    state: FollowUpState
    version: int
    change: int
    body: str
    digest: str
    created_by: str
    updated_by: str
    expires_at: datetime
    approved_by: str | None
    approved_at: datetime | None
    queue_item_id: str | None
    recorded_by: str | None
    recorded_at: datetime | None
    gap_still_open: bool
    evidence_changed: bool
    delivery: str = SIMULATED


class GapView(BaseModel):
    gap_id: str
    kind: str
    item: str
    owner: str
    next_action: str
    outstanding: str | None  # the follow-up that already covers this gap
    can_propose: bool


class FollowUpPage(BaseModel):
    request_id: str
    gaps: list[GapView]
    follow_ups: list[FollowUpView]


class Queue(BaseModel):
    delivery: str = SIMULATED
    items: list[FollowUpView]


@dataclass(frozen=True)
class _Evidence:
    fingerprint: str
    gaps: dict[str, PacketGap]


class FollowUpService:
    def __init__(
        self,
        engine: Engine,
        evidence: EvidenceService,
        packets: PacketService,
        clock: Callable[[], datetime] = now,
    ) -> None:
        self._engine = engine
        self._evidence = evidence
        self._packets = packets
        self._clock = clock

    # Reading

    def for_request(self, principal_id: str, request_id: str) -> FollowUpPage:
        with Session(self._engine) as session:
            access = self._evidence.authorise(session, principal_id, request_id)
            current = self._current(session, access)
            gaps = []
            for gap in current.gaps.values():
                open_one = self._outstanding(session, request_id, gap.item)
                gaps.append(
                    GapView(
                        gap_id=gap.gap_id,
                        kind=gap.kind.value,
                        item=gap.item,
                        owner=gap.owner,
                        next_action=gap.next_action,
                        outstanding=open_one.follow_up_id if open_one else None,
                        can_propose=open_one is None and gap.owner in TARGETS,
                    )
                )
            rows = session.scalars(
                select(FollowUpRow)
                .where(FollowUpRow.request_id == request_id)
                .order_by(FollowUpRow.created_at.desc())
            )
            return FollowUpPage(
                request_id=request_id,
                gaps=gaps,
                follow_ups=[self._view(session, access, row, current) for row in rows],
            )

    def one(self, principal_id: str, follow_up_id: str) -> FollowUpView:
        with Session(self._engine) as session:
            access, row = self._open(session, principal_id, follow_up_id)
            return self._view(session, access, row, self._current(session, access))

    def queue(self, principal_id: str) -> Queue:
        """Recorded items for the person's teams, so that colleagues see what is pending."""
        with Session(self._engine) as session:
            teams = self._evidence.principal(session, principal_id).teams
            rows = session.execute(
                select(FollowUpRow, RequestRow)
                .join(RequestRow, RequestRow.request_id == FollowUpRow.request_id)
                .join(QueueItemRow, QueueItemRow.follow_up_id == FollowUpRow.follow_up_id)
                .where(RequestRow.team_id.in_(teams), QueueItemRow.cancelled_at.is_(None))
                .order_by(QueueItemRow.recorded_at)
            ).all()
            items = []
            for row, request in rows:
                access = self._evidence.authorise(session, principal_id, request.request_id)
                items.append(self._view(session, access, row, self._current(session, access)))
            return Queue(items=items)

    # Changing

    def propose(
        self, principal_id: str, request_id: str, *, key: str, gap_id: str
    ) -> FollowUpOutcome:
        """Prepare one proposal for one gap. The gap decides who it is for."""
        payload = {"gap_id": gap_id}
        with Session(self._engine) as session, session.begin():
            access = self._evidence.authorise(session, principal_id, request_id, lock=True)
            require(access, Role.ANALYST)
            done = repeated(session, access, "propose", request_id, key, payload, FollowUpOutcome)
            if done:
                return done
            current = self._current(session, access)
            gap = self._gap(current, gap_id)
            self._refuse_duplicate(session, request_id, gap.item)
            row = FollowUpRow(
                follow_up_id=uuid.uuid4().hex,
                request_id=request_id,
                gap_item=gap.item,
                target=gap.owner,
                state=FollowUpState.PROPOSED,
                version=0,
                change=0,
                created_by=principal_id,
                created_at=self._clock(),
            )
            session.add(row)
            session.flush()
            self._add_version(session, access, row, gap, current, follow_up_text(request_id, gap))
            audit(session, access, "FOLLOW_UP_PROPOSED", follow_up=row)
            outcome = _outcome(row)
            remember(session, access, "propose", request_id, key, payload, outcome)
            return outcome

    def edit(
        self, principal_id: str, follow_up_id: str, *, expected_change: int, body: str
    ) -> FollowUpOutcome:
        """Save new wording as a new version. The old approval does not move to it.

        This also renews an expired proposal, against the evidence as it is now.
        """
        text = clean_text(body, "follow-up", MAX_BODY)
        if not text:
            raise InputError("Write what you want to ask.")
        with Session(self._engine) as session, session.begin():
            access, row = self._open(session, principal_id, follow_up_id, lock=True)
            require(access, Role.ANALYST)
            self._expect(row, expected_change)
            if row.state not in (FollowUpState.PROPOSED, FollowUpState.APPROVED):
                raise InvalidStateError("This follow-up can no longer be changed.", RELOAD)
            if row.version >= MAX_VERSIONS:
                raise LimitReachedError(
                    f"This proposal already has {MAX_VERSIONS} versions. The last one is saved."
                )
            current = self._current(session, access)
            gap = next((g for g in current.gaps.values() if g.item == row.gap_item), None)
            if gap is None:
                raise GapClosedError("This gap is closed, so the follow-up is not needed.")
            if gap.owner != row.target:
                raise EvidenceChangedError(
                    "Someone else must now answer this question.",
                    "Cancel this follow-up, and start a new one for the gap.",
                )
            self._refuse_unchecked(gap)
            self._refuse_duplicate(session, row.request_id, row.gap_item, besides=follow_up_id)
            self._add_version(session, access, row, gap, current, text)
            audit(session, access, "FOLLOW_UP_EDITED", follow_up=row)
            return _outcome(row)

    def approve(
        self, principal_id: str, follow_up_id: str, *, key: str, version: int, digest: str
    ) -> FollowUpOutcome:
        """Approve exactly what was shown. Nothing is recorded in the queue yet."""
        payload = {"version": version, "digest": digest}
        with Session(self._engine) as session, session.begin():
            access, row = self._open(session, principal_id, follow_up_id, lock=True)
            require(access, Role.ANALYST)
            done = repeated(session, access, "approve", follow_up_id, key, payload, FollowUpOutcome)
            if done:
                return done
            if row.state != FollowUpState.PROPOSED:
                raise InvalidStateError("Only a new proposal can be approved.", RELOAD)
            shown = self._version(session, row)
            if version != row.version or digest != shown.digest:
                raise ApprovalError("The text changed after you opened it. Nothing was approved.")
            self._recheck(session, access, row, shown)
            session.add(
                FollowUpApprovalRow(
                    follow_up_id=follow_up_id,
                    version=version,
                    digest=shown.digest,
                    approved_by=principal_id,
                    approved_at=self._clock(),
                )
            )
            row.state = FollowUpState.APPROVED
            row.change += 1
            audit(session, access, "FOLLOW_UP_APPROVED", follow_up=row)
            outcome = _outcome(row)
            remember(session, access, "approve", follow_up_id, key, payload, outcome)
            return outcome

    def enqueue(
        self, principal_id: str, follow_up_id: str, *, key: str, version: int
    ) -> FollowUpOutcome:
        """Record one approved item. The checks and the record are one transaction."""
        payload = {"version": version}
        with Session(self._engine) as session, session.begin():
            access, row = self._open(session, principal_id, follow_up_id, lock=True)
            require(access, Role.ANALYST)
            done = repeated(session, access, "enqueue", follow_up_id, key, payload, FollowUpOutcome)
            if done:
                return done
            if row.state == FollowUpState.ENQUEUED:
                raise InvalidStateError("This follow-up is already in the queue.", RELOAD)
            if row.state == FollowUpState.CANCELLED:
                raise InvalidStateError(
                    "This follow-up was cancelled, so nothing was recorded.",
                    "Start a new follow-up for the gap if the question is still needed.",
                )
            approval = session.get(FollowUpApprovalRow, (follow_up_id, row.version))
            if row.state != FollowUpState.APPROVED or approval is None or version != row.version:
                raise ApprovalError("This exact text has not been approved.")
            approved = self._version(session, row)
            if approval.digest != approved.digest or approved.digest != _digest(row, approved):
                raise ApprovalError("The approval does not match this text.")
            self._recheck(session, access, row, approved)
            self._recheck_approver(session, approval.approved_by, row.request_id)
            item = QueueItemRow(
                queue_item_id=uuid.uuid4().hex,
                follow_up_id=follow_up_id,
                version=version,
                request_id=row.request_id,
                gap_item=row.gap_item,
                recorded_by=principal_id,
                recorded_at=self._clock(),
            )
            session.add(item)
            row.state = FollowUpState.ENQUEUED
            row.change += 1
            audit(session, access, "FOLLOW_UP_RECORDED", follow_up=row)
            outcome = _outcome(row, item.queue_item_id)
            remember(session, access, "enqueue", follow_up_id, key, payload, outcome)
            return outcome

    def cancel(
        self, principal_id: str, follow_up_id: str, *, key: str, expected_change: int
    ) -> FollowUpOutcome:
        """Stop a follow-up. A recorded item stays in the history but leaves the queue."""
        payload = {"expected_change": expected_change}
        with Session(self._engine) as session, session.begin():
            access, row = self._open(session, principal_id, follow_up_id, lock=True)
            require(access, Role.ANALYST)
            done = repeated(session, access, "cancel", follow_up_id, key, payload, FollowUpOutcome)
            if done:
                return done
            self._expect(row, expected_change)
            if row.state == FollowUpState.CANCELLED:
                raise InvalidStateError("This follow-up was already cancelled.", RELOAD)
            item = _item(session, follow_up_id)
            if item:
                item.cancelled_by = principal_id
                item.cancelled_at = self._clock()
            row.state = FollowUpState.CANCELLED
            row.change += 1
            audit(session, access, "FOLLOW_UP_CANCELLED", follow_up=row)
            outcome = _outcome(row, item.queue_item_id if item else None)
            remember(session, access, "cancel", follow_up_id, key, payload, outcome)
            return outcome

    # Shared steps

    def _open(
        self, session: Session, principal_id: str, follow_up_id: str, *, lock: bool = False
    ) -> tuple[Access, FollowUpRow]:
        request_id = session.scalar(
            select(FollowUpRow.request_id).where(FollowUpRow.follow_up_id == follow_up_id)
        )
        try:
            if request_id is None:
                raise NotFoundError("")
            access = self._evidence.authorise(session, principal_id, request_id, lock=lock)
        except NotFoundError:
            raise NotFoundError("This follow-up was not found.") from None
        # Read the row only after the lock, so that its state is current.
        return access, session.get_one(FollowUpRow, follow_up_id)

    def _current(self, session: Session, access: Access) -> _Evidence:
        snapshot = self._packets.evidence_now(session, access)
        return _Evidence(snapshot.fingerprint(), {g.gap_id: g for g in snapshot.gaps})

    def _gap(self, current: _Evidence, gap_id: str) -> PacketGap:
        gap = current.gaps.get(gap_id)
        if gap is None:
            raise GapClosedError("This gap changed or closed after you opened the page.")
        self._refuse_unchecked(gap)
        return gap

    def _refuse_unchecked(self, gap: PacketGap) -> None:
        if gap.kind is GapKind.NOT_CHECKED or gap.owner not in TARGETS:
            raise SourceNotCheckedError(
                "We could not check for this record, so do not ask yet.",
                "Import the documents again, then look at the gaps again.",
            )

    def _outstanding(
        self, session: Session, request_id: str, gap_item: str, besides: str | None = None
    ) -> FollowUpRow | None:
        """A follow-up that is waiting for a decision, or that is already in the queue."""
        rows = session.scalars(
            select(FollowUpRow).where(
                FollowUpRow.request_id == request_id,
                FollowUpRow.gap_item == gap_item,
                FollowUpRow.state != FollowUpState.CANCELLED,
            )
        )
        for row in rows:
            state = self._state(row, self._version(session, row))
            if row.follow_up_id != besides and state is not FollowUpState.EXPIRED:
                return row
        return None

    def _refuse_duplicate(
        self, session: Session, request_id: str, gap_item: str, besides: str | None = None
    ) -> None:
        if self._outstanding(session, request_id, gap_item, besides):
            raise DuplicateFollowUpError("Someone has already started a follow-up for this gap.")

    def _recheck(
        self, session: Session, access: Access, row: FollowUpRow, shown: FollowUpVersionRow
    ) -> None:
        """Conditions that may have changed since the person looked."""
        if self._clock() >= shown.expires_at:
            raise ProposalExpiredError("This proposal is more than 24 hours old.")
        current = self._current(session, access)
        if row.gap_item not in {g.item for g in current.gaps.values()}:
            raise GapClosedError("This gap is closed, so the follow-up is not needed.")
        if current.fingerprint != shown.evidence:
            raise EvidenceChangedError(
                "The evidence changed after this text was written.", SAVE_AGAIN
            )

    def _recheck_approver(self, session: Session, approver: str, request_id: str) -> None:
        """With the lock, the approver's access cannot change before the item is saved."""
        try:
            access = self._evidence.authorise(session, approver, request_id, lock=True)
            allowed = access.role is Role.ANALYST
        except NotFoundError:
            allowed = False
        if not allowed:
            raise ApprovalError("The person who approved this may no longer do so.", SAVE_AGAIN)

    def _expect(self, row: FollowUpRow, expected_change: int) -> None:
        if row.change != expected_change:
            raise RevisionConflictError("This follow-up")

    def _add_version(
        self,
        session: Session,
        access: Access,
        row: FollowUpRow,
        gap: PacketGap,
        current: _Evidence,
        body: str,
    ) -> None:
        row.version += 1
        row.change += 1
        row.state = FollowUpState.PROPOSED
        created = self._clock()
        version = FollowUpVersionRow(
            follow_up_id=row.follow_up_id,
            version=row.version,
            gap_id=gap.gap_id,
            body=body,
            evidence=current.fingerprint,
            digest="",
            created_by=access.principal_id,
            created_at=created,
            expires_at=created + VALID_FOR,
        )
        version.digest = _digest(row, version)
        session.add(version)
        session.flush()

    def _version(self, session: Session, row: FollowUpRow) -> FollowUpVersionRow:
        return session.get_one(FollowUpVersionRow, (row.follow_up_id, row.version))

    def _state(self, row: FollowUpRow, version: FollowUpVersionRow) -> FollowUpState:
        state = FollowUpState(row.state)
        waiting = state in (FollowUpState.PROPOSED, FollowUpState.APPROVED)
        return FollowUpState.EXPIRED if waiting and self._clock() >= version.expires_at else state

    def _view(
        self, session: Session, access: Access, row: FollowUpRow, current: _Evidence
    ) -> FollowUpView:
        version = self._version(session, row)
        approval = session.get(FollowUpApprovalRow, (row.follow_up_id, row.version))
        item = _item(session, row.follow_up_id)
        return FollowUpView(
            follow_up_id=row.follow_up_id,
            request_id=row.request_id,
            gap_item=row.gap_item,
            target=row.target,
            state=self._state(row, version),
            version=row.version,
            change=row.change,
            body=self._readable(session, access, version.body),
            digest=version.digest,
            created_by=row.created_by,
            updated_by=version.created_by,
            expires_at=version.expires_at,
            approved_by=approval.approved_by if approval else None,
            approved_at=approval.approved_at if approval else None,
            queue_item_id=item.queue_item_id if item else None,
            recorded_by=item.recorded_by if item else None,
            recorded_at=item.recorded_at if item else None,
            gap_still_open=row.gap_item in {g.item for g in current.gaps.values()},
            evidence_changed=current.fingerprint != version.evidence,
        )

    def _readable(self, session: Session, access: Access, body: str) -> str:
        """Hide the text if it names a record that this team may no longer see."""
        visible = {
            d.document_id for d in session.scalars(self._evidence.newest([access.request.team_id]))
        }
        known = session.scalars(select(SourceVersionRow.document_id).distinct())
        return WITHHELD if any(d in body for d in known if d not in visible) else body


def _digest(row: FollowUpRow, version: FollowUpVersionRow) -> str:
    return proposal_digest(
        request_id=row.request_id,
        gap_id=version.gap_id,
        target=row.target,
        body=version.body,
        evidence=version.evidence,
        expires_at=version.expires_at.isoformat(),
    )


def _item(session: Session, follow_up_id: str) -> QueueItemRow | None:
    return session.scalar(select(QueueItemRow).where(QueueItemRow.follow_up_id == follow_up_id))


def _outcome(row: FollowUpRow, queue_item_id: str | None = None) -> FollowUpOutcome:
    return FollowUpOutcome(
        follow_up_id=row.follow_up_id,
        request_id=row.request_id,
        version=row.version,
        change=row.change,
        state=FollowUpState(row.state),
        queue_item_id=queue_item_id,
    )
