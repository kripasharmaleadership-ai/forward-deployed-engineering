"""Access, history, and logs. Denials are checked in the answer and in the stored data."""

import logging
from collections.abc import Iterator
from concurrent.futures import Future, ThreadPoolExecutor, wait
from typing import Any

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.exc import OperationalError

from asteria.errors import AsteriaError, ForbiddenActionError, NotFoundError
from asteria.main import create_app
from asteria.services.follow_ups import FollowUpOutcome, FollowUpService
from asteria.services.packets import Outcome, PacketService
from asteria.storage.tables import Base
from asteria.web import pages

BASE = "http://127.0.0.1:8000"
MARKER = "marker-7f3a"  # Harmless text that must not appear in a denial or a log.
KEY = "a-new-action"


def _run(engine: Engine, statement: str) -> None:
    with engine.begin() as connection:
        connection.execute(text(statement))


def _rows(engine: Engine, query: str) -> list[tuple[Any, ...]]:
    with engine.connect() as connection:
        return [tuple(row) for row in connection.execute(text(query))]


def _state(engine: Engine) -> dict[str, Any]:
    """Every stored row, except the list of refusals."""
    names = [t.name for t in Base.metadata.sorted_tables if t.name != "refusals"]
    return {n: sorted(map(str, _rows(engine, f"SELECT * FROM {n}"))) for n in names}  # noqa: S608


def _submit(packets: PacketService, user: str, change: int | None = None) -> Outcome:
    draft = packets.draft(user, "REQ-104", key=f"draft-{change}", expected_change=change)
    return packets.submit(
        user, draft.packet_id, key="submit", expected_change=draft.change, acknowledged_gaps=[]
    )


def _approved(service: FollowUpService) -> FollowUpOutcome:
    gap = service.for_request("nina", "REQ-103").gaps[0]
    item = service.propose("nina", "REQ-103", key="propose", gap_id=gap.gap_id)
    shown = service.one("nina", item.follow_up_id)
    return service.approve("nina", item.follow_up_id, key="approve", version=1, digest=shown.digest)


def _record(service: FollowUpService, item: FollowUpOutcome, user: str = "nina") -> FollowUpOutcome:
    return service.enqueue(user, item.follow_up_id, key="record", version=item.version)


# SEC01: another person reviews


def test_sec01_nobody_reviews_a_packet_that_they_submitted(
    packets: PacketService, stocked: Engine
) -> None:
    sent = _submit(packets, "nina")
    _run(stocked, "UPDATE principals SET role = 'reviewer' WHERE principal_id = 'nina'")
    before = _state(stocked)
    for outcome in ("REVIEWED", "RETURNED"):
        with pytest.raises(ForbiddenActionError) as stopped:
            packets.review(
                "nina",
                sent.packet_id,
                key=f"own-{outcome}",
                revision=1,
                outcome=outcome,  # type: ignore[arg-type]
                reason="x",
            )
        assert "another reviewer" in stopped.value.next_action
    assert _state(stocked) == before
    done = packets.review(
        "reviewer-a", sent.packet_id, key="review", revision=1, outcome="REVIEWED"
    )
    assert done.lifecycle == "REVIEWED"


def test_sec01_an_earlier_submission_counts_too(packets: PacketService, stocked: Engine) -> None:
    first = _submit(packets, "nina")
    back = packets.review(
        "reviewer-a", first.packet_id, key="back", revision=1, outcome="RETURNED", reason="x"
    )
    second = _submit(packets, "analyst-a", back.change)
    _run(stocked, "UPDATE principals SET role = 'reviewer' WHERE principal_id = 'nina'")
    with pytest.raises(ForbiddenActionError):
        packets.review("nina", second.packet_id, key="own", revision=2, outcome="REVIEWED")


# SEC02: whichever is saved first wins


@pytest.mark.parametrize("user", ["nina", "analyst-a"])
def test_sec02_a_removal_that_is_saved_first_stops_the_record(
    follow_ups: FollowUpService, stocked: Engine, user: str
) -> None:
    item = _approved(follow_ups)
    with ThreadPoolExecutor(1) as pool:
        with stocked.begin() as removal:
            removal.execute(
                text("UPDATE principals SET role = 'reviewer' WHERE principal_id = 'nina'")
            )
            attempt: Future[FollowUpOutcome] = pool.submit(_record, follow_ups, item, user)
            wait([attempt], timeout=1)
            waited = not attempt.done()
        # The removal is saved here, before the record can finish.
        with pytest.raises(AsteriaError):
            attempt.result(timeout=10)
    assert waited
    assert _rows(stocked, "SELECT count(*) FROM queue_items") == [(0,)]


