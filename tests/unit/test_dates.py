from datetime import date

import pytest

from asteria.domain.dates import read_dates

DAY = date(2025, 12, 18)


@pytest.mark.parametrize(
    "text",
    [
        "18 December 2025",
        "18 Dec 2025",
        "18th of December 2025",
        "18-Dec-2025",
        "December 18, 2025",
        "Dec 18th 2025",
        "2025-12-18",
    ],
)
def test_clear_dates_are_read(text: str) -> None:
    dates = read_dates(f"Service date: {text}.")
    assert (dates.found, dates.unreadable) == ({DAY}, False)


@pytest.mark.parametrize(
    "text", ["18/12/2025", "03/04/2026", "18.12.25", "31 November 2025", "2025-13-01"]
)
def test_unclear_and_impossible_dates_are_reported_and_not_guessed(text: str) -> None:
    dates = read_dates(f"Service date: {text}")
    assert (dates.found, dates.unreadable) == (set(), True)


def test_text_without_a_date() -> None:
    dates = read_dates("REC-402 v1, passage p2 for request REQ-104")
    assert (dates.found, dates.unreadable) == (set(), False)
