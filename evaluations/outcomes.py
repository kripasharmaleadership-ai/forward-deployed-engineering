"""Count a small task sheet, with a separate denominator for each question.

    python evaluations/outcomes.py tasks.csv

One row is one opportunity to do the work, not one click. The definitions are in
chapters/ch10/worked-example/measurement-dictionary.md. The program refuses a row that contradicts
itself, and it reports missing values. It never fills them in. It cannot tell whether the rows are
true, or why a number changed.
"""

import csv
import sys
from collections import Counter
from collections.abc import Callable, Iterable
from pathlib import Path

COLUMNS = [
    "source",
    "task",
    "group",
    "method",
    "eligible",
    "started",
    "completed",
    "blocked",
    "review",
    "reason",
    "prepare_min",
    "correct_min",
    "review_min",
    "help_min",
]
REVIEWS = ("accepted", "returned_error", "returned_new_evidence", "pending")
MINUTES = ("prepare_min", "correct_min", "review_min", "help_min")
Row = dict[str, str]


class BadSheet(Exception):
    """The sheet contradicts itself, so a total would be misleading."""


def read(path: str | Path) -> list[Row]:
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != COLUMNS:
            raise BadSheet(f"The columns must be: {','.join(COLUMNS)}")
        rows: list[Row] = []
        for raw in reader:
            if None in raw or None in raw.values():
                raise BadSheet(f"line {reader.line_num}: wrong number of cells")
            rows.append({name: value.strip() for name, value in raw.items()})
    problems = [f"{r['task'] or '(no task)'}: {p}" for r in rows for p in _problems(r)]
    repeated = [t for t, n in Counter(r["task"] for r in rows).items() if n > 1]
    problems += [f"{t}: appears more than once. Use one row for each task" for t in repeated]
    if len({r["source"] for r in rows}) > 1:
        problems.append("invented and observed rows are mixed. Keep them in separate files")
    if problems:
        raise BadSheet("\n".join(problems))
    return rows


def _problems(r: Row) -> Iterable[str]:
    if not r["task"]:
        yield "task is empty"
    if r["source"] not in ("INVENTED", "OBSERVED"):
        yield "source must be INVENTED or OBSERVED"
    for name in ("group", "method"):
        if not r[name]:
            yield f"{name} is empty"
    for name in ("eligible", "started", "completed", "blocked"):
        if r[name] not in ("yes", "no"):
            yield f"{name} must be yes or no"
    if r["completed"] == "yes" and r["started"] != "yes":
        yield "completed, but never started"
    if r["completed"] == "yes" and r["blocked"] == "yes":
        yield "both completed and blocked"
    if r["review"] not in ("", *REVIEWS):
        yield f"review must be empty or one of: {', '.join(REVIEWS)}"
    if r["review"] and r["completed"] != "yes":
        yield "has a review, but was not completed"
    if not r["reason"] and (r["eligible"] == "no" or r["completed"] == "no"):
        yield "needs a reason, because it was excluded, not started, or not finished"
    for name in MINUTES:
        # Only plain numbers: float() would also accept "nan", "inf", and "-3".
        if r[name] and not r[name].replace(".", "", 1).isdecimal():
            yield f"{name} must be a number, or empty if nobody recorded it"


def minutes(r: Row, *names: str) -> float | None:
    """The sum, or nothing if one part was not recorded. An empty cell is not zero."""
    return sum(float(r[n]) for n in names) if all(r[n] for n in names) else None


def analyst_minutes(r: Row) -> float | None:
    return minutes(r, "prepare_min", "correct_min")


def total_minutes(r: Row) -> float | None:
    return minutes(r, "prepare_min", "correct_min", "review_min")


def share(part: int, whole: int) -> str:
    return f"{part} of {whole} ({part / whole:.0%})" if whole else f"{part} of 0 (no rate)"


def counts(rows: list[Row]) -> list[tuple[str, str]]:
    eligible = [r for r in rows if r["eligible"] == "yes"]
    started = [r for r in eligible if r["started"] == "yes"]
    done = [r for r in started if r["completed"] == "yes"]
    review = Counter(r["review"] for r in done)
    decided = review["accepted"] + review["returned_error"] + review["returned_new_evidence"]
    return [
        ("Opportunities, before exclusions", str(len(rows))),
        ("Excluded", str(len(rows) - len(eligible))),
        ("Eligible use: started / eligible", share(len(started), len(eligible))),
        ("Completed / started", share(len(done), len(started))),
        ("Completed / eligible", share(len(done), len(eligible))),
        ("Blocked / eligible", share(sum(r["blocked"] == "yes" for r in eligible), len(eligible))),
        ("Accepted first time / reviewed", share(review["accepted"], decided)),
        ("Returned for an error / reviewed", share(review["returned_error"], decided)),
        ("Returned for new evidence / reviewed", share(review["returned_new_evidence"], decided)),
        ("Review pending", str(review["pending"])),
        ("Completed, review not recorded", str(review[""])),
    ]


