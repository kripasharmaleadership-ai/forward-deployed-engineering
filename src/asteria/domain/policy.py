"""Choose a policy version with a fixed rule.

This is an invented teaching rule: the confirmed service date decides which version applies.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta
from enum import StrEnum

from asteria.domain.models import PolicyVersion, Request, ServiceDateStatus


class PolicyOutcome(StrEnum):
    SELECTED = "SELECTED"
    DATE_UNKNOWN = "DATE_UNKNOWN"
    DATE_DISPUTED = "DATE_DISPUTED"
    NO_MATCH = "NO_MATCH"
    CONFLICT = "CONFLICT"


@dataclass(frozen=True)
class PolicyDecision:
    outcome: PolicyOutcome
    reason: str
    selected: PolicyVersion | None = None
    not_used: tuple[tuple[PolicyVersion, str], ...] = ()


def select_policy(request: Request, policies: Iterable[PolicyVersion]) -> PolicyDecision:
    """Return one version only when exactly one applies. Never guess."""
    if request.service_date is None:
        if request.service_date_status is ServiceDateStatus.DISPUTED:
            return PolicyDecision(
                PolicyOutcome.DATE_DISPUTED,
                "Records disagree about the service date, so no version was chosen.",
            )
        return PolicyDecision(
            PolicyOutcome.DATE_UNKNOWN, "The service date is unknown, so no version was chosen."
        )

    day = request.service_date
    candidates = sorted(
        (p for p in policies if p.request_type == request.request_type),
        key=lambda p: (p.policy_id, p.version),
    )
    matches = [p for p in candidates if p.covers(day)]
    if not matches:
        return PolicyDecision(PolicyOutcome.NO_MATCH, f"No policy version covers {day}.")
    if len(matches) > 1:
        labels = ", ".join(p.label for p in matches)
        return PolicyDecision(
            PolicyOutcome.CONFLICT, f"More than one policy version covers {day}: {labels}."
        )

    selected = matches[0]
    not_used = tuple((p, _why_not(p, day)) for p in candidates if p is not selected)
    return PolicyDecision(
        PolicyOutcome.SELECTED, f"It covers the service date, {day}.", selected, not_used
    )


def _why_not(policy: PolicyVersion, day: date) -> str:
    if day < policy.effective_from:
        return f"It starts on {policy.effective_from}, after the service date."
    last_day = (policy.effective_to_exclusive or day) - timedelta(days=1)
    return f"It ended on {last_day}, before the service date."
