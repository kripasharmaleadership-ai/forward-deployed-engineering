"""Plain data used by the business rules. Nothing here knows about the database or the source."""

from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum


class Role(StrEnum):
    ANALYST = "analyst"
    REVIEWER = "reviewer"
    OPERATOR = "operator"


class ServiceDateStatus(StrEnum):
    CONFIRMED = "CONFIRMED"
    UNKNOWN = "UNKNOWN"
    DISPUTED = "DISPUTED"


class DocumentType(StrEnum):
    INTAKE = "intake"
    SERVICE_CONFIRMATION = "service_confirmation"
    SUPPORTING_NOTE = "supporting_note"
    POLICY = "policy"


@dataclass(frozen=True)
class Request:
    request_id: str
    request_type: str
    received_at: datetime
    service_date: date | None
    service_date_status: ServiceDateStatus

    def __post_init__(self) -> None:
        confirmed = self.service_date_status is ServiceDateStatus.CONFIRMED
        if confirmed != (self.service_date is not None):
            raise ValueError(
                "Only a CONFIRMED service date may have a value, and it must have one."
            )


@dataclass(frozen=True)
class PolicyVersion:
    policy_id: str
    version: int
    request_type: str
    effective_from: date
    effective_to_exclusive: date | None

    @property
    def label(self) -> str:
        return f"{self.policy_id} v{self.version}"

    def covers(self, day: date) -> bool:
        ended = self.effective_to_exclusive is not None and day >= self.effective_to_exclusive
        return day >= self.effective_from and not ended


@dataclass(frozen=True)
class Passage:
    passage_id: str
    text: str


@dataclass(frozen=True)
class Document:
    """One version of one source document."""

    document_id: str
    version: int
    document_type: DocumentType
    request_id: str | None
    case_reference: str | None
    passages: tuple[Passage, ...]
    content_hash: str = ""

    @property
    def label(self) -> str:
        return f"{self.document_id} v{self.version}"
