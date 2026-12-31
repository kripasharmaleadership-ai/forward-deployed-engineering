"""Database tables. The constraints protect the same rules that the code checks."""

from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    ARRAY,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    MetaData,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
        }
    )
    type_annotation_map = {  # noqa: RUF012 - SQLAlchemy reads this as a class setting
        str: Text,
        date: Date,
        datetime: DateTime(timezone=True),
        list[str]: ARRAY(Text),
        dict[str, Any]: JSONB,
        list[dict[str, Any]]: JSONB,
    }


class PrincipalRow(Base):
    __tablename__ = "principals"
    __table_args__ = (CheckConstraint("role IN ('analyst', 'reviewer', 'operator')", "role"),)

    principal_id: Mapped[str] = mapped_column(primary_key=True)
    role: Mapped[str]
    team_ids: Mapped[list[str]]


class RequestRow(Base):
    __tablename__ = "requests"
    __table_args__ = (
        CheckConstraint(
            "service_date_status IN ('CONFIRMED', 'UNKNOWN', 'DISPUTED')", "service_date_status"
        ),
        CheckConstraint(
            "(service_date_status = 'CONFIRMED') = (service_date IS NOT NULL)",
            "service_date_matches_status",
        ),
    )

    request_id: Mapped[str] = mapped_column(primary_key=True)
    team_id: Mapped[str]
    request_type: Mapped[str]
    received_at: Mapped[datetime]
    service_date: Mapped[date | None]
    service_date_status: Mapped[str]


class PolicyVersionRow(Base):
    __tablename__ = "policy_versions"
    __table_args__ = (
        CheckConstraint(
            "effective_to_exclusive IS NULL OR effective_to_exclusive > effective_from", "period"
        ),
    )

    policy_id: Mapped[str] = mapped_column(primary_key=True)
    version: Mapped[int] = mapped_column(primary_key=True)
    request_type: Mapped[str]
    effective_from: Mapped[date]
    effective_to_exclusive: Mapped[date | None]


class SourceVersionRow(Base):
    """One version of one document. Rows are added and never changed by the import."""

    __tablename__ = "source_versions"
    __table_args__ = (CheckConstraint("version >= 1", "version"),)

    source_system: Mapped[str] = mapped_column(primary_key=True)
    document_id: Mapped[str] = mapped_column(primary_key=True)
    version: Mapped[int] = mapped_column(primary_key=True)
    document_type: Mapped[str]
    # Not a foreign key: the source may name a request that we do not know.
    request_id: Mapped[str | None]
    case_reference: Mapped[str | None]
    team_id: Mapped[str]
    updated_at: Mapped[datetime]
    retrieved_at: Mapped[datetime]
    content_hash: Mapped[str]
    passages: Mapped[list["PassageRow"]] = relationship(order_by="PassageRow.position")


class PassageRow(Base):
    __tablename__ = "passages"
    __table_args__ = (
        ForeignKeyConstraint(
            ["source_system", "document_id", "version"],
            [
                "source_versions.source_system",
                "source_versions.document_id",
                "source_versions.version",
            ],
        ),
    )

    source_system: Mapped[str] = mapped_column(primary_key=True)
    document_id: Mapped[str] = mapped_column(primary_key=True)
    version: Mapped[int] = mapped_column(primary_key=True)
    passage_id: Mapped[str] = mapped_column(primary_key=True)
    position: Mapped[int]
    text: Mapped[str]


class EvidenceCandidateRow(Base):
    """A document that someone considered for a request. This does not prove that it belongs."""

    __tablename__ = "evidence_candidates"

    request_id: Mapped[str] = mapped_column(ForeignKey("requests.request_id"), primary_key=True)
    source_system: Mapped[str] = mapped_column(primary_key=True)
    document_id: Mapped[str] = mapped_column(primary_key=True)
    considered_because: Mapped[str]


class SyncStateRow(Base):
    __tablename__ = "sync_state"
    __table_args__ = (
        CheckConstraint("last_result IN ('RUNNING', 'SUCCEEDED', 'FAILED')", "last_result"),
    )

    source_system: Mapped[str] = mapped_column(primary_key=True)
    cursor: Mapped[str | None]
    last_result: Mapped[str]
    failure_code: Mapped[str | None]
    last_attempt_at: Mapped[datetime]
    last_success_at: Mapped[datetime | None]