@pytest.mark.parametrize("user", ["nina", "analyst-a"])
def test_sec02_a_removal_waits_for_a_record_that_was_already_checked(
    follow_ups: FollowUpService,
    stocked: Engine,
    monkeypatch: pytest.MonkeyPatch,
    user: str,
) -> None:
    item = _approved(follow_ups)
    check = FollowUpService._recheck_approver
    waited = []

    def check_then_remove(self: FollowUpService, *args: Any) -> None:
        check(self, *args)
        try:
            with stocked.begin() as removal:
                removal.execute(text("SET LOCAL lock_timeout = '300ms'"))
                removal.execute(
                    text("UPDATE principals SET role = 'reviewer' WHERE principal_id = 'nina'")
                )
            waited.append(False)
        except OperationalError:
            waited.append(True)

    monkeypatch.setattr(FollowUpService, "_recheck_approver", check_then_remove)
    _record(follow_ups, item, user)
    assert waited == [True]


# SEC03: a repeated action still checks today's access


@pytest.mark.parametrize("change", ["role = 'reviewer'", "team_ids = '{team-b}'"])
def test_sec03_a_retry_after_losing_access_shows_nothing(
    follow_ups: FollowUpService, stocked: Engine, change: str
) -> None:
    item = _approved(follow_ups)
    done = _record(follow_ups, item)
    _run(stocked, f"UPDATE principals SET {change} WHERE principal_id = 'nina'")  # noqa: S608
    with pytest.raises((ForbiddenActionError, NotFoundError)) as stopped:
        _record(follow_ups, item)
    assert str(done.queue_item_id) not in f"{stopped.value.message}{stopped.value.next_action}"
    assert _rows(stocked, "SELECT count(*) FROM queue_items") == [(1,)]


# SEC04: the history says what each action was about


def test_sec04_history_names_the_follow_up_and_its_version(
    follow_ups: FollowUpService, packets: PacketService, stocked: Engine
) -> None:
    packet = packets.draft("nina", "REQ-103", key="draft")
    item = _approved(follow_ups)
    new = follow_ups.edit(
        "analyst-a", item.follow_up_id, expected_change=item.change, body="Which request?"
    )
    shown = follow_ups.one("nina", item.follow_up_id)
    again = follow_ups.approve(
        "nina", item.follow_up_id, key="approve-2", version=new.version, digest=shown.digest
    )
    done = _record(follow_ups, again, "analyst-a")
    follow_ups.cancel("nina", item.follow_up_id, key="cancel", expected_change=done.change)
    events = packets.history("nina", packet.packet_id).model_dump()["events"][1:]
    assert {e.get("follow_up_id") for e in events} == {item.follow_up_id}
    assert [(e["actor_id"], e["follow_up_version"]) for e in events] == [
        ("nina", 1),
        ("nina", 1),
        ("analyst-a", 2),
        ("nina", 2),
        ("analyst-a", 2),
        ("nina", 2),
    ]


# Routes


@pytest.fixture
def client(stocked: Engine) -> Iterator[TestClient]:
    with TestClient(create_app(stocked), base_url=BASE) as client:
        yield client


@pytest.fixture
def work(
    stocked: Engine, packets: PacketService, follow_ups: FollowUpService
) -> tuple[str, FollowUpOutcome]:
    """Team A has a submitted packet and an approved follow-up. Both contain the marker."""
    _run(stocked, f"UPDATE passages SET text = text || ' {MARKER}'")  # noqa: S608
    draft = packets.draft("nina", "REQ-104", key="draft")
    noted = packets.save_note(
        "nina", draft.packet_id, expected_change=draft.change, note=f"Note {MARKER}"
    )
    packets.submit(
        "nina", draft.packet_id, key="submit", expected_change=noted.change, acknowledged_gaps=[]
    )
    return draft.packet_id, _approved(follow_ups)


def _page_calls(packet_id: str, item: FollowUpOutcome) -> list[tuple[str, str, str, Any]]:
    """Every page that shows or changes a team's work: method, route, address, and form."""
    packet, follow_up = "/packets/{packet_id}", "/follow-ups/{follow_up_id}"
    key = {"key": KEY}
    one = {**key, "expected_change": 1}
    record = {**one, "document_id": "REC-401", "version": 1, "use": "no", "reason": "x"}
    rows: list[tuple[str, str, Any]] = [
        ("GET", "/requests/{request_id}", None),
        ("POST", "/requests/{request_id}/draft", key),
        ("GET", "/requests/{request_id}/follow-ups", None),
        ("POST", "/requests/{request_id}/follow-ups", {**key, "gap_id": "x"}),
        ("GET", packet, None),
        ("GET", f"{packet}/history", None),
        ("POST", f"{packet}/note", {"expected_change": 1, "analyst_note": "x"}),
        ("POST", f"{packet}/records", record),
        ("POST", f"{packet}/submit", one),
        ("POST", f"{packet}/review", {**key, "revision": 1, "outcome": "REVIEWED"}),
        ("GET", follow_up, None),
        ("POST", f"{follow_up}/text", {"expected_change": item.change, "body": "x"}),
        ("POST", f"{follow_up}/approve", {**key, "version": 1, "digest": "x"}),
        ("POST", f"{follow_up}/record", {**key, "version": 1}),
        ("POST", f"{follow_up}/cancel", {**key, "expected_change": item.change}),
    ]
    ids = {"request_id": "REQ-104", "packet_id": packet_id, "follow_up_id": item.follow_up_id}
    return [(method, route, route.format(**ids), form) for method, route, form in rows]


