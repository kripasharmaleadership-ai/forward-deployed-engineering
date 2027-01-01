"""Put the results of one or more load tests together, and report how long people waited.

    python operations/measure.py run1.csv run2.csv run3.csv

Each percentile comes from all observations together, with the nearest-rank method: sort the values
and take the one at position ceil(p * n). Averages of several percentiles are never used.
"""

import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

COUNTED = {"iterations", "dropped_iterations", "useful_answers", "conflicts", "wrong_answers"}


def rank(values: list[float], share: float) -> float:
    return values[math.ceil(share * len(values)) - 1]


def main(paths: list[str]) -> int:
    if not paths:
        print(__doc__)
        return 2
    waits: dict[str, list[float]] = defaultdict(list)
    counts: dict[str, Counter[str]] = {}
    for path in paths:
        total = counts[Path(path).stem] = Counter()
        one: list[float] = []
        with open(path, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                extra = dict(p.split("=", 1) for p in row["extra_tags"].split("&") if "=" in p)
                if extra.get("phase") != "main":
                    continue  # The warm-up and the preparation are left out.
                name, value = row["metric_name"], float(row["metric_value"])
                if name == "http_req_duration":
                    waits[extra["op"]].append(value)
                    one.append(value)
                    total[f"status {row['status']}"] += 1
                elif name in COUNTED:
                    total[name] += int(value)
        if not one:
            print(f"{path}: there are no measurements in this file, so the test did not run.")
            return 1
        one.sort()
        print(f"{Path(path).stem}: {dict(sorted(total.items()))}")
        print(
            f"  all requests: n={len(one)} p50={rank(one, 0.5):.0f} p95={rank(one, 0.95):.0f} "
            f"p99={rank(one, 0.99):.0f} max={one[-1]:.0f} ms"
        )
    everything = sorted(v for values in waits.values() for v in values)
    print(
        "\n| Action | Number | Average | p50 | p95 | p99 | Slowest |\n|---|---|---|---|---|---|---|"
    )
    for op, values in [*sorted(waits.items()), ("all", everything)]:
        values.sort()
        # With fewer than 100 observations, p99 is simply the slowest one.
        p99 = f"{rank(values, 0.99):.0f}" if len(values) >= 100 else "too few"
        print(
            f"| {op} | {len(values)} | {sum(values) / len(values):.0f} | {rank(values, 0.5):.0f} "
            f"| {rank(values, 0.95):.0f} | {p99} | {values[-1]:.0f} |"
        )
    print("\nTimes are in milliseconds.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
