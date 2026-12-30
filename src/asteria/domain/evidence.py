"""Decide which records can support a request, and what is still missing.

The caller must pass only records that the user is allowed to see.
"""

from collections.abc import Collection, Iterable
from dataclasses import dataclass
from enum import StrEnum

from asteria.domain.models import (
    Document,
    DocumentType,
    PolicyVersion,
    Request,
    ServiceDateStatus,
)
from asteria.domain.policy import PolicyDecision, PolicyOutcome, select_policy

REQUIRED = {
    DocumentType.INTAKE: "Intake record",
    DocumentType.SERVICE_CONFIRMATION: "Service confirmation",
}


class GapKind(StrEnum):
    MISSING = "MISSING"  # We checked, and it is not there.
    NOT_CHECKED = "NOT_CHECKED"  # We could not check, so we do not know.
    UNRESOLVED = "UNRESOLVED"  # There is information, but it cannot be relied on yet.


@dataclass(frozen=True)
class LeftOut:
    label: str
    reason_code: str
    reason: str


@dataclass(frozen=True)
class Gap:
    kind: GapKind
    item: str
    owner: str
    next_action: str


@dataclass(frozen=True)
class EvidenceReport:
    request: Request
    used: tuple[Document, ...]
    left_out: tuple[LeftOut, ...]
    policy: PolicyDecision
    gaps: tuple[Gap, ...]

    @property
    def complete(self) -> bool:
        """All required evidence is present. This says nothing about the business decision."""
        return not self.gaps


def assess(
    request: Request,
    documents: Iterable[Document],
    policies: Iterable[PolicyVersion],
    policy_documents: Iterable[Document],
    *,
    source_checked: bool,
    visible_request_ids: Collection[str],
) -> EvidenceReport:
    used: list[Document] = []
    left_out: list[LeftOut] = []
    unresolved_types: dict[DocumentType, str] = {}

    for document in documents:
        if document.request_id == request.request_id:
            used.append(document)
        elif document.request_id is None:
            unresolved_types[document.document_type] = document.label
            left_out.append(_unresolved(document))
        else:
            left_out.append(_wrong_request(document, visible_request_ids))

    gaps = [
        _missing_record(kind, name, source_checked, unresolved_types.get(kind))
        for kind, name in REQUIRED.items()
        if not any(d.document_type is kind for d in used)
    ]
    gaps += _date_gaps(request)

    decision = select_policy(request, policies)
    left_out += [LeftOut(p.label, "POLICY_NOT_APPLICABLE", why) for p, why in decision.not_used]
    if decision.selected:
        chosen = (decision.selected.policy_id, decision.selected.version)
        text = [d for d in policy_documents if (d.document_id, d.version) == chosen]
        used += text
        if not text:
            gaps.append(
                _missing_record(
                    DocumentType.POLICY, f"Text of {decision.selected.label}", source_checked, None
                )
            )
    elif decision.outcome in (PolicyOutcome.NO_MATCH, PolicyOutcome.CONFLICT):
        gaps.append(
            Gap(
                GapKind.UNRESOLVED,
                "Applicable policy version",
                "Policy owner",
                f"{decision.reason} Ask the policy owner to decide.",
            )
        )

    return EvidenceReport(request, tuple(used), tuple(left_out), decision, tuple(gaps))


def _unresolved(document: Document) -> LeftOut:
    detail = (
        f"It has {document.case_reference}, but no request number."
        if document.case_reference
        else "It has no request number."
    )
    return LeftOut(
        document.label,
        "REQUEST_UNRESOLVED",
        f"{detail} Nobody has confirmed which request it belongs to.",
    )


def _wrong_request(document: Document, visible_request_ids: Collection[str]) -> LeftOut:
    # Name the other request only if this user may see it.
    other = document.request_id if document.request_id in visible_request_ids else "another request"
    return LeftOut(document.label, "WRONG_REQUEST", f"It belongs to {other}, not to this request.")


def _missing_record(
    kind: DocumentType, name: str, source_checked: bool, unresolved_label: str | None
) -> Gap:
    if unresolved_label:
        return Gap(
            GapKind.UNRESOLVED,
            name,
            "Request-system owner",
            f"Ask which request {unresolved_label} belongs to. Do not use it until this is known.",
        )
    if not source_checked:
        return Gap(
            GapKind.NOT_CHECKED,
            name,
            "Support contact",
            "We could not finish checking the document service. The record may exist. "
            "Import again before asking anyone for it.",
        )
    owner = "Policy owner" if kind is DocumentType.POLICY else "Source owner"
    return Gap(GapKind.MISSING, name, owner, f"Ask the {owner.lower()} for this record.")


def _date_gaps(request: Request) -> list[Gap]:
    if request.service_date_status is ServiceDateStatus.CONFIRMED:
        return []
    if request.service_date_status is ServiceDateStatus.DISPUTED:
        action = "Records show different dates. Ask which one is correct. Do not choose one."
        return [Gap(GapKind.UNRESOLVED, "Service date", "Source owner", action)]
    action = (
        "Ask for a confirmed date. Do not use the received date or a date from another request."
    )
    return [Gap(GapKind.MISSING, "Service date", "Source owner", action)]
