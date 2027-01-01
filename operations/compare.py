"""Show what changed in a practice database, or compare it with a restored copy.

    python operations/compare.py --save before.json
    python operations/compare.py --with before.json
    python operations/compare.py --database asteria_restored --with before.json

It reads every table, and writes only a count and a hash of each one. It prints no content.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from sqlalchemy import inspect, text

from asteria.config import Settings
from asteria.errors import AsteriaError
from asteria.storage.database import connect


def read(database: str | None) -> dict[str, list[object]]:
    engine = connect(Settings(), database)
    found: dict[str, list[object]] = {}
    with engine.connect() as connection:
        for table in sorted(inspect(connection).get_table_names()):
            rows = connection.execute(text(f'SELECT t::text FROM "{table}" t')).scalars()  # noqa: S608
            lines = sorted(rows)
            found[table] = [len(lines), hashlib.sha256("\n".join(lines).encode()).hexdigest()[:16]]
    engine.dispose()
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", help="another database on the same server")
    parser.add_argument("--save", type=Path)
    parser.add_argument("--with", dest="other", type=Path)
    args = parser.parse_args()
    try:
        now = read(args.database)
    except AsteriaError as error:
        print(f"{error.code}: {error.message}\nNext: {error.next_action}", file=sys.stderr)
        return 2
    if args.save:
        args.save.write_text(json.dumps(now, indent=2) + "\n", "utf-8")
        print(f"Saved {len(now)} tables, {sum(int(str(c)) for c, _ in now.values())} rows.")
    if not args.other:
        return 0
    before = json.loads(args.other.read_text("utf-8"))
    changed = [t for t in sorted({*now, *before}) if now.get(t) != before.get(t)]
    for table in changed:
        old, new = before.get(table, ["no table"]), now.get(table, ["no table"])
        print(f"CHANGED  {table}: {old[0]} rows before, {new[0]} now")
    every = {*now, *before}
    print(f"{len(every) - len(changed)} of {len(every)} tables are the same.")
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