class PacketRow(Base):
    """One packet for one request. `change` grows with every change, so old edits are noticed."""

    __tablename__ = "packets"
    __table_args__ = (UniqueConstraint("request_id"),)

    packet_id: Mapped[str] = mapped_column(primary_key=True)
    request_id: Mapped[str] = mapped_column(ForeignKey("requests.request_id"))
    revision: Mapped[int]
    change: Mapped[int]


class PacketRevisionRow(Base):
    """A database trigger also stops changes to the content after it is submitted."""

    __tablename__ = "packet_revisions"
    __table_args__ = (
        CheckConstraint("lifecycle IN ('DRAFT', 'SUBMITTED', 'RETURNED', 'REVIEWED')", "lifecycle"),
        CheckConstraint("completeness IN ('COMPLETE', 'PARTIAL')", "completeness"),
        CheckConstraint(
            "(lifecycle = 'DRAFT') = (submitted_at IS NULL)", "submitted_at_matches_lifecycle"
        ),
    )

    packet_id: Mapped[str] = mapped_column(ForeignKey("packets.packet_id"), primary_key=True)
    revision: Mapped[int] = mapped_column(primary_key=True)
    lifecycle: Mapped[str]
    completeness: Mapped[str]
    provider_mode: Mapped[str]
    snapshot: Mapped[dict[str, Any]]
    claims: Mapped[list[dict[str, Any]]]
    analyst_note: Mapped[str]
    note_by: Mapped[str | None]
    acknowledged_gaps: Mapped[list[str]]
    created_by: Mapped[str]
    created_at: Mapped[datetime]
    submitted_by: Mapped[str | None]
    submitted_at: Mapped[datetime | None]


class ReviewRow(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        ForeignKeyConstraint(
            ["packet_id", "revision"],
            ["packet_revisions.packet_id", "packet_revisions.revision"],
        ),
        CheckConstraint("outcome IN ('REVIEWED', 'RETURNED')", "outcome"),
        CheckConstraint("outcome = 'REVIEWED' OR btrim(reason) <> ''", "return_needs_reason"),
    )

    packet_id: Mapped[str] = mapped_column(primary_key=True)
    revision: Mapped[int] = mapped_column(primary_key=True)
    reviewer_id: Mapped[str]
    outcome: Mapped[str]
    reason: Mapped[str]
    created_at: Mapped[datetime]


class GenerationAttemptRow(Base):
    """One try at drafting. A failed attempt leaves the saved draft alone."""

    __tablename__ = "generation_attempts"
    __table_args__ = (
        CheckConstraint("status IN ('PENDING', 'SUCCEEDED', 'FAILED')", "status"),
        CheckConstraint("(status = 'FAILED') = (failure_code IS NOT NULL)", "failure_code"),
    )

    attempt_id: Mapped[str] = mapped_column(primary_key=True)
    request_id: Mapped[str] = mapped_column(ForeignKey("requests.request_id"))
    started_by: Mapped[str]
    mode: Mapped[str]
    config_version: Mapped[str]
    status: Mapped[str]
    failure_code: Mapped[str | None]
    started_at: Mapped[datetime]
    finished_at: Mapped[datetime | None]


class IdempotencyRow(Base):
    """What one intended action did, so that a repeat returns the same answer."""

    __tablename__ = "idempotency_keys"

    principal_id: Mapped[str] = mapped_column(primary_key=True)
    action: Mapped[str] = mapped_column(primary_key=True)
    resource: Mapped[str] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(primary_key=True)
    payload_hash: Mapped[str]
    outcome: Mapped[dict[str, Any]]
    created_at: Mapped[datetime]


