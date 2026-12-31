"""Read dates in short texts. A date that cannot be read safely is reported, never guessed."""

import re
from dataclasses import dataclass
from datetime import date

_MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
_MONTH = (
    r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?"
    r"|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
)
_DAY = r"(\d{1,2})(?:st|nd|rd|th)?"
_DAY_FIRST = re.compile(rf"\b{_DAY}(?: of)?[ -]{_MONTH},?[ -](\d{{4}})\b", re.IGNORECASE)
_MONTH_FIRST = re.compile(rf"\b{_MONTH} {_DAY},? (\d{{4}})\b", re.IGNORECASE)
_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
# 03/04/2026 is two different days in two countries, so it is never read.
_UNCLEAR = re.compile(r"\b\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4}\b")


@dataclass(frozen=True)
class Dates:
    found: frozenset[date]
    unreadable: bool


def read_dates(text: str) -> Dates:
    parts = [(y, _number(m), d) for d, m, y in _DAY_FIRST.findall(text)]
    parts += [(y, _number(m), d) for m, d, y in _MONTH_FIRST.findall(text)]
    parts += list(_ISO.findall(text))
    unreadable = bool(_UNCLEAR.search(_ISO.sub("", text)))
    found = set()
    for year, month, day in parts:
        try:
            found.add(date(int(year), int(month), int(day)))
        except ValueError:
            unreadable = True
    return Dates(frozenset(found), unreadable)


def _number(month: str) -> int:
    return _MONTHS.index(month[:3].lower()) + 1
