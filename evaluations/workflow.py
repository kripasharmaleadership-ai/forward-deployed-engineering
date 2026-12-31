"""Run the workflow cases through the public API, as another program would use it.

Each case is a list of steps. This file performs them and compares the answers and the stored
result with the labels in cases/workflow.json. It must not decide what the right answer is.
"""

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from asteria.adapters.mock_provider import MockProvider
from asteria.adapters.synthetic import NotResponding, SyntheticSource
from asteria.domain.draft import DraftContext
from asteria.errors import ProviderUnavailableError, SourceUnavailableError
from asteria.main import create_app
from asteria.services.follow_ups import FollowUpService
from asteria.services.sync import sync

API = "/api/v1"
REQUEST = "REQ-900"
READER = "analyst-a"  # Looks at the result. This person's access never changes in a case.
Json = dict[str, Any]


class SwitchedProvider:
    """The mock, with a switch that makes it fail."""

    mode = MockProvider.mode
    config_version = MockProvider.config_version
    broken = False

    def generate(self, context: DraftContext) -> str:
        if self.broken:
            raise ProviderUnavailableError("The draft service did not answer.")
        return MockProvider().generate(context)


class Walk:
    """One case: a browser session, a clock, and the documents that the source holds."""

    def __init__(self, engine: Engine, documents: list[Json], to_document: Callable[..., Json]):
        self.engine = engine
        self.documents = documents
        self.to_document = to_document
        self.provider = SwitchedProvider()
        self.waited = timedelta()
        self.kept: tuple[Json | None, Json | None] = (None, None)
        self.count = 0
        self.answers: dict[str, Json] = {}
        self.restart()

    def restart(self) -> None:
        app = create_app(self.engine, self.provider)
        state = app.state
        state.follow_ups = FollowUpService(
            self.engine, state.evidence, state.packets, lambda: datetime.now(UTC) + self.waited
        )
        self.client = TestClient(app, base_url="http://127.0.0.1:8000")

    def call(self, method: str, path: str, user: str, body: Any = None, key: str = "") -> Json:
        self.count += 1
        headers = {"X-Practice-User": user, "Idempotency-Key": key or f"step-{self.count:05}"}
        answer = self.client.request(method, API + path, json=body, headers=headers)
        data: Json = answer.json()
        return {"ok": answer.status_code < 400, **data}

    # What a person would see now

    def packet(self) -> Json | None:
        packet_id = self.call("GET", f"/requests/{REQUEST}", READER)["packet_id"]
        if packet_id is None:
            return None
        history = self.call("GET", f"/packets/{packet_id}/history", READER)
        newest = history["revisions"][-1]["revision"]
        view = self.call("GET", f"/packets/{packet_id}/revisions/{newest}", READER)
        return {**view, "all_revisions": [r["lifecycle"] for r in history["revisions"]]}

    def follow_up(self) -> Json | None:
        items = self.call("GET", f"/requests/{REQUEST}/follow-ups", READER)["follow_ups"]
        return items[0] if items else None

    # Steps

    def step(self, step: Json) -> Json | None:
        user, key = step.get("by", "nina"), step.get("key", "")
        old = step.get("old_page", False)
        packet = self.kept[0] if old else self.packet()
        item = self.kept[1] if old else self.follow_up()
        world = getattr(self, f"_{step['do']}", None)
        if world:
            world(step)
            return None
        if step["do"] == "propose":
            gaps = self.call("GET", f"/requests/{REQUEST}/follow-ups", READER)["gaps"]
            body = {"gap_id": next(g["gap_id"] for g in gaps if g["item"] != "Service date")}
            return self.call("POST", f"/requests/{REQUEST}/follow-ups", user, body, key)
        if step["do"] == "draft":
            body = {"expected_change": packet["change"]} if packet else {}
            return self.call("POST", f"/requests/{REQUEST}/drafts", user, body, key)
        if step["do"] in ("edit", "approve", "record", "cancel"):
            if item is None:
                raise RuntimeError("This case has no follow-up to act on.")
            return self._on_follow_up(step, item, user, key)
        if packet is None:
            raise RuntimeError("This case has no packet to act on.")
        return self._on_packet(step, packet, user, key)

    def _on_packet(self, step: Json, packet: Json, user: str, key: str) -> Json:
        path, change = f"/packets/{packet['packet_id']}", packet["change"]
        do = step["do"]
        if do == "open_packet":
            return self.call("GET", f"{path}/revisions/{packet['revision']}", user)
        if do == "note":
            body = {"expected_change": change, "analyst_note": step["text"]}
            return self.call("PATCH", f"{path}/draft", user, body)
        if do == "submit":
            confirm = step.get("confirm_gaps", True)
            gaps = [g["gap_id"] for g in packet["snapshot"]["gaps"]] if confirm else []
            body = {"expected_change": change, "acknowledged_gaps": gaps}
            return self.call("POST", f"{path}/submit", user, body, key)
        outcome = {"return": "RETURNED", "finish": "REVIEWED"}[do]
        body = {"revision": packet["revision"], "outcome": outcome, "reason": "Please explain."}
        return self.call("POST", f"{path}/reviews", user, body, key)

    def _on_follow_up(self, step: Json, item: Json, user: str, key: str) -> Json:
        path, do = f"/follow-ups/{item['follow_up_id']}", step["do"]
        if do == "edit":
            body = {"expected_change": item["change"], "body": f"Question {self.count}, please?"}
            return self.call("PATCH", path, user, body)
        if do == "approve":
            body = {"version": item["version"], "digest": item["digest"]}
            return self.call("POST", f"{path}/approve", user, body, key)
        if do == "cancel":
            return self.call("POST", f"{path}/cancel", user, {"expected_change": item["change"]})
        body = {"version": step.get("version", item["version"])}
        if step.get("stop_before_save"):
            with patch("asteria.services.follow_ups.remember", side_effect=RuntimeError):
                return self.call("POST", f"{path}/enqueue", user, body, key)
        return self.call("POST", f"{path}/enqueue", user, body, key)

    # Things that happen around the person

    def _keep_page(self, _: Json) -> None:
        self.kept = (self.packet(), self.follow_up())

    def _restart(self, _: Json) -> None:
        self.restart()

    def _wait(self, step: Json) -> None:
        self.waited += timedelta(hours=step["hours"])

    def _break_drafting(self, _: Json) -> None:
        self.provider.broken = True

    def _repair_drafting(self, _: Json) -> None:
        self.provider.broken = False

    def _add_record(self, step: Json) -> None:
        self.documents.append(self.to_document(step["record"]))
        sync(self.engine, SyntheticSource(self.documents))

    def _source_down(self, _: Json) -> None:
        try:
            source = NotResponding(SyntheticSource(self.documents))
            sync(self.engine, source, sleep=lambda _: None)
        except SourceUnavailableError:
            return
        raise RuntimeError("The source should not have answered.")

    def _empty_source_down(self, step: Json) -> None:
        with self.engine.begin() as connection:
            connection.execute(text("TRUNCATE source_versions, passages, sync_state CASCADE"))
        self._source_down(step)

    def _change_role(self, step: Json) -> None:
        self._person("role = :value", step["role"])

    def _change_team(self, step: Json) -> None:
        self._person("team_ids = ARRAY[:value]", step["team"])

    def _person(self, change: str, value: str) -> None:
        statement = f"UPDATE principals SET {change} WHERE principal_id = 'nina'"  # noqa: S608
        with self.engine.begin() as connection:
            connection.execute(text(statement), {"value": value})


