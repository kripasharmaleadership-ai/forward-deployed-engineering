"""Operations: waiting has an end, outages are honest, and timing records hold no content."""

import io
import json
import threading
import time
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text

from asteria import telemetry
from asteria.adapters.mock_provider import DelayedMock, MockProvider
from asteria.adapters.synthetic import SIMULATIONS, SlowToAnswer, build_source
from asteria.cli import main
from asteria.config import Settings
from asteria.domain.draft import DraftContext
from asteria.errors import ProviderUnavailableError, SourceTimeoutError, SourceUnavailableError
from asteria.main import create_app
from asteria.services.evidence import EvidenceService
from asteria.services.packets import PacketService
from asteria.services.status import read_status
from asteria.services.sync import RetryPolicy, sync
from asteria.storage.database import open_engine

BASE = "http://127.0.0.1:8000"
API = "/api/v1"
MARKER = "marker-9c41"  # Harmless text that must not appear in a timing record.


def _as(user: str, key: str = "a-new-action") -> dict[str, str]:
    return {"X-Practice-User": user, "Idempotency-Key": key}


def _one(engine: Engine, query: str) -> Any:
    with engine.connect() as connection:
        return connection.scalar(text(query))


# OPS01: waiting has an end


def test_ops01_a_slow_source_is_given_up_and_its_late_answer_is_not_stored(
    db: Engine, settings: Settings
) -> None:
    source = SlowToAnswer(build_source(settings.sample_data), seconds=0.4)
    started = time.monotonic()
    with pytest.raises(SourceTimeoutError):
        sync(db, source, retry=RetryPolicy(attempts=2, base_delay=0.01, attempt_limit=0.1))
    assert time.monotonic() - started < 0.4
    time.sleep(0.5)  # Both abandoned calls have answered by now.
    assert source.answered == 2
    assert _one(db, "SELECT count(*) FROM source_versions") == 0
    assert _one(db, "SELECT last_result || ' ' || failure_code FROM sync_state") == (
        "FAILED SOURCE_TIMEOUT"
    )


def test_ops01_the_whole_import_has_a_limit_too(db: Engine, settings: Settings) -> None:
    """Each page is quick enough alone, but together they are not."""
    source = SlowToAnswer(build_source(settings.sample_data), seconds=0.15)
    with pytest.raises(SourceTimeoutError):
        sync(db, source, retry=RetryPolicy(attempt_limit=1.0, total_limit=0.25))
    stored = _one(db, "SELECT count(*) FROM source_versions")
    assert 0 < stored < 20
    # The pages already stored were kept, and a later import continues after them.
    assert sync(db, build_source(settings.sample_data)).added == 20 - stored


class Waiting(MockProvider):
    """Answers only when the test allows it."""

    def __init__(self) -> None:
        self.go = threading.Event()

    def generate(self, context: DraftContext) -> str:
        self.go.wait(5)
        return super().generate(context)


def test_ops01_a_slow_draft_ends_and_its_late_answer_is_not_saved(stocked: Engine) -> None:
    provider = Waiting()
    evidence = EvidenceService(stocked, "synthetic-documents")
    packets = PacketService(stocked, evidence, provider, draft_limit=0.1)
    with pytest.raises(ProviderUnavailableError):
        packets.draft("nina", "REQ-104", key="a-new-action")
    provider.go.set()
    time.sleep(0.2)
    assert _one(stocked, "SELECT count(*) FROM packets") == 0
    assert _one(stocked, "SELECT status || ' ' || failure_code FROM generation_attempts") == (
        "FAILED PROVIDER_UNAVAILABLE"
    )
    assert read_status(stocked, "synthetic-documents").failed_drafts == "1 PROVIDER_UNAVAILABLE"
    # The same action can be tried again.
    assert packets.draft("nina", "REQ-104", key="a-new-action").revision == 1


