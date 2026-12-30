import json
from typing import Any

import pytest
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from asteria.adapters.synthetic import (
    AccessDenied,
    Edited,
    NotResponding,
    RepeatedPage,
    SyntheticSource,
    build_source,
    load_items,
)
from asteria.config import Settings
from asteria.errors import (
    ContentConflictError,
    SourceDeniedError,
    SourceResponseError,
    SourceUnavailableError,
    SyncConflictError,
)
from asteria.services.sync import RetryPolicy, sync
from asteria.storage.tables import PassageRow, SourceVersionRow, SyncStateRow


def no_wait(_: float) -> None:
    pass


@pytest.fixture
def documents(settings: Settings) -> list[dict[str, Any]]:
    return load_items(settings.sample_data / "documents.json")


def stored(db: Engine) -> int:
    with Session(db) as session:
        return session.scalar(select(func.count()).select_from(SourceVersionRow)) or 0


def state(db: Engine) -> SyncStateRow:
    with Session(db) as session:
        return session.scalars(select(SyncStateRow)).one()


def test_import_stores_every_document_once(db: Engine, documents: list[dict[str, Any]]) -> None:
    source = SyntheticSource(documents)
    assert sync(db, source).added == len(documents)
    again = sync(db, source, from_start=True)
    assert (again.added, again.already_stored) == (0, len(documents))
    assert stored(db) == len(documents)


def test_syn_007_repeated_pages_do_not_create_copies(
    db: Engine, documents: list[dict[str, Any]]
) -> None:
    result = sync(db, RepeatedPage(SyntheticSource(documents)))
    assert (result.added, result.already_stored) == (len(documents), len(documents))
    assert stored(db) == len(documents)


def test_same_text_in_two_documents_is_not_a_duplicate(
    db: Engine, documents: list[dict[str, Any]]
) -> None:
    copy = {**documents[3], "document_id": "REC-COPY"}
    sync(db, SyntheticSource([documents[3], copy]))
    assert stored(db) == 2


def test_syn_006_outage_is_retried_within_limits_then_reported(
    db: Engine, documents: list[dict[str, Any]]
) -> None:
    source = NotResponding(SyntheticSource(documents))
    waits: list[float] = []
    with pytest.raises(SourceUnavailableError):
        sync(db, source, retry=RetryPolicy(attempts=3), sleep=waits.append)
    assert source.calls == 3
    assert len(waits) == 2
    assert sum(waits) <= 5
    assert (state(db).last_result, state(db).failure_code) == ("FAILED", "SOURCE_UNAVAILABLE")


def test_total_waiting_time_has_a_limit(db: Engine, documents: list[dict[str, Any]]) -> None:
    waits: list[float] = []
    policy = RetryPolicy(attempts=50, base_delay=1.0, max_total_wait=5.0)
    with pytest.raises(SourceUnavailableError):
        sync(db, NotResponding(SyntheticSource(documents)), retry=policy, sleep=waits.append)
    assert 0 < sum(waits) <= 5


def test_short_outage_recovers(db: Engine, documents: list[dict[str, Any]]) -> None:
    result = sync(db, NotResponding(SyntheticSource(documents), failures=2), sleep=no_wait)
    assert (result.added, result.retries) == (len(documents), 2)


def test_denied_access_is_not_retried(db: Engine, documents: list[dict[str, Any]]) -> None:
    source = AccessDenied(SyntheticSource(documents))
    with pytest.raises(SourceDeniedError):
        sync(db, source, sleep=no_wait)
    assert source.calls == 1
    assert stored(db) == 0


def test_a_bad_page_is_not_stored_and_the_import_can_continue_later(
    db: Engine, documents: list[dict[str, Any]]
) -> None:
    def break_one(document: dict[str, Any]) -> dict[str, Any]:
        bad = document["document_id"] == documents[7]["document_id"]
        return {**document, "document_version": "one"} if bad else document

    source = SyntheticSource(documents)
    with pytest.raises(SourceResponseError):
        sync(db, Edited(source, break_one))
    # Page 1 was stored. Nothing from page 2 was stored, and our place was not moved past it.
    assert stored(db) == 5
    assert state(db).cursor == "after:5"

    assert sync(db, source).added == len(documents) - 5
    assert stored(db) == len(documents)
    assert state(db).last_result == "SUCCEEDED"


def test_reused_version_with_new_content_stops_and_keeps_the_original(
    db: Engine, settings: Settings
) -> None:
    sync(db, build_source(settings.sample_data))
    with pytest.raises(ContentConflictError):
        sync(db, build_source(settings.sample_data, "changed-content"), from_start=True)
    with Session(db) as session:
        text = session.scalars(
            select(PassageRow.text).where(
                PassageRow.document_id == "REC-402", PassageRow.passage_id == "p2"
            )
        ).one()
    assert text == "Service date: 18 December 2025."


def test_two_imports_at_once_do_not_move_each_others_place(
    db: Engine, documents: list[dict[str, Any]]
) -> None:
    class Interrupted(SyntheticSource):
        started = False

        def fetch_page(self, cursor: str | None) -> str:
            raw = super().fetch_page(cursor)
            if not self.started:
                self.started = True
                sync(db, SyntheticSource(documents))  # another import finishes first
            return raw

    with pytest.raises(SyncConflictError):
        sync(db, Interrupted(documents))
    assert stored(db) == len(documents)


def test_a_source_that_never_moves_forward_is_stopped(
    db: Engine, documents: list[dict[str, Any]]
) -> None:
    class Stuck(SyntheticSource):
        def fetch_page(self, cursor: str | None) -> str:
            first = json.loads(super().fetch_page(None))
            return json.dumps({**first, "has_more": True})

    with pytest.raises(SourceResponseError):
        sync(db, Stuck(documents))
    assert stored(db) == 5
