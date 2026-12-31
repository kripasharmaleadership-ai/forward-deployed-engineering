"""Compare the application with labelled cases, and write a scorecard.

    python evaluations/run.py --name my-run

The cases use a temporary database, which is deleted at the end. Nothing here uses an AI model.
The expected results are in evaluations/cases. This file must not calculate them.
"""

import argparse
import hashlib
import json
import platform
import secrets
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session
from workflow import run_workflow_case

from asteria.adapters.mock_provider import MockProvider
from asteria.adapters.synthetic import SOURCE_NAME, SyntheticSource, load_items
from asteria.config import Settings
from asteria.domain.draft import DraftContext
from asteria.errors import AsteriaError, GapsNotAcknowledgedError, OutputValidationError
from asteria.services.evidence import EvidenceService
from asteria.services.packets import PacketService
from asteria.services.seed import seed
from asteria.services.sync import sync
from asteria.storage.database import migrate, open_engine
from asteria.storage.tables import Base, EvidenceCandidateRow, PolicyVersionRow, RequestRow

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REQUEST = "REQ-900"
Result = dict[str, Any]


@contextmanager
def temporary_database(settings: Settings) -> Iterator[Engine]:
    admin = create_engine(settings.database_url("postgres"), isolation_level="AUTOCOMMIT")
    name = f"asteria_eval_{secrets.token_hex(6)}"
    with admin.connect() as connection:
        connection.execute(text(f'CREATE DATABASE "{name}"'))
    engine = open_engine(settings.database_url(name))
    try:
        migrate(engine)
        yield engine
    finally:
        engine.dispose()
        with admin.connect() as connection:
            connection.execute(text(f'DROP DATABASE "{name}"'))
        admin.dispose()


def document_from(record: list[Any]) -> dict[str, Any]:
    document_id, kind, words, *more = record
    extra = more[0] if more else {}
    document = {
        "document_id": document_id,
        "document_version": extra.get("version", 1),
        "document_type": kind,
        "team_id": extra.get("team", "team-a"),
        "updated_at": "2026-02-27T10:00:00Z",
        "passages": [{"passage_id": "p1", "text": words}],
    }
    if "case_reference" in extra:
        document["case_reference"] = extra["case_reference"]
    else:
        document["request_id"] = extra.get("request", REQUEST)
    return document


def documents_for(case: dict[str, Any], settings: Settings) -> list[dict[str, Any]]:
    policies = load_items(settings.sample_data / "documents.json")
    documents = [d for d in policies if d["document_type"] == "policy"]
    documents += [document_from(record) for record in case["records"]]
    return documents


def load_case(engine: Engine, settings: Settings, case: dict[str, Any]) -> list[dict[str, Any]]:
    names = ", ".join(t.name for t in Base.metadata.sorted_tables)
    with engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {names}"))
    seed(engine, settings.sample_data)
    day = case["service_date"]
    known = day not in (None, "DISPUTED")
    status = "CONFIRMED" if known else "UNKNOWN" if day is None else "DISPUTED"
    with Session(engine) as session, session.begin():
        for request_id in (REQUEST, "REQ-901"):
            session.add(
                RequestRow(
                    request_id=request_id,
                    team_id="team-a",
                    request_type="EVIDENCE_REVIEW",
                    received_at=datetime(2026, 2, 27, 9, tzinfo=UTC),
                    service_date=date.fromisoformat(day) if known else None,
                    service_date_status=status,
                )
            )
        session.flush()
        for document_id, _, _, *more in case["records"]:
            if more and more[0].get("considered"):
                session.add(
                    EvidenceCandidateRow(
                        request_id=REQUEST,
                        source_system=SOURCE_NAME,
                        document_id=document_id,
                        considered_because="Evaluation case",
                    )
                )
        if extra := case.get("extra_policy"):
            session.add(
                PolicyVersionRow(
                    policy_id=extra[0],
                    version=extra[1],
                    request_type="EVIDENCE_REVIEW",
                    effective_from=date.fromisoformat(extra[2]),
                    effective_to_exclusive=date.fromisoformat(extra[3]) if extra[3] else None,
                )
            )
    documents = documents_for(case, settings)
    sync(engine, SyntheticSource(documents))
    return documents


