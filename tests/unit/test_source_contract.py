import json
from typing import Any

import pytest
from pydantic import ValidationError

from asteria.adapters.source import SourceDocument, parse_page
from asteria.adapters.synthetic import load_items
from asteria.config import Settings
from asteria.errors import ConfigurationError, SourceResponseError

GOOD: dict[str, Any] = {
    "document_id": "REC-1",
    "document_version": 1,
    "document_type": "intake",
    "request_id": "REQ-1",
    "team_id": "team-a",
    "updated_at": "2026-01-01T09:00:00Z",
    "passages": [{"passage_id": "p1", "text": "Invented text."}],
}


def page(document: dict[str, Any]) -> str:
    return json.dumps({"documents": [document], "cursor": "after:1", "has_more": False})


def test_a_good_document_is_accepted() -> None:
    assert parse_page(page(GOOD)).documents[0].document_id == "REC-1"


@pytest.mark.parametrize(
    "change",
    [
        {"document_version": "1"},
        {"document_version": 0},
        {"document_version": None},
        {"document_type": "invoice"},
        {"request_id": ""},
        {"request_id": "  "},
        {"team_id": None},
        {"updated_at": "2026-01-01T09:00:00"},
        {"passages": []},
        {"passages": [{"passage_id": "p1", "text": "   "}]},
        {"passages": [{"passage_id": "p1", "text": "a"}, {"passage_id": "p1", "text": "b"}]},
        {"new_field": "surprise"},
    ],
)
def test_a_document_that_breaks_the_agreement_is_rejected(change: dict[str, Any]) -> None:
    with pytest.raises(SourceResponseError):
        parse_page(page({**GOOD, **change}))


@pytest.mark.parametrize("raw", ["", "not json", "[]", "{}"])
def test_a_broken_page_is_rejected(raw: str) -> None:
    with pytest.raises(SourceResponseError):
        parse_page(raw)


def test_the_error_names_the_field_but_not_the_value() -> None:
    with pytest.raises(SourceResponseError) as caught:
        parse_page(page({**GOOD, "document_type": "private-value"}))
    assert "document_type" in caught.value.message
    assert "private-value" not in caught.value.message


def test_a_missing_request_number_is_allowed_but_stays_empty() -> None:
    document = {k: v for k, v in GOOD.items() if k != "request_id"} | {"case_reference": "CASE-1"}
    assert parse_page(page(document)).documents[0].request_id is None


def test_hash_depends_on_content_and_not_on_layout_or_update_time() -> None:
    first = SourceDocument.model_validate_json(json.dumps(GOOD))
    later = {**dict(reversed(GOOD.items())), "updated_at": "2026-02-01T09:00:00Z"}
    moved = {**GOOD, "request_id": "REQ-2"}
    assert SourceDocument.model_validate_json(json.dumps(later, indent=4)).content_hash == (
        first.content_hash
    )
    assert SourceDocument.model_validate_json(json.dumps(moved)).content_hash != first.content_hash


def test_sample_documents_match_the_hashes_in_the_manifest(settings: Settings) -> None:
    manifest = json.loads((settings.sample_data / "manifest.json").read_text("utf-8"))
    items = [
        item
        for name in ("documents.json", "documents-new-version.json")
        for item in load_items(settings.sample_data / name)
    ]
    documents = [SourceDocument.model_validate_json(json.dumps(i)) for i in items]
    actual = {f"{d.document_id} v{d.document_version}": d.content_hash for d in documents}
    assert actual == manifest["source_hashes"]


def test_every_sample_file_says_it_is_synthetic(settings: Settings) -> None:
    for path in settings.sample_data.glob("*.json"):
        assert load_items(path)


def test_settings_refuse_a_remote_database_and_an_empty_password() -> None:
    with pytest.raises(ConfigurationError):
        Settings(db_password="", _env_file=None).database_url()
    with pytest.raises(ConfigurationError):
        Settings(
            db_host="db.example.invalid",
            db_password="x",  # noqa: S106
        ).database_url()


def test_the_password_is_not_printed() -> None:
    settings = Settings(db_password="do-not-print")  # noqa: S106
    assert "do-not-print" not in repr(settings) + str(settings.database_url())


def test_hosted_mode_does_not_start(monkeypatch: pytest.MonkeyPatch) -> None:
    """The practice users are not a sign-in, so there is no setting that allows hosting."""
    monkeypatch.setenv("ASTERIA_ENVIRONMENT", "production")
    with pytest.raises(ValidationError):
        Settings()
