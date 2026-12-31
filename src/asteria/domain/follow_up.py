"""A follow-up asks one known role about one known gap. Nothing here can send a message."""

import re
from datetime import timedelta
from enum import StrEnum

from asteria.domain.evidence import GapKind
from asteria.domain.packet import PacketGap, digest

VALID_FOR = timedelta(hours=24)
MAX_VERSIONS = 10
MAX_BODY = 600
# The target comes from the gap. Nobody can type another one.
TARGETS = {"Source owner", "Request-system owner", "Policy owner"}
_LABEL = re.compile(r"\b[A-Z][A-Z0-9-]* v\d+\b")


class FollowUpState(StrEnum):
    PROPOSED = "PROPOSED"
    APPROVED = "APPROVED"
    ENQUEUED = "ENQUEUED"  # Recorded in the local queue. It does not mean sent or answered.
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"  # Worked out from the time, and never stored.


def follow_up_text(request_id: str, gap: PacketGap) -> str:
    """The first wording. It names what is missing, and includes no text from any record."""
    label = _LABEL.search(gap.next_action)
    item = gap.item.lower()
    if gap.item == "Service date":
        if gap.kind is GapKind.UNRESOLVED:
            return (
                f"The records for {request_id} show different service dates.\n"
                "Please tell us which date is correct, and which record shows it."
            )
        return (
            f"The service date for {request_id} is not confirmed.\n"
            "Please confirm the date, and tell us which record shows it."
        )
    if gap.item == "Applicable policy version":
        return (
            f"We could not find one policy version that applies to {request_id}.\n"
            "Please tell us which version applies, and why."
        )
    if gap.kind is GapKind.UNRESOLVED and label and gap.owner == "Request-system owner":
        return (
            f"{request_id} needs a {item}. We have {label[0]}, but it does not name a request.\n"
            "Please tell us which request it belongs to."
        )
    if gap.kind is GapKind.UNRESOLVED and label:
        return (
            f"{request_id} needs a different {item}. An analyst could not use {label[0]}.\n"
            "Please send a record that can be used, or tell us that there is none."
        )
    return (
        f"We do not have this item for {request_id}: {item}.\n"
        "Please send it, or tell us that it does not exist."
    )


def proposal_digest(
    *, request_id: str, gap_id: str, target: str, body: str, evidence: str, expires_at: str
) -> str:
    """Identify exactly what a person approved. This detects a change. It is not permission."""
    return digest([request_id, gap_id, target, body, evidence, expires_at])