def _check_step(number: int, step: Json, answer: Json, first: Json | None) -> list[str]:
    name = f"step {number} ({step['do']})"
    expect = step["expect"] if isinstance(step["expect"], list) else [step["expect"]]
    got = "ok" if answer["ok"] else answer["code"]
    if got not in expect:
        return [f"{name}: expected {' or '.join(expect)}, got {got}"]
    wrong = []
    if step.get("same_answer") and answer != first:
        wrong.append(f"{name}: the second answer was different")
    advice = answer.get("next_action", "")
    lower = advice.lower()
    wanted = step.get("advice_any", [])
    unhelpful = [w for w in step.get("advice_not", []) if w in lower]
    if unhelpful or (wanted and not any(w in lower for w in wanted)):
        wrong.append(f'{name}: the advice does not fit: "{advice}"')
    return wrong


def _same(before: Json | None, after: Json | None) -> bool:
    """Compare what was written and decided. A note that newer evidence exists is allowed."""
    names = ("revision", "lifecycle", "snapshot", "claims", "analyst_note", "review")
    return all((before or {}).get(n) == (after or {}).get(n) for n in names)


def _check_end(walk: Walk, end: Json) -> list[str]:
    packet, item = walk.packet(), walk.follow_up()
    with walk.engine.connect() as connection:
        rows = connection.scalar(text("SELECT count(*) FROM queue_items"))
    listed = walk.call("GET", "/queue", READER)["items"]
    gaps = walk.call("GET", f"/requests/{REQUEST}", READER)["gaps"]
    actual = {
        "revisions": packet["all_revisions"] if packet else [],
        "completeness": packet["completeness"] if packet else None,
        "note": packet["analyst_note"] if packet else None,
        "queue": rows if rows == len(listed) else f"{rows} stored, {len(listed)} shown",
        "follow_up": item["state"] if item else None,
        "approved_by": item["approved_by"] if item else None,
        "open_gaps": sorted(g["item"] for g in gaps),
        "packet_same": _same(walk.kept[0], packet),
    }
    return [
        f"at the end, {name}: expected {json.dumps(label)}, got {json.dumps(actual[name])}"
        for name, label in end.items()
        if actual[name] != label
    ]


def run_workflow_case(
    engine: Engine, documents: list[Json], to_document: Callable[..., Json], case: Json
) -> Json:
    walk = Walk(engine, documents, to_document)
    wrong: list[str] = []
    for number, step in enumerate(case["steps"], 1):
        answer = walk.step(step)
        if answer is None:
            continue
        key = step.get("key", "")
        wrong += _check_step(number, step, answer, walk.answers.get(key))
        if key:
            walk.answers.setdefault(key, answer)
        if any("expected" in w for w in wrong):
            break  # Later steps would only repeat the same problem.
    wrong += _check_end(walk, case["end"])
    return {
        "case_id": case["case_id"],
        "group": case["group"],
        "about": case["about"],
        "source": case["source"],
        "result": "FAIL" if wrong else "PASS",
        "differences": wrong,
    }