class AuditEventRow(Base):
    """The application only adds rows here. It holds no source text, notes, or reasons."""

    __tablename__ = "audit_events"
    __table_args__ = (
        ForeignKeyConstraint(
            ["follow_up_id", "follow_up_version"],
            ["follow_up_versions.follow_up_id", "follow_up_versions.version"],
        ),
        CheckConstraint(
            "(follow_up_id IS NULL) = (follow_up_version IS NULL)", "follow_up_has_version"
        ),
    )

    event_id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    request_id: Mapped[str] = mapped_column(ForeignKey("requests.request_id"))
    team_id: Mapped[str]
    actor_id: Mapped[str]
    event_type: Mapped[str]
    revision: Mapped[int | None]
    follow_up_id: Mapped[str | None]
    follow_up_version: Mapped[int | None]
    result: Mapped[str]
    trace_id: Mapped[str]
    created_at: Mapped[datetime]


class RefusalRow(Base):
    """An attempt that was refused. It does not say which packet, request, or follow-up."""

    __tablename__ = "refusals"
    __table_args__ = (CheckConstraint("code IN ('NOT_FOUND', 'FORBIDDEN_ACTION')", "code"),)

    refusal_id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    actor_id: Mapped[str]
    action: Mapped[str]
    code: Mapped[str]
    trace_id: Mapped[str]
    created_at: Mapped[datetime]


class FollowUpRow(Base):
    """One question about one gap. Its wording is in the versions."""

    __tablename__ = "follow_ups"
    __table_args__ = (
        CheckConstraint("state IN ('PROPOSED', 'APPROVED', 'ENQUEUED', 'CANCELLED')", "state"),
        CheckConstraint(
            "target IN ('Source owner', 'Request-system owner', 'Policy owner')", "target"
        ),
    )

    follow_up_id: Mapped[str] = mapped_column(primary_key=True)
    request_id: Mapped[str] = mapped_column(ForeignKey("requests.request_id"))
    gap_item: Mapped[str]
    target: Mapped[str]
    state: Mapped[str]
    version: Mapped[int]
    change: Mapped[int]
    created_by: Mapped[str]
    created_at: Mapped[datetime]


class FollowUpVersionRow(Base):
    """The exact wording and evidence at one moment. A database trigger refuses any change."""

    __tablename__ = "follow_up_versions"

    follow_up_id: Mapped[str] = mapped_column(
        ForeignKey("follow_ups.follow_up_id"), primary_key=True
    )
    version: Mapped[int] = mapped_column(primary_key=True)
    gap_id: Mapped[str]
    body: Mapped[str]
    evidence: Mapped[str]
    digest: Mapped[str]
    created_by: Mapped[str]
    created_at: Mapped[datetime]
    expires_at: Mapped[datetime]


class FollowUpApprovalRow(Base):
    """A person approved one version. A new version needs a new approval."""

    __tablename__ = "follow_up_approvals"
    __table_args__ = (
        ForeignKeyConstraint(
            ["follow_up_id", "version"],
            ["follow_up_versions.follow_up_id", "follow_up_versions.version"],
        ),
    )

    follow_up_id: Mapped[str] = mapped_column(primary_key=True)
    version: Mapped[int] = mapped_column(primary_key=True)
    digest: Mapped[str]
    approved_by: Mapped[str]
    approved_at: Mapped[datetime]


class QueueItemRow(Base):
    """A simulated follow-up. The database refuses an item without a matching approval."""

    __tablename__ = "queue_items"
    __table_args__ = (
        ForeignKeyConstraint(
            ["follow_up_id", "version"],
            ["follow_up_approvals.follow_up_id", "follow_up_approvals.version"],
        ),
        UniqueConstraint("follow_up_id"),
        CheckConstraint("(cancelled_by IS NULL) = (cancelled_at IS NULL)", "cancelled"),
        Index(
            "one_open_item_per_gap",
            "request_id",
            "gap_item",
            unique=True,
            postgresql_where=text("cancelled_at IS NULL"),
        ),
    )

    queue_item_id: Mapped[str] = mapped_column(primary_key=True)
    follow_up_id: Mapped[str]
    version: Mapped[int]
    request_id: Mapped[str]
    gap_item: Mapped[str]
    recorded_by: Mapped[str]
    recorded_at: Mapped[datetime]
    cancelled_by: Mapped[str | None]
    cancelled_at: Mapped[datetime | None]