def test_ops01_a_delayed_mock_says_what_it_is(stocked: Engine) -> None:
    with TestClient(create_app(stocked, DelayedMock(0.05, every=1)), base_url=BASE) as client:
        draft = client.post(f"{API}/requests/REQ-104/drafts", json={}, headers=_as("nina")).json()
        url = f"{API}/packets/{draft['packet_id']}/revisions/1"
        assert client.get(url, headers=_as("nina")).json()["provider_mode"] == "mock-delayed"


# OPS02: the database stops, or returns


@pytest.fixture
def own_engine(stocked: Engine) -> Iterator[Engine]:
    """An engine with its own connections, which a test may break."""
    engine = open_engine(stocked.url)
    yield engine
    engine.dispose()


def test_ops02_a_restarted_database_costs_no_user_a_request(
    own_engine: Engine, stocked: Engine
) -> None:
    with TestClient(create_app(own_engine), base_url=BASE) as client:
        url = f"{API}/requests/REQ-104"
        assert client.get(url, headers=_as("nina")).status_code == 200
        with stocked.begin() as connection:  # What a restart does to the saved connections.
            connection.execute(
                text(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE datname = current_database() AND pid <> pg_backend_pid()"
                )
            )
        assert client.get(url, headers=_as("nina")).status_code == 200


@pytest.fixture
def no_database() -> Iterator[TestClient]:
    url = "postgresql+psycopg://nobody:x@127.0.0.1:1/none"
    engine = create_engine(url, connect_args={"connect_timeout": 1})
    # Without the lifespan, because the application was already running when the database stopped.
    yield TestClient(create_app(engine), base_url=BASE, raise_server_exceptions=False)
    engine.dispose()


@pytest.mark.parametrize("path", [f"{API}/requests/REQ-104", "/requests/REQ-104"])
def test_ops02_an_outage_says_to_look_before_repeating(no_database: TestClient, path: str) -> None:
    answer = no_database.get(path, headers=_as("nina"))
    assert answer.status_code == 503
    assert "check what was saved" in answer.text
    assert "127.0.0.1:1" not in answer.text


def test_ops02_live_and_ready_answer_different_questions(no_database: TestClient) -> None:
    assert no_database.get("/health/live").status_code == 200
    assert no_database.get("/health/ready").status_code == 503


# OPS03: a green light that answers Nina's question


