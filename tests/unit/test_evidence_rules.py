from datetime import UTC, date, datetime

import pytest

from asteria.domain.evidence import GapKind, assess
from asteria.domain.models import (
    Document,
    DocumentType,
    Passage,
    PolicyVersion,
    Request,
    ServiceDateStatus,
)

POLICY = PolicyVersion("POL", 1, "TYPE", date(2025, 1, 1), None)
REQUEST = Request(
    "REQ-1",
    "TYPE",
    datetime(2026, 1, 5, tzinfo=UTC),
    date(2025, 12, 1),
    ServiceDateStatus.CONFIRMED,
)


def record(
    name: str, kind: DocumentType, request_id: str | None, case: str | None = None
) -> Document:
    return Document(name, 1, kind, request_id, case, (Passage("p1", "Invented text."),))


INTAKE = record("INTAKE", DocumentType.INTAKE, "REQ-1")
CONFIRMATION = record("CONF", DocumentType.SERVICE_CONFIRMATION, "REQ-1")
POLICY_TEXT = record("POL", DocumentType.POLICY, None)


def test_all_required_evidence_is_complete() -> None:
    report = assess(
        REQUEST,
        [INTAKE, CONFIRMATION],
        [POLICY],
        [POLICY_TEXT],
        source_checked=True,
        visible_request_ids=set(),
    )
    assert report.complete


@pytest.mark.parametrize(
    ("checked", "kind"), [(True, GapKind.MISSING), (False, GapKind.NOT_CHECKED)]
)
def test_missing_and_not_checked_are_different(checked: bool, kind: GapKind) -> None:
    report = assess(
        REQUEST,
        [INTAKE],
        [POLICY],
        [POLICY_TEXT],
        source_checked=checked,
        visible_request_ids=set(),
    )
    assert [(g.item, g.kind) for g in report.gaps] == [("Service confirmation", kind)]


def test_leaving_out_an_extra_record_does_not_create_a_gap() -> None:
    extra = record("EXTRA", DocumentType.SERVICE_CONFIRMATION, "REQ-2")
    report = assess(
        REQUEST,
        [INTAKE, CONFIRMATION, extra],
        [POLICY],
        [POLICY_TEXT],
        source_checked=True,
        visible_request_ids={"REQ-2"},
    )
    assert report.complete
    assert extra not in report.used
    assert "REQ-2" in report.left_out[0].reason


def test_a_hidden_request_is_not_named() -> None:
    wrong = record("WRONG", DocumentType.SERVICE_CONFIRMATION, "REQ-SECRET")
    report = assess(
        REQUEST,
        [INTAKE, wrong],
        [POLICY],
        [POLICY_TEXT],
        source_checked=True,
        visible_request_ids={"REQ-1"},
    )
    assert "REQ-SECRET" not in repr(report.left_out) + repr(report.gaps)
    assert not report.complete


def test_an_unexplained_reference_is_never_used() -> None:
    unclear = record("UNCLEAR", DocumentType.SERVICE_CONFIRMATION, None, "CASE-1")
    report = assess(
        REQUEST,
        [INTAKE, unclear],
        [POLICY],
        [POLICY_TEXT],
        source_checked=True,
        visible_request_ids=set(),
    )
    assert unclear not in report.used
    assert report.left_out[0].reason_code == "REQUEST_UNRESOLVED"
    assert report.gaps[0].kind is GapKind.UNRESOLVED


@pytest.mark.parametrize(
    ("words", "disputed"),
    [
        ("Service date: 1 December 2025.", False),
        ("Issued on 3 December 2025. Service date: 1 December 2025.", False),
        ("Printed on 3 December 2025.", False),
        ("Service date: 2 December 2025.", True),
        ("Service date: 31 November 2025.", True),
        ("Service date: 01/12/2025.", True),
    ],
)
def test_a_confirmation_with_another_date_makes_the_date_disputed(
    words: str, disputed: bool
) -> None:
    kind = DocumentType.SERVICE_CONFIRMATION
    confirmation = Document("CONF", 1, kind, "REQ-1", None, (Passage("p1", words),))
    report = assess(
        REQUEST,
        [INTAKE, confirmation],
        [POLICY],
        [POLICY_TEXT],
        source_checked=True,
        visible_request_ids=set(),
    )
    assert (report.request.service_date is None) == disputed
    assert (report.policy.selected is None) == disputed
    assert [g.item for g in report.gaps] == (["Service date"] if disputed else [])
