from datetime import UTC, date, datetime

import pytest

from asteria.adapters.synthetic import load_items
from asteria.config import Settings
from asteria.domain.models import PolicyVersion, Request, ServiceDateStatus
from asteria.domain.policy import PolicyOutcome, select_policy

V1 = PolicyVersion("POL-EVID", 1, "EVIDENCE_REVIEW", date(2025, 1, 1), date(2026, 1, 1))
V2 = PolicyVersion("POL-EVID", 2, "EVIDENCE_REVIEW", date(2026, 1, 1), None)
CONFIRMED, UNKNOWN, DISPUTED = (
    ServiceDateStatus.CONFIRMED,
    ServiceDateStatus.UNKNOWN,
    ServiceDateStatus.DISPUTED,
)


def request(day: date | None, status: ServiceDateStatus = CONFIRMED) -> Request:
    return Request("REQ-1", "EVIDENCE_REVIEW", datetime(2026, 1, 5, tzinfo=UTC), day, status)


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        (date(2025, 1, 1), V1),
        (date(2025, 12, 15), V1),  # SYN-001: received in 2026, but the service was in 2025
        (date(2025, 12, 31), V1),
        (date(2026, 1, 1), V2),  # SYN-002: the first day of version 2
    ],
)
def test_service_date_chooses_the_version(day: date, expected: PolicyVersion) -> None:
    decision = select_policy(request(day), [V2, V1])
    assert decision.outcome is PolicyOutcome.SELECTED
    assert decision.selected == expected


@pytest.mark.parametrize(
    ("status", "outcome"),
    [(UNKNOWN, PolicyOutcome.DATE_UNKNOWN), (DISPUTED, PolicyOutcome.DATE_DISPUTED)],
)
def test_no_confirmed_date_means_no_version(
    status: ServiceDateStatus, outcome: PolicyOutcome
) -> None:
    decision = select_policy(request(None, status), [V1, V2])
    assert decision.outcome is outcome
    assert decision.selected is None


def test_no_matching_version_is_reported() -> None:
    decision = select_policy(request(date(2024, 12, 31)), [V1, V2])
    assert decision.outcome is PolicyOutcome.NO_MATCH
    assert decision.selected is None


def test_syn_005_two_matching_versions_are_a_conflict(settings: Settings) -> None:
    items = load_items(settings.sample_data / "conflicting-policies.json")
    policies = [
        PolicyVersion(
            i["policy_id"],
            i["version"],
            i["request_type"],
            date.fromisoformat(i["effective_from"]),
            date.fromisoformat(i["effective_to_exclusive"])
            if i["effective_to_exclusive"]
            else None,
        )
        for i in items
    ]
    decision = select_policy(request(date(2025, 12, 15)), policies)
    assert decision.outcome is PolicyOutcome.CONFLICT
    assert decision.selected is None
    assert "POL-EVID v1" in decision.reason
    assert "POL-EVID-ALT v1" in decision.reason


def test_rules_for_other_request_types_are_ignored() -> None:
    other = PolicyVersion("POL-OTHER", 1, "OTHER", date(2025, 1, 1), None)
    assert select_policy(request(date(2025, 6, 1)), [other]).outcome is PolicyOutcome.NO_MATCH


@pytest.mark.parametrize(
    ("day", "status"),
    [(None, CONFIRMED), (date(2025, 1, 1), UNKNOWN), (date(2025, 1, 1), DISPUTED)],
)
def test_contradictory_date_and_status_is_rejected(
    day: date | None, status: ServiceDateStatus
) -> None:
    with pytest.raises(ValueError, match="CONFIRMED"):
        request(day, status)


def test_conflicting_policies_are_kept_out_of_the_main_data(settings: Settings) -> None:
    assert "POL-EVID-ALT" not in (settings.sample_data / "policies.json").read_text("utf-8")