@pytest.fixture
def commands(database: Engine, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ASTERIA_DB_NAME", str(database.url.database))


def test_ops03_status_separates_the_database_from_the_source(
    db: Engine, commands: None, settings: Settings, capsys: pytest.CaptureFixture[str]
) -> None:
    sync(db, build_source(settings.sample_data))
    assert main(["status"]) == 0
    assert "Documents:   checked" in capsys.readouterr().out
    with pytest.raises(SourceUnavailableError):
        sync(db, build_source(settings.sample_data, "outage"), sleep=lambda _: None)
    assert main(["status"]) == 1
    output = capsys.readouterr().out
    assert "Database:    ready" in output
    assert "NOT CHECKED. The last import stopped: SOURCE_UNAVAILABLE" in output
    assert "REQ-" not in output


def test_ops03_ready_stays_green_when_only_the_source_is_down(
    stocked: Engine, settings: Settings
) -> None:
    """This is on purpose: a restart cannot repair a source, and saved work is still useful."""
    with pytest.raises(SourceUnavailableError):
        sync(stocked, build_source(settings.sample_data, "outage"), sleep=lambda _: None)
    with TestClient(create_app(stocked), base_url=BASE) as client:
        assert client.get("/health/ready").status_code == 200
        detail = client.get(f"{API}/requests/REQ-104", headers=_as("nina")).json()
        assert detail["source_checked"] is False
        page = client.get("/requests/REQ-104", headers=_as("nina")).text
        assert "The last check did not finish" in page


# OPS04: timing records without content


@pytest.fixture
def lines() -> Iterator[io.StringIO]:
    out = io.StringIO()
    telemetry.start("stdout", out=out)
    yield out
    telemetry.stop()


def _records(out: io.StringIO) -> list[dict[str, Any]]:
    telemetry.flush()
    return [json.loads(line) for line in out.getvalue().splitlines()]


def test_ops04_one_reference_connects_the_answer_and_its_steps(
    stocked: Engine, lines: io.StringIO
) -> None:
    with TestClient(create_app(stocked), base_url=BASE) as client:
        answer = client.post(f"{API}/requests/REQ-104/drafts", json={}, headers=_as("nina"))
    trace = answer.headers["X-Trace-Id"]
    spans = [r for r in _records(lines) if r.get("trace_id") == trace]
    assert {"http.request", "evidence.assess", "draft.generate", "draft.save"} <= {
        s["name"] for s in spans
    }
    root = next(s for s in spans if s["name"] == "http.request")
    assert root["http.route"] == f"{API}/requests/{{request_id}}/drafts"
    assert root["http.response.status_code"] == 201
    assert all(s["duration_ms"] <= root["duration_ms"] for s in spans)
    assert _one(stocked, "SELECT trace_id FROM audit_events") == trace


def test_ops04_records_hold_no_content_names_or_ids(stocked: Engine, lines: io.StringIO) -> None:
    class Broken(MockProvider):
        def generate(self, context: DraftContext) -> str:
            raise RuntimeError(MARKER)

    with TestClient(create_app(stocked), base_url=BASE) as client:
        draft = client.post(f"{API}/requests/REQ-104/drafts", json={}, headers=_as("nina")).json()
        note = {"expected_change": draft["change"], "analyst_note": MARKER}
        url = f"{API}/packets/{draft['packet_id']}"
        client.patch(f"{url}/draft", json=note, headers=_as("nina"))
        client.get(f"{API}/requests/{MARKER}?after={MARKER}", headers=_as(MARKER))
        client.get(f"/{MARKER}", headers=_as("nina"))
        client.get(url + "/revisions/1", headers={**_as("nina"), "traceparent": f"00-{MARKER}"})
    with TestClient(create_app(stocked, Broken()), base_url=BASE) as client:
        broken = client.post(f"{API}/requests/REQ-103/drafts", json={}, headers=_as("nina"))
        assert broken.status_code == 500
    records = _records(lines)
    assert any(r.get("error.code") == "INTERNAL" for r in records)
    written = lines.getvalue()
    for private in (MARKER, "nina", "REQ-10", "REC-", draft["packet_id"], "December", "password"):
        assert private not in written
    allowed = telemetry.ALLOWED | telemetry.FIELDS
    assert {key for r in records for key in r} <= allowed


def test_ops04_a_field_that_nobody_allowed_is_left_out(lines: io.StringIO) -> None:
    with telemetry.step("draft.generate", attempt=1, analyst_note=MARKER):
        pass
    assert _records(lines)[0]["attempt"] == 1
    assert MARKER not in lines.getvalue()


def test_ops04_measurements_have_few_labels(stocked: Engine, lines: io.StringIO) -> None:
    with TestClient(create_app(stocked), base_url=BASE) as client:
        for number in range(30):
            client.get(f"{API}/requests/REQ-{number}", headers=_as(f"user-{number}"))
            client.get(f"/no-such-page-{number}", headers=_as("nina"))
    counts = [r for r in _records(lines) if r["kind"] == "metric"]
    assert {r["http.route"] for r in counts} == {f"{API}/requests/{{request_id}}", "unmatched"}
    assert not any("trace_id" in r for r in counts)


class Full(io.StringIO):
    def write(self, _: str) -> int:
        raise OSError("no space left")


def test_ops04_a_broken_destination_does_not_break_the_work(
    stocked: Engine, caplog: pytest.LogCaptureFixture
) -> None:
    telemetry.start("stdout", out=Full())
    try:
        with TestClient(create_app(stocked), base_url=BASE) as client:
            url = f"{API}/requests/REQ-104/drafts"
            assert client.post(url, json={}, headers=_as("nina")).status_code == 201
        telemetry.flush()
        assert "timing records were lost: OSError" in caplog.text
    finally:
        telemetry.stop()


def test_every_simulation_has_a_description_and_works(settings: Settings) -> None:
    for name in SIMULATIONS:
        assert build_source(settings.sample_data, name).name == "synthetic-documents"
