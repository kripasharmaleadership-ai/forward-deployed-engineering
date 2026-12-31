"""What a packet contains. A snapshot is a copy, so later changes at the source cannot alter it."""

import hashlib
import json
from datetime import date, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict

from asteria.domain.evidence import EXCLUDED_BY_HAND, EvidenceReport, Gap, GapKind
from asteria.domain.models import DocumentType, ServiceDateStatus

RULE = "RULE"


class Lifecycle(StrEnum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    RETURNED = "RETURNED"
    REVIEWED = "REVIEWED"


class Completeness(StrEnum):
    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class PassageCopy(Frozen):
    passage_id: str
    text: str


class SourceCopy(Frozen):
    document_id: str
    version: int
    document_type: DocumentType
    content_hash: str
    passages: tuple[PassageCopy, ...]

    @property
    def label(self) -> str:
        return f"{self.document_id} v{self.version}"


class Exclusion(Frozen):
    document_id: str
    version: int
    reason_code: str
    reason: str
    excluded_by: str  # RULE, or the person who left it out
    excluded_at: datetime

    @property
    def label(self) -> str:
        return f"{self.document_id} v{self.version}"


class PacketGap(Frozen):
    gap_id: str
    kind: GapKind
    item: str
    owner: str
    next_action: str


class Snapshot(Frozen):
    request_id: str
    request_type: str
    received_on: date
    service_date: date | None
    service_date_status: ServiceDateStatus
    policy: str | None
    policy_reason: str
    sources: tuple[SourceCopy, ...]
    exclusions: tuple[Exclusion, ...]
    gaps: tuple[PacketGap, ...]
    source_checked: bool
    source_checked_at: datetime | None

    @property
    def completeness(self) -> Completeness:
        return Completeness.PARTIAL if self.gaps else Completeness.COMPLETE

    def fingerprint(self) -> str:
        """The same for the same evidence. Times of checking do not count as a change."""
        data = self.model_dump(mode="json", exclude={"source_checked", "source_checked_at"})
        for exclusion in data["exclusions"]:
            del exclusion["excluded_at"]
        return digest(data)


class Citation(Frozen):
    document_id: str
    version: int
    passage_id: str
    quote: str

    @property
    def label(self) -> str:
        return f"{self.document_id} v{self.version}"


class Claim(Frozen):
    statement: str
    citations: tuple[Citation, ...]


def digest(data: Any) -> str:
    text = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _gap(gap: Gap) -> PacketGap:
    # The ID comes from the content. If a gap changes, an old acknowledgement no longer fits.
    values = [gap.kind.value, gap.item, gap.owner, gap.next_action]
    return PacketGap(
        gap_id=digest(values)[:12],
        kind=gap.kind,
        item=gap.item,
        owner=gap.owner,
        next_action=gap.next_action,
    )


def take_snapshot(
    report: EvidenceReport,
    *,
    source_checked: bool,
    source_checked_at: datetime | None,
    by_hand: dict[str, Exclusion],
    now: datetime,
) -> Snapshot:
    exclusions = []
    for item in report.left_out:
        if item.reason_code == EXCLUDED_BY_HAND:
            exclusions.append(by_hand[item.label])
            continue
        document_id, _, version = item.label.rpartition(" v")
        exclusions.append(
            Exclusion(
                document_id=document_id,
                version=int(version),
                reason_code=item.reason_code,
                reason=item.reason,
                excluded_by=RULE,
                excluded_at=now,
            )
        )
    request = report.request
    return Snapshot(
        request_id=request.request_id,
        request_type=request.request_type,
        received_on=request.received_at.date(),
        service_date=request.service_date,
        service_date_status=request.service_date_status,
        policy=report.policy.selected.label if report.policy.selected else None,
        policy_reason=report.policy.reason,
        sources=tuple(
            SourceCopy(
                document_id=d.document_id,
                version=d.version,
                document_type=d.document_type,
                content_hash=d.content_hash,
                passages=tuple(
                    PassageCopy(passage_id=p.passage_id, text=p.text) for p in d.passages
                ),
            )
            for d in report.used
        ),
        exclusions=tuple(exclusions),
        gaps=tuple(_gap(g) for g in report.gaps),
        source_checked=source_checked,
        source_checked_at=source_checked_at,
    )
