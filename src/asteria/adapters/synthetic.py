"""An invented document service, and ways to make it misbehave on purpose.

It reads local files. It does not show how any real service behaves.
"""

import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from asteria.adapters.source import DocumentSource
from asteria.errors import SourceDeniedError, SourceResponseError, SourceUnavailableError

SOURCE_NAME = "synthetic-documents"


def load_items(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("synthetic") is not True:
        raise ValueError(f"{path.name} is not marked as synthetic, so it was not loaded.")
    items: list[dict[str, Any]] = data["items"]
    return items


class SyntheticSource:
    """Return documents in a fixed order, a page at a time."""

    name = SOURCE_NAME

    def __init__(self, documents: list[dict[str, Any]], page_size: int = 5) -> None:
        self._documents = documents
        self._page_size = page_size

    def fetch_page(self, cursor: str | None) -> str:
        start = 0
        if cursor is not None:
            prefix, _, number = cursor.partition(":")
            if prefix != "after" or not number.isdecimal():
                raise SourceResponseError("The document service does not recognise this cursor.")
            start = int(number)
        end = min(start + self._page_size, len(self._documents))
        page = {
            "documents": self._documents[start:end],
            "cursor": f"after:{max(start, end)}",
            "has_more": end < len(self._documents),
        }
        return json.dumps(page)


class _Wrapper:
    def __init__(self, source: DocumentSource) -> None:
        self._source = source

    @property
    def name(self) -> str:
        return self._source.name

    def fetch_page(self, cursor: str | None) -> str:
        return self._source.fetch_page(cursor)


class RepeatedPage(_Wrapper):
    """Deliver every page twice (SYN-007)."""

    def fetch_page(self, cursor: str | None) -> str:
        if cursor is not None and cursor.startswith("repeat|"):
            return super().fetch_page(cursor.removeprefix("repeat|") or None)
        page = json.loads(super().fetch_page(cursor))
        return json.dumps({**page, "cursor": f"repeat|{cursor or ''}", "has_more": True})


class NotResponding(_Wrapper):
    """Time out. After `failures` calls it recovers; None means that it never does (SYN-006)."""

    def __init__(self, source: DocumentSource, failures: int | None = None) -> None:
        super().__init__(source)
        self._failures = failures
        self.calls = 0

    def fetch_page(self, cursor: str | None) -> str:
        self.calls += 1
        if self._failures is None or self.calls <= self._failures:
            raise SourceUnavailableError("The document service did not respond.")
        return super().fetch_page(cursor)


class SlowToAnswer(_Wrapper):
    """Answer correctly, but late. The caller must decide how long to wait."""

    def __init__(self, source: DocumentSource, seconds: float) -> None:
        super().__init__(source)
        self._seconds = seconds
        self.answered = 0

    def fetch_page(self, cursor: str | None) -> str:
        time.sleep(self._seconds)
        page = super().fetch_page(cursor)
        self.answered += 1
        return page


class AccessDenied(_Wrapper):
    def __init__(self, source: DocumentSource) -> None:
        super().__init__(source)
        self.calls = 0

    def fetch_page(self, cursor: str | None) -> str:
        self.calls += 1
        raise SourceDeniedError("The document service refused access.")


class Edited(_Wrapper):
    """Change each document before it is sent, to break one rule at a time."""

    def __init__(
        self, source: DocumentSource, edit: Callable[[dict[str, Any]], dict[str, Any]]
    ) -> None:
        super().__init__(source)
        self._edit = edit

    def fetch_page(self, cursor: str | None) -> str:
        page = json.loads(super().fetch_page(cursor))
        return json.dumps({**page, "documents": [self._edit(d) for d in page["documents"]]})


def _change_text(document: dict[str, Any]) -> dict[str, Any]:
    if document["document_id"] != "REC-402":
        return document
    return {**document, "passages": [{"passage_id": "p1", "text": "Different text, same version."}]}


def _drop_version(document: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in document.items() if key != "document_version"}


SIMULATIONS = {
    "repeated-page": "Deliver every page twice",
    "short-outage": "Time out twice, then recover",
    "outage": "Never respond",
    "slow": "Answer after 30 seconds, which is too late",
    "denied": "Refuse access",
    "new-version": "Add version 2 of REC-402",
    "changed-content": "Change the text of REC-402 v1 without a new version",
    "missing-field": "Leave out document_version",
}


def build_source(sample_data: Path, simulate: str | None = None) -> DocumentSource:
    documents = load_items(sample_data / "documents.json")
    if simulate == "new-version":
        documents += load_items(sample_data / "documents-new-version.json")
    source = SyntheticSource(documents)
    match simulate:
        case "repeated-page":
            return RepeatedPage(source)
        case "short-outage":
            return NotResponding(source, failures=2)
        case "outage":
            return NotResponding(source)
        case "slow":
            return SlowToAnswer(source, seconds=30)
        case "denied":
            return AccessDenied(source)
        case "changed-content":
            return Edited(source, _change_text)
        case "missing-field":
            return Edited(source, _drop_version)
    return source
