"""Import documents: fetch a page, validate it, then store it and save our place together."""

import random
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import Engine
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from asteria.adapters.source import DocumentSource, SourceDocument, SourcePage, parse_page
from asteria.deadline import DeadlinePassed, within
from asteria.errors import (
    AsteriaError,
    ContentConflictError,
    SourceResponseError,
    SourceTimeoutError,
    SourceUnavailableError,
    SyncConflictError,
)
from asteria.storage.tables import PassageRow, SourceVersionRow, SyncStateRow
from asteria.telemetry import step

MAX_PAGES = 1000


@dataclass(frozen=True)
class RetryPolicy:
    """All times are in seconds. Nobody has agreed these values with a source owner."""

    attempts: int = 3
    base_delay: float = 0.5
    max_total_wait: float = 5.0  # Pauses between the attempts for one page.
    attempt_limit: float = 2.0  # Waiting for one answer.
    total_limit: float = 20.0  # The whole import, with every page, attempt, and pause.


@dataclass
class SyncResult:
    pages: int = 0
    added: int = 0
    already_stored: int = 0
    retries: int = 0


def sync(
    engine: Engine,
    source: DocumentSource,
    *,
    from_start: bool = False,
    retry: RetryPolicy | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> SyncResult:
    """Import everything after the saved place. A failure keeps the pages already stored."""
    policy = retry or RetryPolicy()
    with step("source.import"):
        return _import(engine, source, from_start, policy, sleep)


def _import(
    engine: Engine,
    source: DocumentSource,
    from_start: bool,
    policy: RetryPolicy,
    sleep: Callable[[float], None],
) -> SyncResult:
    result = SyncResult()
    ends = time.monotonic() + policy.total_limit
    saved = _start(engine, source.name)
    cursor = None if from_start else saved
    try:
        while True:
            page = parse_page(_fetch(source, cursor, policy, ends, sleep, result))
            if page.has_more and page.cursor == cursor:
                raise SourceResponseError("The document service did not move to the next page.")
            if result.pages >= MAX_PAGES:
                raise SourceResponseError("The document service sent too many pages.")
            with step("source.store"):
                added = _store(engine, source.name, page, expected_cursor=saved)
            result.pages += 1
            result.added += added
            result.already_stored += len(page.documents) - added
            cursor = saved = page.cursor
            if not page.has_more:
                break
    except AsteriaError as error:
        _finish(engine, source.name, failure_code=error.code)
        raise
    except Exception:
        _finish(engine, source.name, failure_code="INTERNAL")
        raise
    _finish(engine, source.name, failure_code=None)
    return result


def _fetch(
    source: DocumentSource,
    cursor: str | None,
    retry: RetryPolicy,
    ends: float,
    sleep: Callable[[float], None],
    result: SyncResult,
) -> str:
    """Retry only a source that did not respond. Other failures will not fix themselves."""
    waited = 0.0
    for attempt in range(1, retry.attempts + 1):
        try:
            return _ask(source, cursor, attempt, min(retry.attempt_limit, ends - time.monotonic()))
        except SourceUnavailableError:
            # Wait longer each time, by a random amount, so clients do not all retry together.
            delay = random.uniform(0.5, 1.0) * retry.base_delay * 2 ** (attempt - 1)  # noqa: S311
            if attempt == retry.attempts or waited + delay > retry.max_total_wait:
                raise
            if time.monotonic() + delay >= ends:
                raise
            sleep(delay)
            waited += delay
            result.retries += 1
    raise AssertionError("unreachable: attempts must be at least 1")


def _ask(source: DocumentSource, cursor: str | None, attempt: int, limit: float) -> str:
    """One attempt. A late answer is thrown away, because only the caller can store a page."""
    with step("source.fetch", attempt=attempt):
        if limit <= 0:
            raise SourceTimeoutError("The import took too long, so it was stopped.")
        try:
            return within(limit, lambda: source.fetch_page(cursor))
        except DeadlinePassed:
            raise SourceTimeoutError("The document service did not answer in time.") from None


def _start(engine: Engine, name: str) -> str | None:
    now = datetime.now(UTC)
    values = {"source_system": name, "last_result": "RUNNING", "last_attempt_at": now}
    statement = (
        insert(SyncStateRow)
        .values(values)
        .on_conflict_do_update(
            index_elements=["source_system"],
            set_={"last_result": "RUNNING", "last_attempt_at": now, "failure_code": None},
        )
        .returning(SyncStateRow.cursor)
    )
    with engine.begin() as connection:
        return connection.execute(statement).scalar_one()


def _store(engine: Engine, name: str, page: SourcePage, expected_cursor: str | None) -> int:
    """Store a page and our new place in one transaction, so neither can be saved alone."""
    with Session(engine) as session, session.begin():
        state = session.get_one(SyncStateRow, name, with_for_update=True)
        if state.cursor != expected_cursor:
            raise SyncConflictError("Another import is running.")
        added = sum(_store_document(session, name, document) for document in page.documents)
        state.cursor = page.cursor
    return added


def _store_document(session: Session, name: str, document: SourceDocument) -> bool:
    key = (name, document.document_id, document.document_version)
    existing = session.get(SourceVersionRow, key)
    if existing is not None:
        if existing.content_hash != document.content_hash:
            raise ContentConflictError(
                f"{document.document_id} v{document.document_version} is already stored "
                "with different content. The stored copy was kept."
            )
        return False
    session.add(
        SourceVersionRow(
            source_system=name,
            document_id=document.document_id,
            version=document.document_version,
            document_type=document.document_type.value,
            request_id=document.request_id,
            case_reference=document.case_reference,
            team_id=document.team_id,
            updated_at=document.updated_at,
            retrieved_at=datetime.now(UTC),
            content_hash=document.content_hash,
            passages=[
                PassageRow(passage_id=p.passage_id, position=n, text=p.text)
                for n, p in enumerate(document.passages, start=1)
            ],
        )
    )
    session.flush()
    return True


def _finish(engine: Engine, name: str, failure_code: str | None) -> None:
    with Session(engine) as session, session.begin():
        state = session.get_one(SyncStateRow, name)
        state.failure_code = failure_code
        state.last_result = "FAILED" if failure_code else "SUCCEEDED"
        if not failure_code:
            state.last_success_at = datetime.now(UTC)