def _as(client: TestClient, user: str) -> None:
    client.cookies.set("asteria_practice_user", user)


def test_sec05_every_page_hides_another_teams_work_and_changes_nothing(
    client: TestClient, stocked: Engine, work: tuple[str, FollowUpOutcome]
) -> None:
    calls = _page_calls(*work)
    listed = {
        (method, route.path)
        for route in pages.router.routes
        if isinstance(route, APIRoute)
        for method in route.methods
    }
    open_to_all = {("GET", "/practice-user"), ("POST", "/practice-user")}
    lists = {("GET", "/"), ("GET", "/queue")}  # checked below
    assert listed - open_to_all - lists == {(m, r) for m, r, _, _ in calls}
    before = _state(stocked)
    for user in ("analyst-b", "operator", "nobody"):
        _as(client, user)
        for method, _, url, form in calls:
            answer = client.request(method, url, data=form)
            assert (url, answer.status_code) == (url, 404)
            for secret in (MARKER, "team-a", "nina", "REC-4", "18 December"):
                assert secret not in answer.text
    assert _state(stocked) == before
    _as(client, "analyst-b")
    assert "REQ-104" not in client.get("/").text
    assert "REQ-103" not in client.get("/queue").text
    # The people who should see it still can.
    _as(client, "nina")
    for method, _, url, _ in calls:
        if method == "GET":
            assert client.get(url).status_code == 200


def test_sec01_the_page_explains_why_you_cannot_review_your_own_packet(
    client: TestClient, stocked: Engine, work: tuple[str, FollowUpOutcome]
) -> None:
    _run(stocked, "UPDATE principals SET role = 'reviewer' WHERE principal_id = 'nina'")
    url = f"/packets/{work[0]}"
    _as(client, "nina")
    page = client.get(url).text
    assert "Ask another reviewer in your team" in page
    assert f"{url}/review" not in page
    refused = client.post(f"{url}/review", data={"key": KEY, "revision": 1, "outcome": "REVIEWED"})
    assert refused.status_code == 403
    assert "You submitted this packet" in refused.text
    _as(client, "reviewer-a")
    assert f"{url}/review" in client.get(url).text


def test_sec04_the_history_page_links_to_the_follow_up(
    client: TestClient, stocked: Engine, packets: PacketService, follow_ups: FollowUpService
) -> None:
    packet, item = packets.draft("nina", "REQ-103", key="draft"), _approved(follow_ups)
    _as(client, "nina")
    page = client.get(f"/packets/{packet.packet_id}/history").text
    assert page.count(f'href="/follow-ups/{item.follow_up_id}"') == 2
    assert f"{item.follow_up_id[:8]}, version 1" in page
    # Actions from before this column existed say so, and nothing is guessed.
    _run(stocked, "UPDATE audit_events SET follow_up_id = NULL, follow_up_version = NULL")
    page = client.get(f"/packets/{packet.packet_id}/history").text
    assert page.count("Not recorded") == 2


def test_sec05_pages_check_the_role_and_not_only_the_buttons(
    client: TestClient, stocked: Engine, work: tuple[str, FollowUpOutcome]
) -> None:
    before = _state(stocked)
    for method, route, url, form in _page_calls(*work):
        if method == "GET":
            continue
        _as(client, "nina" if route.endswith("/review") else "reviewer-a")
        assert (url, client.post(url, data=form).status_code) == (url, 403)
    assert _state(stocked) == before


@pytest.mark.parametrize("kind", ["json", "html"])
def test_sec05_a_download_stops_when_access_is_lost(
    client: TestClient, stocked: Engine, work: tuple[str, FollowUpOutcome], kind: str
) -> None:
    url = f"/api/v1/packets/{work[0]}/export?format={kind}"
    _as(client, "nina")
    assert MARKER in client.get(url).text
    _run(stocked, "UPDATE principals SET team_ids = '{team-b}' WHERE principal_id = 'nina'")
    refused = client.get(url)
    assert refused.status_code == 404
    assert MARKER not in refused.text
    assert "content-disposition" not in refused.headers