def mean_by_group(
    rows: list[Row], minutes_of: Callable[[Row], float | None]
) -> dict[str, tuple[int, float]]:
    """For each group: how many tasks have a value, and their mean."""
    values: dict[str, list[float]] = {}
    for r in rows:
        value = minutes_of(r)
        if value is not None:
            values.setdefault(r["group"], []).append(value)
    return {g: (len(v), sum(v) / len(v)) for g, v in values.items()}


def weighted(means: dict[str, tuple[int, float]], mix: dict[str, int]) -> float | None:
    """The mean if the cases had this mix. Nothing if a group in the mix was never measured."""
    if not mix or any(g not in means for g in mix):
        return None
    return sum(means[g][1] * n for g, n in mix.items()) / sum(mix.values())


def _minutes_line(name: str, rows: list[Row], minutes_of: Callable[[Row], float | None]) -> str:
    known = sorted(m for r in rows if (m := minutes_of(r)) is not None)
    missing = len(rows) - len(known)
    if not known:
        return f"  {name:<38}not established, missing for all {missing}"
    mean = sum(known) / len(known)
    line = f"  {name:<38}mean {mean:g}, from {known[0]:g} to {known[-1]:g}, n={len(known)}"
    return line + (f", MISSING for {missing}" if missing else "")


def report(rows: list[Row]) -> str:
    if not rows:
        return "NOT RUN. The sheet has no rows."
    invented = rows[0]["source"] == "INVENTED"
    out = [
        "INVENTED EXAMPLE. Nobody did this work. These numbers only show the arithmetic."
        if invented
        else "OBSERVED, according to the sheet. This program cannot check that."
    ]
    methods = list(dict.fromkeys(r["method"] for r in rows))
    finished: dict[str, list[Row]] = {}
    for method in methods:
        mine = [r for r in rows if r["method"] == method]
        eligible = [r for r in mine if r["eligible"] == "yes"]
        finished[method] = done = [r for r in eligible if r["completed"] == "yes"]
        out += ["", f"Method: {method}"]
        out += [f"  {name:<38}{value}" for name, value in counts(mine)]
        for title, some in (
            ("Excluded", [r for r in mine if r["eligible"] == "no"]),
            ("Not started", [r for r in eligible if r["started"] == "no"]),
            ("Not finished", [r for r in eligible if r["started"] == "yes" and r not in done]),
        ):
            for reason, n in Counter(r["reason"] for r in some).most_common():
                out.append(f"  {title}: {reason} ({n})")
        unfinished = [r for r in eligible if r["started"] == "yes" and r not in done]
        for name, some, minutes_of in (
            ("Analyst minutes, completed", done, analyst_minutes),
            ("Analyst and reviewer, completed", done, total_minutes),
            ("Preparation minutes, not finished", unfinished, lambda r: minutes(r, "prepare_min")),
            ("Helper minutes, started", done + unfinished, lambda r: minutes(r, "help_min")),
        ):
            if some:
                out.append(_minutes_line(name, some, minutes_of))
    if len(methods) > 1:
        out += ["", "Analyst minutes for completed tasks, by group"]
        means = {m: mean_by_group(finished[m], analyst_minutes) for m in methods}
        for m in methods:
            for g, (n, mean) in means[m].items():
                out.append(f"  {m}, {g}: {mean:g} (n={n})")
        for base in methods:
            mix = {g: n for g, (n, _) in means[base].items()}
            parts = []
            for m in methods:
                value = weighted(means[m], mix)
                parts.append(f"{m} " + ("not possible" if value is None else f"{value:g}"))
            out.append(f"  With the case mix of '{base}': {', '.join(parts)}")
        out.append("  A fair mix does not show that the method caused the difference.")
    return "\n".join(out)


def main(args: list[str]) -> int:
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        print(report(read(args[0])))
    except (BadSheet, OSError, UnicodeDecodeError) as error:
        print(f"Nothing was counted.\n{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
