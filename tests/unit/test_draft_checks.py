"""A draft provider is not trusted. Each case breaks one rule in an otherwise valid draft."""

import json
from datetime import UTC, date, datetime
from typing import Any

import pytest

from asteria.adapters.mock_provider import MockProvider
from asteria.domain.draft import check_draft, context_for
from asteria.domain.models import DocumentType, ServiceDateStatus
from asteria.domain.packet import PassageCopy, Snapshot, SourceCopy
from asteria.errors import OutputValidationError

INTAKE = "Request REQ-104 was received on 27 February 2026."
SERVICE = "Service date: 18 December 2025."
POLICY = "This version applies to services from 1 January 2025 to 31 December 2025."


def _source(document_id: str, kind: DocumentType, *texts: str) -> SourceCopy:
    passages = tuple(PassageCopy(passage_id=f"p{n}", text=t) for n, t in enumerate(texts, 1))
    return SourceCopy(
        document_id=document_id, version=1, document_type=kind, content_hash="x", passages=passages
    )


def _snapshot(**change: Any) -> Snapshot:
    values: dict[str, Any] = {
        "request_id": "REQ-104",
        "request_type": "EVIDENCE_REVIEW",
        "received_on": date(2026, 2, 27),
        "service_date": date(2025, 12, 18),
        "service_date_status": ServiceDateStatus.CONFIRMED,
        "policy": "POL-EVID v1",
        "policy_reason": "It covers the service date.",
        "sources": (
            _source("REC-401", DocumentType.INTAKE, INTAKE),
            _source("REC-402", DocumentType.SERVICE_CONFIRMATION, SERVICE),
            _source("POL-EVID", DocumentType.POLICY, POLICY),
        ),
        "exclusions": (),
        "gaps": (),
        "source_checked": True,
        "source_checked_at": datetime(2026, 3, 6, tzinfo=UTC),
    }
    return Snapshot(**{**values, **change})


def _unknown_date() -> Snapshot:
    return _snapshot(
        service_date=None,
        service_date_status=ServiceDateStatus.UNKNOWN,
        policy=None,
        sources=(_source("REC-401", DocumentType.INTAKE, INTAKE),),
    )


def _claim(statement: str, document_id: str, quote: str) -> dict[str, Any]:
    citation = {"document_id": document_id, "version": 1, "passage_id": "p1", "quote": quote}
    return {"statement": statement, "citations": [citation]}


GOOD_POLICY = _claim("POL-EVID v1 applies.", "POL-EVID", POLICY)


def _reason(draft: Any, snapshot: Snapshot) -> str:
    with pytest.raises(OutputValidationError) as caught:
        check_draft(draft if isinstance(draft, str) else json.dumps(draft), snapshot)
    return caught.value.reason


def test_the_mock_draft_passes_and_explains_the_policy() -> None:
    snapshot = _snapshot()
    claims = check_draft(MockProvider().generate(context_for(snapshot)), snapshot)
    assert [(c.statement, c.citations[0].label) for c in claims] == [
        ("The request was received on 27 February 2026.", "REC-401 v1"),
        ("The service took place on 18 December 2025.", "REC-402 v1"),
        (
            "POL-EVID v1 applies because it covers the service date, 18 December 2025.",
            "POL-EVID v1",
        ),
    ]


def test_an_unknown_date_is_not_mentioned_by_the_mock() -> None:
    snapshot = _unknown_date()
    claims = check_draft(MockProvider().generate(context_for(snapshot)), snapshot)
    assert [c.statement for c in claims] == ["The request was received on 27 February 2026."]


@pytest.mark.parametrize(
    ("claim", "reason"),
    [
        (_claim("Received.", "REC-999", INTAKE), "UNKNOWN_CITATION"),
        (_claim("Received.", "REC-401", INTAKE.replace("27", "26")), "QUOTE_MISMATCH"),
        (_claim("Received.", "REC-401", "  "), "QUOTE_MISMATCH"),
        (_claim("  ", "REC-401", INTAKE), "BAD_STRUCTURE"),
        # The quote is real, but the received date is not the service date.
        (_claim("The service took place on 27 February 2026.", "REC-401", INTAKE), "WRONG_DATE"),
        (_claim("The service took place on 2026-02-27.", "REC-401", INTAKE), "WRONG_DATE"),
        (_claim("The service was on February 27, 2026.", "REC-401", INTAKE), "WRONG_DATE"),
        (_claim("It was received on 18 December 2025.", "REC-402", SERVICE), "WRONG_DATE"),
        (_claim("It happened on 31 February 2026.", "REC-401", INTAKE), "WRONG_DATE"),
        (_claim("The service was on 27/02/2026.", "REC-401", INTAKE), "WRONG_DATE"),
        (_claim("The service was on 27 Feb 2026.", "REC-401", INTAKE), "WRONG_DATE"),
        (_claim("The service was on the 27th of February 2026.", "REC-401", INTAKE), "WRONG_DATE"),
        (_claim("The claim should be approved.", "REC-402", SERVICE), "CLAIM_DECISION"),
        (_claim("This person is not eligible.", "REC-402", SERVICE), "CLAIM_DECISION"),
        (_claim("POL-EVID v2 applies.", "POL-EVID", POLICY), "WRONG_POLICY"),
        (_claim("POL-EVID v1 applies.", "REC-401", INTAKE), "WRONG_POLICY"),
    ],
)
def test_one_broken_statement_rejects_the_whole_draft(claim: dict[str, Any], reason: str) -> None:
    check_draft(json.dumps({"claims": [GOOD_POLICY]}), _snapshot())
    assert _reason({"claims": [GOOD_POLICY, claim]}, _snapshot()) == reason


def test_a_received_date_cannot_fill_an_unknown_service_date() -> None:
    claim = _claim("The service took place on 27 February 2026.", "REC-401", INTAKE)
    assert _reason({"claims": [claim]}, _unknown_date()) == "WRONG_DATE"


@pytest.mark.parametrize(
    "draft",
    [
        "I cannot help with that.",
        '{"claims": [',
        {"claims": [GOOD_POLICY], "decision": "APPROVED"},
        {"claims": [{**GOOD_POLICY, "action": "send"}]},
        {"claims": [{"statement": "No source.", "citations": []}]},
        {"claims": [GOOD_POLICY] * 21},
        {"claims": [{**GOOD_POLICY, "statement": "x" * 501}]},
    ],
)
def test_bad_structure_and_extra_fields_are_refused(draft: Any) -> None:
    assert _reason(draft, _snapshot()) == "BAD_STRUCTURE"


def test_the_policy_passage_cannot_be_left_out() -> None:
    """Friday's demonstration showed a packet like this. The application must stop it."""
    claims = [_claim("The request was received on 27 February 2026.", "REC-401", INTAKE)]
    assert _reason({"claims": claims}, _snapshot()) == "POLICY_NOT_EXPLAINED"


def test_an_empty_draft_is_refused_when_there_is_evidence() -> None:
    assert _reason({"claims": []}, _unknown_date()) == "EMPTY_DRAFT"


def test_checks_stop_short_of_meaning() -> None:
    """A known limit: the quote is real, but it does not support the sentence. A person must see."""
    claim = _claim("The intake team has finished its work.", "REC-401", INTAKE)
    assert len(check_draft(json.dumps({"claims": [GOOD_POLICY, claim]}), _snapshot())) == 2
