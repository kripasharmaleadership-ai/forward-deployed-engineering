"""The arithmetic of Chapter 10. Passing tests say nothing about whether anyone uses the tool.

The expected numbers were taken from the chapter, not from the output of the program.
"""

import csv
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CHAPTER = ROOT / "chapters" / "ch10"

spec = importlib.util.spec_from_file_location("outcomes", ROOT / "evaluations" / "outcomes.py")
assert spec and spec.loader
outcomes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(outcomes)


def row(task: str = "T1", **changes: str) -> dict[str, str]:
    done = {
        "source": "INVENTED",
        "task": task,
        "group": "simple",
        "method": "application",
        "eligible": "yes",
        "started": "yes",
        "completed": "yes",
        "blocked": "no",
        "review": "accepted",
        "reason": "",
        "prepare_min": "5",
        "correct_min": "1",
        "review_min": "2",
        "help_min": "0",
    }
    return done | changes


def save(path: Path, *rows: dict[str, str]) -> Path:
    with open(path, "w", newline="", encoding="utf-8") as file:
        sheet = csv.DictWriter(file, outcomes.COLUMNS)
        sheet.writeheader()
        sheet.writerows(rows)
    return path


def test_the_chapter_funnel_has_four_different_answers() -> None:
    rows = outcomes.read(CHAPTER / "worked-example" / "invented-adoption.csv")
    found = dict(outcomes.counts(rows))
    assert found["Excluded"] == "3"
    assert found["Eligible use: started / eligible"] == "30 of 40 (75%)"
    assert found["Completed / started"] == "24 of 30 (80%)"
    assert found["Completed / eligible"] == "24 of 40 (60%)"
    assert found["Accepted first time / reviewed"] == "18 of 24 (75%)"
    assert found["Returned for an error / reviewed"] == "6 of 24 (25%)"


def test_the_chapter_case_mix_changes_the_headline() -> None:
    rows = outcomes.read(CHAPTER / "worked-example" / "invented-case-mix.csv")
    means = {
        m: outcomes.mean_by_group([r for r in rows if r["method"] == m], outcomes.analyst_minutes)
        for m in ("old", "new")
    }
    assert means["old"] == {"simple": (10, 8), "difficult": (10, 14)}
    assert means["new"] == {"simple": (4, 6), "difficult": (16, 13.5)}
    assert outcomes.weighted(means["old"], {"simple": 10, "difficult": 10}) == 11
    assert outcomes.weighted(means["new"], {"simple": 4, "difficult": 16}) == 12
    assert outcomes.weighted(means["new"], {"simple": 10, "difficult": 10}) == 9.75


def test_invented_examples_say_so_and_the_blank_sheet_is_not_run() -> None:
    for path in (CHAPTER / "worked-example").glob("*.csv"):
        assert path.name.startswith("invented-")
        assert outcomes.report(outcomes.read(path)).startswith("INVENTED EXAMPLE")
    blank = outcomes.read(CHAPTER / "templates" / "task-record.csv")
    assert outcomes.report(blank).startswith("NOT RUN")


def test_a_blocked_opportunity_stays_in_the_denominator() -> None:
    blocked = row("T2", started="no", completed="no", blocked="yes", review="", reason="outage")
    found = dict(outcomes.counts([row(), blocked]))
    assert found["Eligible use: started / eligible"] == "1 of 2 (50%)"
    assert found["Blocked / eligible"] == "1 of 2 (50%)"


def test_a_pending_review_is_neither_accepted_nor_returned() -> None:
    rows = [row("T1"), row("T2", review="pending"), row("T3", review="")]
    rows.append(row("T4", review="returned_new_evidence"))
    found = dict(outcomes.counts(rows))
    assert found["Accepted first time / reviewed"] == "1 of 2 (50%)"
    assert found["Returned for an error / reviewed"] == "0 of 2 (0%)"
    assert found["Returned for new evidence / reviewed"] == "1 of 2 (50%)"
    assert found["Review pending"] == "1"
    assert found["Completed, review not recorded"] == "1"


def test_a_missing_minute_is_not_zero() -> None:
    assert outcomes.total_minutes(row()) == 8
    assert outcomes.total_minutes(row(review_min="")) is None
    assert outcomes.total_minutes(row(review_min="0")) == 6
    text = outcomes.report([row("T1"), row("T2", review_min="")])
    assert "mean 8, from 8 to 8, n=1, MISSING for 1" in text


def test_a_case_mix_cannot_use_a_group_that_was_never_measured() -> None:
    assert outcomes.weighted({"simple": (4, 6.0)}, {"simple": 1, "difficult": 1}) is None
    assert outcomes.weighted({}, {}) is None


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"started": "no"}, "completed, but never started"),
        ({"blocked": "yes"}, "both completed and blocked"),
        ({"completed": "no"}, "has a review, but was not completed"),
        ({"completed": "no", "review": ""}, "needs a reason"),
        ({"eligible": "no"}, "needs a reason"),
        ({"eligible": "maybe"}, "eligible must be yes or no"),
        ({"review": "fine"}, "review must be empty or one of"),
        ({"prepare_min": "-3"}, "prepare_min must be a number"),
        ({"prepare_min": "nan"}, "prepare_min must be a number"),
        ({"source": "real"}, "source must be INVENTED or OBSERVED"),
        ({"group": ""}, "group is empty"),
    ],
)
def test_a_row_that_contradicts_itself_is_refused(
    tmp_path: Path, changes: dict[str, str], message: str
) -> None:
    with pytest.raises(outcomes.BadSheet, match=message):
        outcomes.read(save(tmp_path / "tasks.csv", row(**changes)))


def test_one_task_counts_once_and_sources_stay_apart(tmp_path: Path) -> None:
    with pytest.raises(outcomes.BadSheet, match="T1: appears more than once"):
        outcomes.read(save(tmp_path / "twice.csv", row(), row()))
    with pytest.raises(outcomes.BadSheet, match="mixed"):
        outcomes.read(save(tmp_path / "mixed.csv", row("T1"), row("T2", source="OBSERVED")))


def test_a_sheet_with_other_columns_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "other.csv"
    path.write_text("person,minutes\nP1,3\n", encoding="utf-8")
    assert outcomes.main([str(path)]) == 1
    assert "Nothing was counted" in capsys.readouterr().err
