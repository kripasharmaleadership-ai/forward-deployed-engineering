"""Database tables. The constraints protect the same rules that the code checks."""

from datetime import date, datetime

from sqlalchemy import (
    ARRAY,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    MetaData,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {  # noqa: RUF012 - SQLAlchemy reads this as a class setting
        str: Text,
        date: Date,
        datetime: DateTime(timezone=True),
        list[str]: ARRAY(Text),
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