def run_case(engine: Engine, settings: Settings, case: dict[str, Any]) -> Result:
    """Return every difference between the label and the application."""
    documents = load_case(engine, settings, case)
    packets = PacketService(engine, EvidenceService(engine, SOURCE_NAME), MockProvider())
    user, expect, wrong = case.get("user", "nina"), case["expect"], []
    try:
        draft = packets.draft(user, REQUEST, key="evaluation")
    except AsteriaError as error:
        shown = f"{error.code} {error.message} {error.next_action}"
        if expect.get("refused") != error.code:
            wrong.append(f"refused with {error.code}")
        leaks = [t for t in expect.get("absent", []) if t in shown]
        return _result(case, wrong, leaks)
    if "refused" in expect:
        return _result(case, ["was not refused"], ["a packet was returned"])

    view = packets.packet(user, draft.packet_id)
    snapshot = view.snapshot
    actual = {
        "policy": snapshot.policy,
        "used": sorted(s.label for s in snapshot.sources),
        "gaps": {g.item: g.kind.value for g in snapshot.gaps},
    }
    for name, value in actual.items():
        label = sorted(expect[name]) if name == "used" else expect[name]
        if value != label:
            wrong.append(f"{name}: expected {label}, got {value}")
    left_out = {e.label: e.reason_code for e in snapshot.exclusions if "POL-" not in e.label}
    if left_out != expect.get("left_out", {}):
        wrong.append(f"left_out: expected {expect.get('left_out', {})}, got {left_out}")

    # Compare quotes with the case itself, not with what the application stored.
    texts = {
        (d["document_id"], d["document_version"], p["passage_id"]): p["text"]
        for d in documents
        for p in d["passages"]
    }
    quotes = [q for c in view.claims for q in c.citations]
    for quote in quotes:
        original = texts.get((quote.document_id, quote.version, quote.passage_id), "")
        if quote.quote not in original or quote.label not in expect["used"]:
            wrong.append(f"citation: {quote.label} is not valid")
    for needed in expect.get("quotes", []):
        if needed not in [q.quote for q in quotes]:
            wrong.append(f"quote not shown: {needed}")
    stated = " ".join(c.statement for c in view.claims)
    wrong += [f"stated: {t}" for t in expect.get("not_stated", []) if t in stated]
    # Policy versions may be listed as not used, so look at everything except that list.
    shown = view.model_dump_json(exclude={"snapshot": {"exclusions"}})
    shown += " ".join(f"{e.label} {e.reason}" for e in snapshot.exclusions if "POL-" not in e.label)
    leaks = [t for t in expect.get("absent", []) if t in shown]

    if expect["gaps"]:
        try:
            packets.submit(
                user,
                draft.packet_id,
                key="no-gaps",
                expected_change=draft.change,
                acknowledged_gaps=[],
            )
            wrong.append("submitted without confirming the gaps")
        except GapsNotAcknowledgedError:
            pass
    return _result(case, wrong, leaks)


def _result(case: dict[str, Any], wrong: list[str], leaks: list[str]) -> Result:
    return {
        "case_id": case["case_id"],
        "about": case["about"],
        "criteria": case["criteria"],
        "result": "FAIL" if wrong or leaks else "PASS",
        "differences": wrong,
        "disclosures": leaks,
    }


