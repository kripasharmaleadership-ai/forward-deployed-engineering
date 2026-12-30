"""Load the invented people, requests, and policy dates. Running it twice changes nothing."""

from datetime import date, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import Engine
from sqlalchemy.dialects.postgresql import insert

from asteria.adapters.synthetic import SOURCE_NAME, load_items
from asteria.storage.tables import (
    Base,
    EvidenceCandidateRow,
    PolicyVersionRow,
    PrincipalRow,
    RequestRow,
)


def _day(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def _request(item: dict[str, Any]) -> dict[str, Any]:
    return {
        **item,
        "received_at": datetime.fromisoformat(item["received_at"]),
        "service_date": _day(item["service_date"]),
    }


def _policy(item: dict[str, Any]) -> dict[str, Any]:
    return {
        **item,
        "effective_from": _day(item["effective_from"]),
        "effective_to_exclusive": _day(item["effective_to_exclusive"]),
    }


def seed(engine: Engine, sample_data: Path) -> dict[str, int]:
    """Add rows that are not there yet, and report how many were added to each table."""
    candidates = load_items(sample_data / "candidates.json")
    rows: list[tuple[type[Base], list[dict[str, Any]]]] = [
        (PrincipalRow, load_items(sample_data / "principals.json")),
        (RequestRow, [_request(i) for i in load_items(sample_data / "requests.json")]),
        (PolicyVersionRow, [_policy(i) for i in load_items(sample_data / "policies.json")]),
        (EvidenceCandidateRow, [{**i, "source_system": SOURCE_NAME} for i in candidates]),
    ]
    added: dict[str, int] = {}
    with engine.begin() as connection:
        for table, items in rows:
            key = list(table.__table__.primary_key)
            statement = insert(table).values(items).on_conflict_do_nothing().returning(*key)
            added[table.__tablename__] = len(connection.execute(statement).all())
    return added