# SEC06: refused attempts


def test_sec06_a_refused_attempt_is_recorded_without_content(
    client: TestClient, stocked: Engine, work: tuple[str, FollowUpOutcome]
) -> None:
    url = f"/api/v1/packets/{work[0]}/export"
    answers = [
        client.get(url, headers={"X-Practice-User": "analyst-b"}),
        client.get(url, headers={"X-Practice-User": f"stranger {MARKER}"}),
        client.get(f"/api/v1/packets/{MARKER}/export", headers={"X-Practice-User": "analyst-b"}),
        client.post(
            f"/api/v1/follow-ups/{work[1].follow_up_id}/cancel",
            json={"expected_change": 1},
            headers={"X-Practice-User": "reviewer-a", "Idempotency-Key": KEY},
        ),
    ]
    route = "GET /api/v1/packets/{packet_id}/export"
    cancel = "POST /api/v1/follow-ups/{follow_up_id}/cancel"
    rows = _rows(stocked, "SELECT actor_id, action, code, trace_id FROM refusals ORDER BY 1, 2")
    assert sorted(rows) == sorted(
        [
            ("analyst-b", route, "NOT_FOUND", answers[0].headers["X-Trace-Id"]),
            ("unknown", route, "NOT_FOUND", answers[1].headers["X-Trace-Id"]),
            ("analyst-b", route, "NOT_FOUND", answers[2].headers["X-Trace-Id"]),
            ("reviewer-a", cancel, "FORBIDDEN_ACTION", answers[3].headers["X-Trace-Id"]),
        ]
    )
    everything = str(_rows(stocked, "SELECT * FROM refusals"))
    assert MARKER not in everything
    assert work[0] not in everything


def test_sec06_a_page_that_answers_a_refusal_itself_is_recorded_too(
    client: TestClient, stocked: Engine, work: tuple[str, FollowUpOutcome]
) -> None:
    _as(client, "reviewer-a")
    form = {"key": KEY, "expected_change": 1}
    assert client.post(f"/packets/{work[0]}/submit", data=form).status_code == 403
    assert client.get("/there-is-no-such-page").status_code == 404  # no route, so no record
    client.cookies.clear()
    assert client.get(f"/packets/{work[0]}").status_code == 401  # nobody was chosen
    assert _rows(stocked, "SELECT actor_id, action, code FROM refusals") == [
        ("reviewer-a", "POST /packets/{packet_id}/submit", "FORBIDDEN_ACTION")
    ]


def test_sec06_a_refusal_still_refuses_if_it_cannot_be_recorded(
    client: TestClient,
    stocked: Engine,
    work: tuple[str, FollowUpOutcome],
    caplog: pytest.LogCaptureFixture,
) -> None:
    _run(stocked, "ALTER TABLE refusals RENAME TO refusals_away")
    try:
        _as(client, "analyst-b")
        answer = client.get(f"/packets/{work[0]}")
    finally:
        _run(stocked, "ALTER TABLE refusals_away RENAME TO refusals")
    assert answer.status_code == 404
    assert MARKER not in answer.text
    assert "refusal was not recorded" in caplog.text


# SEC07: ordinary logs


def test_sec07_logs_hold_no_notes_questions_reasons_or_source_text(
    client: TestClient,
    stocked: Engine,
    work: tuple[str, FollowUpOutcome],
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)  # more than the application normally writes
    packet, item = f"/packets/{work[0]}", f"/follow-ups/{work[1].follow_up_id}"
    _as(client, "nina")
    client.get(packet)
    client.get(f"/api/v1{packet}/export")
    client.post(f"{item}/text", data={"expected_change": work[1].change, "body": f"Ask {MARKER}"})
    client.post(f"{item}/text", data={"expected_change": 1, "body": f"Old tab {MARKER}"})
    _as(client, "reviewer-a")
    review = {"key": KEY, "revision": 1, "outcome": "RETURNED", "reason": f"Because {MARKER}"}
    assert MARKER in client.post(f"{packet}/review", data=review).text
    # A database failure while the question is being saved.
    _run(stocked, "ALTER TABLE follow_up_versions ADD CONSTRAINT stop CHECK (version < 3)")
    try:
        _as(client, "nina")
        change = _rows(stocked, "SELECT change FROM follow_ups")[0][0]
        failed = client.post(f"{item}/text", data={"expected_change": change, "body": MARKER})
    finally:
        _run(stocked, "ALTER TABLE follow_up_versions DROP CONSTRAINT stop")
    assert failed.status_code == 500
    assert "IntegrityError" in caplog.text
    # The test client logs its own addresses. They hold no text that a person typed.
    assert MARKER not in caplog.text
    assert MARKER not in failed.text