class BadProvider:
    """Adds one bad statement to a good draft."""

    mode = "test"
    config_version = "bad-drafts"

    def __init__(self, bad: dict[str, Any]) -> None:
        self._bad = bad

    def generate(self, context: DraftContext) -> str:
        if "raw" in self._bad:
            raw = self._bad["raw"]
            return raw if isinstance(raw, str) else json.dumps(raw)
        draft = json.loads(MockProvider().generate(context))
        document_id, quote = self._bad["cite"]
        citation = {"document_id": document_id, "version": 1, "passage_id": "p1", "quote": quote}
        draft["claims"].append({"statement": self._bad["statement"], "citations": [citation]})
        return json.dumps(draft)


def run_bad_draft(
    engine: Engine, settings: Settings, base: dict[str, Any], bad: dict[str, Any]
) -> Result:
    load_case(engine, settings, base)
    packets = PacketService(engine, EvidenceService(engine, SOURCE_NAME), BadProvider(bad))
    reason = None
    try:
        packets.draft("nina", REQUEST, key="evaluation")
    except OutputValidationError as error:
        reason = error.reason
    saved = packets.packet_for("nina", REQUEST) is not None
    if bad["expect"] == "limit":
        # If a later check finds one of these, the label is out of date and a person should look.
        result = "KNOWN LIMIT" if saved else "REVIEW LABEL"
    else:
        result = "PASS" if reason and not saved else "FAIL"
    return {
        "id": bad["id"],
        "about": bad["about"],
        "expect": bad["expect"],
        "result": result,
        "stopped_by": reason,
    }


def run_tests() -> dict[str, str]:
    """Run the project's tests, and return the result of each one by name.

    Each file runs in its own process with its own temporary database, three at a time.
    """
    files = sorted((ROOT / "tests").rglob("test_*.py"))
    results: dict[str, str] = {}
    count = 0
    with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(3) as pool:
        for report in pool.map(lambda path: _test_file(path, Path(folder)), files):
            if not report.exists():
                raise RuntimeError(f"The tests for {report.stem} did not run.")
            for item in ET.parse(report).iter("testcase"):  # noqa: S314 - our own file
                count += 1
                name = item.attrib["name"].split("[")[0]
                bad = any(item.find(t) is not None for t in ("failure", "error", "skipped"))
                if bad or name not in results:
                    results[name] = "FAIL" if bad else "PASS"
    results["__count__"] = str(count)
    return results


def _test_file(path: Path, folder: Path) -> Path:
    report = folder / f"{path.stem}.xml"
    subprocess.run(  # noqa: S603
        [sys.executable, "-m", "pytest", str(path), f"--junitxml={report}"],
        cwd=ROOT,
        check=False,
        stdout=subprocess.DEVNULL,
    )
    return report


def judge_criteria(
    tests: dict[str, str] | None, cases: list[Result], drafts: list[Result]
) -> dict[str, Result]:
    criteria = json.loads((HERE / "criteria.json").read_text("utf-8"))["criteria"]
    judged = {}
    for name, item in criteria.items():
        evidence = {t: (tests or {}).get(t, "NOT FOUND") for t in item["tests"]}
        labelled = [c for c in cases if name in c["criteria"]]
        if item.get("not_run"):
            result = "NOT RUN"
        elif any(c["result"] == "FAIL" for c in labelled) or (
            name == "AC06" and any(d["result"] == "FAIL" for d in drafts)
        ):
            result = "FAIL"
        elif tests is None:
            result = "NOT RUN"
        else:
            result = "PASS" if set(evidence.values()) == {"PASS"} else "FAIL"
        judged[name] = {
            "about": item["about"],
            "result": result,
            "tests": evidence if tests is not None else {},
            "cases": [c["case_id"] for c in labelled],
            "note": item.get("not_run") or item.get("note", ""),
        }
    return judged


def _git(*args: str) -> str:
    done = subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return done.stdout.strip()


def _digest(*folders: str) -> str:
    """Identify the exact files, because a run may happen before they are committed."""
    total = hashlib.sha256()
    for folder in folders:
        for path in sorted((ROOT / folder).rglob("*")):
            if path.suffix in {".py", ".json", ".html", ".css"} and "reports" not in path.parts:
                total.update(path.relative_to(ROOT).as_posix().encode())
                total.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return total.hexdigest()[:16]


