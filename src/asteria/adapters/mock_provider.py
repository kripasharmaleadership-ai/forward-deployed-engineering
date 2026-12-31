"""A fixed template that stands in for an AI model. It uses no network and costs nothing.

It gives the same answer every time. It shows that the workflow works, not that a model is good.
"""

import json
from collections.abc import Iterable
from datetime import date
from typing import Any

from asteria.domain.dates import read_dates
from asteria.domain.draft import DraftContext
from asteria.domain.models import DocumentType, ServiceDateStatus
from asteria.domain.packet import PassageCopy, SourceCopy


class MockProvider:
    mode = "mock"
    config_version = "template-1"

    def generate(self, context: DraftContext) -> str:
        claims = [_received(context), _service(context), _policy(context)]
        return json.dumps({"claims": [c for c in claims if c]})


def _received(context: DraftContext) -> dict[str, Any] | None:
    day = context.received_on
    found = _with_date(context, DocumentType.INTAKE, day)
    return _claim(f"The request was received on {_day(day)}.", found[:1])


def _service(context: DraftContext) -> dict[str, Any] | None:
    kind = DocumentType.SERVICE_CONFIRMATION
    if context.service_date:
        found = _with_date(context, kind, context.service_date)
        return _claim(f"The service took place on {_day(context.service_date)}.", found[:1])
    if context.service_date_status is ServiceDateStatus.DISPUTED:
        found = [(s, p) for s, p in _passages(context, kind) if read_dates(p.text).found]
        if len({d for _, p in found for d in read_dates(p.text).found}) < 2:
            return None  # One record disagrees with the request. The gap explains it.
        return _claim("The records give different service dates.", found[:5])
    return None  # Unknown stays unknown. The gap says who can help.


def _policy(context: DraftContext) -> dict[str, Any] | None:
    if not context.policy or not context.service_date:
        return None
    text = [(s, p) for s, p in _passages(context, DocumentType.POLICY) if s.label == context.policy]
    return _claim(
        f"{context.policy} applies because it covers the service date, "
        f"{_day(context.service_date)}.",
        text[:1],
    )


def _passages(
    context: DraftContext, kind: DocumentType
) -> Iterable[tuple[SourceCopy, PassageCopy]]:
    return ((s, p) for s in context.sources if s.document_type is kind for p in s.passages)


def _with_date(
    context: DraftContext, kind: DocumentType, day: date
) -> list[tuple[SourceCopy, PassageCopy]]:
    return [(s, p) for s, p in _passages(context, kind) if day in read_dates(p.text).found]


def _claim(statement: str, found: list[tuple[SourceCopy, PassageCopy]]) -> dict[str, Any] | None:
    if not found:
        return None
    citations = [
        {
            "document_id": source.document_id,
            "version": source.version,
            "passage_id": passage.passage_id,
            "quote": passage.text,
        }
        for source, passage in found
    ]
    return {"statement": statement, "citations": citations}


def _day(day: date) -> str:
    return f"{day.day} {day:%B %Y}"
