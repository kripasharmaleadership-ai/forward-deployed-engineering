import json
from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import Engine, text

from asteria.adapters.synthetic import (
    SOURCE_NAME,
    NotResponding,
    SyntheticSource,
    build_source,
    load_items,
)
from asteria.config import Settings
from asteria.domain.evidence import GapKind
from asteria.errors import NotEvidenceError, NotFoundError, SourceUnavailableError
from asteria.services.evidence import EvidenceService
from asteria.services.sync import sync

MANIFEST = Path(__file__).parents[2] / "sample-data" / "manifest.json"
EXPECTED = json.loads(MANIFEST.read_text("utf-8"))["items"]
USERS = {"team-a": "nina", "team-b": "analyst-b"}


@pytest.fixture
def imported(db: Engine, settings: Settings) -> Engine:
    sync(db, build_source(settings.sample_data))
    return db


@pytest.mark.parametrize("case", EXPECTED, ids=[c["request_id"] for c in EXPECTED])
def test_each_request_matches_the_manifest(
    imported: Engine, evidence: EvidenceService, case: dict[str, Any]
) -> None:
    report = evidence.report(USERS[case["permitted_team"]], case["request_id"]).report
    chosen = report.policy.selected
    assert (chosen.label if chosen else None) == case["expected_policy"]
    assert {d.label for d in report.used} == set(case["expected_used"])
    assert {i.label: i.reason_code for i in report.left_out} == case["expected_left_out"]
    assert {g.item: g.kind.value for g in report.gaps} == case["expected_gaps"]
    assert report.complete == (not case["expected_gaps"])


def test_syn_017_wrong_request_date_does_not_fill_the_gap(
    imported: Engine, evidence: EvidenceService
) -> None:
    report = evidence.report("nina", "REQ-103").report
    assert report.request.service_date is None
    assert "15 December 2025" not in repr(report)  # the date in REC-302
    assert "20 December 2025" not in repr(report)  # the date in REC-501


def test_follow_one_passage_from_source_to_reader(
    imported: Engine, evidence: EvidenceService
) -> None:
    view = evidence.passage("nina", "REQ-104", "REC-402", 1, "p2")
    assert view.text == "Service date: 18 December 2025."
    assert (
        view.content_hash == json.loads(MANIFEST.read_text("utf-8"))["source_hashes"]["REC-402 v1"]
    )
    assert view.newer_version is None


@pytest.mark.parametrize(
    ("request_id", "document_id", "version"),
    [
        ("REQ-103", "REC-302", 1),
        ("REQ-103", "REC-501", 2),
        ("REQ-104", "REC-403", 1),
        ("REQ-104", "REC-102", 1),
        ("REQ-104", "POL-EVID", 2),
    ],
)
def test_a_permitted_record_can_still_be_refused_as_evidence(
    imported: Engine, evidence: EvidenceService, request_id: str, document_id: str, version: int
) -> None:
    with pytest.raises(NotEvidenceError):
        evidence.passage("nina", request_id, document_id, version, "p1")


@pytest.mark.parametrize(
    ("user", "request_id"),
    [
        ("nina", "REQ-201"),
        ("analyst-b", "REQ-104"),
        ("operator", "REQ-104"),
        ("nobody", "REQ-104"),
        ("nina", "REQ-999"),
    ],
)
def test_syn_008_refusal_is_the_same_as_not_found(
    imported: Engine, evidence: EvidenceService, user: str, request_id: str
) -> None:
    with pytest.raises(NotFoundError) as caught:
        evidence.report(user, request_id)
    assert caught.value.message == "This request was not found."
    with pytest.raises(NotFoundError) as caught:
        evidence.passage(user, request_id, "REC-902", 1, "p1")
    assert caught.value.message == "This request was not found."


def test_a_restricted_record_is_never_mentioned(
    imported: Engine, evidence: EvidenceService
) -> None:
    before = evidence.report("nina", "REQ-102").report
    with imported.begin() as connection:
        connection.execute(
            text("INSERT INTO evidence_candidates VALUES ('REQ-102', :source, 'REC-902', 'Test')"),
            {"source": SOURCE_NAME},
        )
    assert evidence.report("nina", "REQ-102").report == before
    with pytest.raises(NotFoundError) as caught:
        evidence.passage("nina", "REQ-102", "REC-902", 1, "p1")
    assert "REC-902" not in caught.value.message


def test_syn_006_outage_does_not_say_the_record_is_missing(
    db: Engine, evidence: EvidenceService, settings: Settings
) -> None:
    source = NotResponding(build_source(settings.sample_data))
    with pytest.raises(SourceUnavailableError):
        sync(db, source, sleep=lambda _: None)
    view = evidence.report("nina", "REQ-104")
    assert not view.source_checked
    assert {g.kind for g in view.report.gaps} == {GapKind.NOT_CHECKED}


def test_failed_refresh_keeps_stored_evidence(
    imported: Engine, evidence: EvidenceService, settings: Settings
) -> None:
    before = evidence.report("nina", "REQ-104")
    with pytest.raises(SourceUnavailableError):
        sync(imported, NotResponding(build_source(settings.sample_data)), sleep=lambda _: None)
    after = evidence.report("nina", "REQ-104")
    assert after.report == before.report
    assert not after.source_checked
    assert after.last_success_at == before.last_success_at


def test_syn_015_old_version_stays_and_the_new_one_is_shown(
    imported: Engine, evidence: EvidenceService, settings: Settings
) -> None:
    before = evidence.passage("nina", "REQ-104", "REC-402", 1, "p2")
    sync(imported, build_source(settings.sample_data, "new-version"))
    after = evidence.passage("nina", "REQ-104", "REC-402", 1, "p2")
    assert (after.text, after.content_hash) == (before.text, before.content_hash)
    assert after.newer_version == 2
    used = {d.label for d in evidence.report("nina", "REQ-104").report.used}
    assert "REC-402 v2" in used
    assert "REC-402 v1" not in used


def _with_change(settings: Settings, **change: Any) -> SyntheticSource:
    documents = load_items(settings.sample_data / "documents.json")
    old = next(d for d in documents if d["document_id"] == "REC-402")
    return SyntheticSource([*documents, {**old, "document_version": 2, **change}])


def test_a_correction_can_move_a_record_to_another_request(
    imported: Engine, evidence: EvidenceService, settings: Settings
) -> None:
    sync(imported, _with_change(settings, request_id="REQ-118"))
    report = evidence.report("nina", "REQ-104").report
    assert "Service confirmation" in {g.item for g in report.gaps}
    with pytest.raises(NotEvidenceError):
        evidence.passage("nina", "REQ-104", "REC-402", 1, "p2")


def test_access_follows_the_newest_version(
    imported: Engine, evidence: EvidenceService, settings: Settings
) -> None:
    sync(imported, _with_change(settings, team_id="team-b"))
    assert "REC-402" not in repr(evidence.report("nina", "REQ-104"))
    with pytest.raises(NotFoundError):
        evidence.passage("nina", "REQ-104", "REC-402", 1, "p2")