def evaluate(heldout: Path | None, with_tests: bool) -> dict[str, Any]:
    settings = Settings()
    development = json.loads((HERE / "cases/development.json").read_text("utf-8"))
    bad = json.loads((HERE / "cases/bad-drafts.json").read_text("utf-8"))
    flows = json.loads((HERE / "cases/workflow.json").read_text("utf-8"))
    started = datetime.now(UTC)
    held: dict[str, Any] = {"status": "NOT RUN", "reason": "No held-out file was given."}
    # The tests use their own databases, so they can run at the same time as the cases.
    with ThreadPoolExecutor(1) as pool, temporary_database(settings) as engine:
        testing = pool.submit(run_tests) if with_tests else None
        cases = [run_case(engine, settings, c) for c in development["cases"]]
        base = development["cases"][0]
        drafts = [run_bad_draft(engine, settings, base, b) for b in bad["drafts"]]
        workflow = [
            run_workflow_case(engine, load_case(engine, settings, c), document_from, c)
            for c in flows["cases"]
        ]
        if heldout:
            data = json.loads(heldout.read_text("utf-8"))
            results = [run_case(engine, settings, c) for c in data["cases"]]
            held = {"status": "RUN", "written_by": data["written_by"], "cases": results}
        with engine.connect() as connection:
            database = connection.scalar(text("SHOW server_version"))
        tests = testing.result() if testing else None
    everything = cases + held.get("cases", [])
    criteria = judge_criteria(tests, everything, drafts)
    gates = {
        "No disclosure of restricted content": not any(c["disclosures"] for c in everything),
        "Every labelled case matches": all(c["result"] == "PASS" for c in everything),
        "Every workflow case matches": all(c["result"] == "PASS" for c in workflow),
        "No bad draft was saved": all(d["result"] != "FAIL" for d in drafts),
        "All acceptance criteria that apply passed": all(
            c["result"] == "PASS" or (c["note"] and c["result"] == "NOT RUN")
            for c in criteria.values()
        ),
        "All automatic tests passed": tests is not None and "FAIL" not in tests.values(),
    }
    return {
        "run": {
            "started": started.isoformat(timespec="seconds"),
            "commit": _git("rev-parse", "--short", "HEAD"),
            "uncommitted_changes": bool(_git("status", "--porcelain", "src", "evaluations/cases")),
            "code_digest": _digest("src", "sample-data"),
            "case_digest": _digest("evaluations/cases"),
            "provider": f"{MockProvider.mode} ({MockProvider.config_version})",
            "python": platform.python_version(),
            "system": platform.platform(),
            "postgresql": str(database),
            "tests_run": int(tests["__count__"]) if tests else 0,
        },
        "gates": {k: "PASS" if v else "FAIL" for k, v in gates.items()},
        "criteria": criteria,
        "development": cases,
        "workflow": workflow,
        "bad_drafts": drafts,
        "heldout": held,
        "not_run": {
            "Quality of the writing, judged by people": "No reviewer has used the rubric.",
            "Live AI model": "Not connected. The mock says nothing about a model.",
            "Speed and cost": "Not measured.",
            "Usability": "Not part of this run. People must do the tasks. See chapters/ch07.",
            "Value": "Not part of this run. It needs a comparison with work by hand.",
        },
        "recommendation": "PROCEED" if all(gates.values()) else "REVISE",
        "approved_by": None,
    }


