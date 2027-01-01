"""Read evidence for one person and one request. Permission is part of every query."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import ColumnElement, Engine, Select, and_, func, or_, select
from sqlalchemy.orm import Session

from asteria.domain.evidence import EvidenceReport, assess
from asteria.domain.models import (
    Document,
    DocumentType,
    Passage,
    PolicyVersion,
    Request,
    Role,
    ServiceDateStatus,
)
from asteria.errors import NotEvidenceError, NotFoundError
from asteria.storage.tables import (
    EvidenceCandidateRow,
    PolicyVersionRow,
    PrincipalRow,
    RequestRow,
    SourceVersionRow,
    SyncStateRow,
)
from asteria.telemetry import step

ALL_TEAMS = "all-teams"  # Policies are shared with every team.
EVIDENCE_ROLES = {Role.ANALYST, Role.REVIEWER}


@dataclass(frozen=True)
class Principal:
    role: Role
    teams: list[str]


@dataclass(frozen=True)
class Access:
    """A person who may open this request. Only `authorise` creates one."""

    principal_id: str
    role: Role
    teams: list[str]
    request: RequestRow


@dataclass(frozen=True)
class EvidenceView:
    report: EvidenceReport
    source_checked: bool
    last_success_at: datetime | None


@dataclass(frozen=True)
class PassageView:
    document: str
    passage_id: str
    text: str
    source_system: str
    content_hash: str
    retrieved_at: datetime
    newer_version: int | None


class EvidenceService:
    def __init__(self, engine: Engine, source_system: str) -> None:
        self._engine = engine
        self._source = source_system

    def report(self, principal_id: str, request_id: str) -> EvidenceView:
        with Session(self._engine) as session:
            access = self.authorise(session, principal_id, request_id)
            return self.view(session, access.teams, access.request)

    def passage(
        self, principal_id: str, request_id: str, document_id: str, version: int, passage_id: str
    ) -> PassageView:
        """Return one exact passage, but only if it is evidence for this request."""
        with Session(self._engine) as session:
            access = self.authorise(session, principal_id, request_id)
            teams, request = access.teams, access.request
            newest = session.scalar(
                self.newest(teams).where(SourceVersionRow.document_id == document_id)
            )
            row = session.scalar(
                select(SourceVersionRow).where(
                    self._visible(teams),
                    SourceVersionRow.document_id == document_id,
                    SourceVersionRow.version == version,
                )
            )
            passages = row.passages if row else []
            passage = next((p for p in passages if p.passage_id == passage_id), None)
            if newest is None or row is None or passage is None:
                raise NotFoundError("This passage was not found.")
            self._require_evidence(session, teams, request, row, newest)
            # A policy version is chosen by date, so a later one does not make it out of date.
            is_old = newest.version > version and row.document_type != DocumentType.POLICY
            return PassageView(
                f"{document_id} v{version}",
                passage_id,
                passage.text,
                row.source_system,
                row.content_hash,
                row.retrieved_at,
                newest.version if is_old else None,
            )

    def principal(self, session: Session, principal_id: str, *, lock: bool = False) -> Principal:
        """A person whose role may open evidence. An operator's role may not.

        With `lock`, a change to this person's access waits until the caller has saved.
        A change that was saved first is seen here. Two people's actions do not block each other.
        """
        row = session.get(
            PrincipalRow,
            principal_id,
            with_for_update={"read": True} if lock else None,
            populate_existing=lock,
        )
        if row is None or Role(row.role) not in EVIDENCE_ROLES:
            raise NotFoundError("There is nothing here that you can open.")
        return Principal(Role(row.role), row.team_ids)

    def authorise(
        self, session: Session, principal_id: str, request_id: str, *, lock: bool = False
    ) -> Access:
        """Check role and team.

        With `lock`, other changes to this request, or to this person's access, must wait.
        """
        try:
            principal = self.principal(session, principal_id, lock=lock)
        except NotFoundError:
            raise NotFoundError("This request was not found.") from None
        query = select(RequestRow).where(
            RequestRow.request_id == request_id, RequestRow.team_id.in_(principal.teams)
        )
        row = session.scalar(query.with_for_update() if lock else query)
        if row is None:
            raise NotFoundError("This request was not found.")
        return Access(principal_id, principal.role, principal.teams, row)

    def _visible(self, teams: list[str]) -> ColumnElement[bool]:
        allowed = SourceVersionRow.team_id.in_([*teams, ALL_TEAMS])
        return and_(SourceVersionRow.source_system == self._source, allowed)

    def newest(self, teams: list[str]) -> Select[tuple[SourceVersionRow]]:
        """The newest version of each document, if this user may see that version."""
        newest = (
            select(
                SourceVersionRow.document_id, func.max(SourceVersionRow.version).label("version")
            )
            .where(SourceVersionRow.source_system == self._source)
            .group_by(SourceVersionRow.document_id)
            .subquery()
        )
        return (
            select(SourceVersionRow)
            .join(
                newest,
                and_(
                    SourceVersionRow.document_id == newest.c.document_id,
                    SourceVersionRow.version == newest.c.version,
                ),
            )
            .where(self._visible(teams))
            .order_by(SourceVersionRow.document_id)
        )

    def view(
        self,
        session: Session,
        teams: list[str],
        row: RequestRow,
        excluded_by_hand: Mapping[str, str] | None = None,
    ) -> EvidenceView:
        with step("evidence.assess"):
            return self._view(session, teams, row, excluded_by_hand)

    def _view(
        self,
        session: Session,
        teams: list[str],
        row: RequestRow,
        excluded_by_hand: Mapping[str, str] | None,
    ) -> EvidenceView:
        state = session.get(SyncStateRow, self._source)
        checked = state is not None and state.last_result == "SUCCEEDED"
        considered = select(EvidenceCandidateRow.document_id).where(
            EvidenceCandidateRow.request_id == row.request_id,
            EvidenceCandidateRow.source_system == self._source,
        )
        records = self.newest(teams).where(
            SourceVersionRow.document_type != DocumentType.POLICY,
            or_(
                SourceVersionRow.request_id == row.request_id,
                SourceVersionRow.document_id.in_(considered),
            ),
        )
        policy_texts = select(SourceVersionRow).where(
            self._visible(teams), SourceVersionRow.document_type == DocumentType.POLICY
        )
        visible_requests = select(RequestRow.request_id).where(RequestRow.team_id.in_(teams))
        report = assess(
            _request(row),
            [_document(d) for d in session.scalars(records)],
            [_policy(p) for p in session.scalars(select(PolicyVersionRow))],
            [_document(d) for d in session.scalars(policy_texts)],
            source_checked=checked,
            visible_request_ids=set(session.scalars(visible_requests)),
            excluded_by_hand=excluded_by_hand,
        )
        return EvidenceView(report, checked, state.last_success_at if state else None)

    def _require_evidence(
        self,
        session: Session,
        teams: list[str],
        request: RequestRow,
        row: SourceVersionRow,
        newest: SourceVersionRow,
    ) -> None:
        label = f"{row.document_id} v{row.version}"
        report = self.view(session, teams, request).report
        if row.document_type == DocumentType.POLICY:
            belongs = report.policy.selected is not None and report.policy.selected.label == label
        else:
            # A correction can move a document to another request, so check both versions.
            belongs = row.request_id == newest.request_id == request.request_id
        if belongs:
            return
        newest_label = f"{newest.document_id} v{newest.version}"
        reason = next((i.reason for i in report.left_out if i.label in (label, newest_label)), None)
        detail = reason or "Nobody has linked this record to the request."
        raise NotEvidenceError(
            f"{label} cannot be used as evidence for {request.request_id}. {detail}"
        )


def _request(row: RequestRow) -> Request:
    return Request(
        row.request_id,
        row.request_type,
        row.received_at,
        row.service_date,
        ServiceDateStatus(row.service_date_status),
    )


def _policy(row: PolicyVersionRow) -> PolicyVersion:
    return PolicyVersion(
        row.policy_id,
        row.version,
        row.request_type,
        row.effective_from,
        row.effective_to_exclusive,
    )


def _document(row: SourceVersionRow) -> Document:
    return Document(
        row.document_id,
        row.version,
        DocumentType(row.document_type),
        row.request_id,
        row.case_reference,
        tuple(Passage(p.passage_id, p.text) for p in row.passages),
        row.content_hash,
    )