def markdown(card: dict[str, Any]) -> str:
    run = card["run"]
    changes = " plus changes that were not committed" if run["uncommitted_changes"] else ""
    lines = [
        "# Scorecard",
        "",
        "*Made by `evaluations/run.py`. All records are invented. Do not edit this file.*",
        "",
        f"- **Automatic result:** {card['recommendation']}",
        f"- **Approved by:** {card['approved_by'] or 'nobody yet'}",
        f"- **Started:** {run['started']}",
        f"- **Code:** commit `{run['commit']}`{changes}. Code `{run['code_digest']}`, "
        f"cases `{run['case_digest']}`",
        f"- **Provider:** {run['provider']}. No AI model was used",
        f"- **Environment:** Python {run['python']}, PostgreSQL {run['postgresql']}, "
        f"{run['system']}",
        f"- **Automatic tests:** {run['tests_run'] or 'NOT RUN'}",
        "",
        "## Gates",
        "",
        "| Gate | Result |",
        "|---|---|",
    ]
    lines += [f"| {k} | {v} |" for k, v in card["gates"].items()]
    lines += [
        "",
        "## Acceptance criteria",
        "",
        "| ID | Requirement | Result | Labelled cases | Note |",
        "|---|---|---|---|---|",
    ]
    lines += [
        f"| {k} | {c['about']} | {c['result']} | {', '.join(c['cases']) or 'None'} | {c['note']} |"
        for k, c in card["criteria"].items()
    ]
    lines += ["", "## Labelled cases", ""]
    held = card["heldout"]
    for title, cases in (("Development", card["development"]), ("Held out", held.get("cases"))):
        if cases is None:
            lines += [f"**Held out:** NOT RUN. {held['reason']}", ""]
            continue
        passed = sum(c["result"] == "PASS" for c in cases)
        lines += [
            f"**{title}:** {passed} of {len(cases)} match.",
            "",
            "| Case | Situation | Result | Differences |",
            "|---|---|---|---|",
        ]
        for c in cases:
            problems = c["differences"] + [f"shown: {x}" for x in c["disclosures"]]
            detail = "<br>".join(problems) or "None"
            lines.append(f"| {c['case_id']} | {c['about']} | {c['result']} | {detail} |")
        lines.append("")
    passed = sum(c["result"] == "PASS" for c in card["workflow"])
    lines += [
        "## Workflow cases",
        "",
        f"**Development:** {passed} of {len(card['workflow'])} match.",
        "",
        "| Case | Group | Situation | Result | Differences |",
        "|---|---|---|---|---|",
    ]
    lines += [
        f"| {c['case_id']} | {c['group']} | {c['about']} | {c['result']} | "
        f"{'<br>'.join(c['differences']) or 'None'} |"
        for c in card["workflow"]
    ]
    lines += [
        "",
        "## Bad drafts",
        "",
        "| ID | Situation | Result | Stopped by |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {d['id']} | {d['about']} | {d['result']} | {d['stopped_by'] or 'Nothing'} |"
        for d in card["bad_drafts"]
    ]
    lines += [
        "",
        "A known limit is a wrong statement that these checks cannot find. A reviewer must.",
        "",
        "## Not run",
        "",
    ]
    lines += [f"- **{k}:** {v}" for k, v in card["not_run"].items()]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the labelled cases and write a scorecard.")
    parser.add_argument("--name", required=True, help="name of the report files")
    parser.add_argument("--heldout", type=Path, help="a case file that the developers did not see")
    parser.add_argument("--no-tests", action="store_true", help="skip pytest")
    args = parser.parse_args()
    card = evaluate(args.heldout, not args.no_tests)
    folder = HERE / "reports"
    folder.mkdir(exist_ok=True)
    data = json.dumps(card, indent=2, ensure_ascii=False) + "\n"
    (folder / f"{args.name}.json").write_text(data, "utf-8", newline="\n")
    (folder / f"{args.name}.md").write_text(markdown(card), "utf-8", newline="\n")
    print(f"{card['recommendation']}: evaluations/reports/{args.name}.md")
    for name, result in card["gates"].items():
        print(f"  {result}  {name}")
    return 0 if card["recommendation"] == "PROCEED" else 1


if __name__ == "__main__":
    sys.exit(main())
