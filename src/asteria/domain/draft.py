"""The contract for a drafted packet, and the checks that every draft must pass.

A draft provider is not trusted. These checks find invented citations, altered quotes, and wrong
known facts. They cannot tell whether a real quote supports the sentence beside it. A person must.
"""

import re
from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from asteria.domain.models import DocumentType, ServiceDateStatus
from asteria.domain.packet import Citation, Claim, PacketGap, Snapshot, SourceCopy
from asteria.errors import OutputValidationError


class DraftContext(BaseModel):
    """Everything a provider receives. Records that were left out are not here."""

    model_config = ConfigDict(frozen=True)

    received_on: date
    service_date: date | None
    service_date_status: ServiceDateStatus
    policy: str | None
    sources: tuple[SourceCopy, ...]
    gaps: tuple[PacketGap, ...]


class _Strict(BaseModel):
    # Unknown fields are refused, so a draft cannot add a "decision" or an "action".
    model_config = ConfigDict(extra="forbid", strict=True)


class _CitationOut(_Strict):
    document_id: Annotated[str, Field(min_length=1, max_length=100)]
    version: int
    passage_id: Annotated[str, Field(min_length=1, max_length=100)]
    quote: Annotated[str, Field(min_length=1, max_length=2000)]


class _ClaimOut(_Strict):
    statement: Annotated[str, Field(min_length=1, max_length=500)]
    citations: Annotated[list[_CitationOut], Field(min_length=1, max_length=5)]


class _DraftOut(_Strict):
    claims: Annotated[list[_ClaimOut], Field(max_length=20)]


def context_for(snapshot: Snapshot) -> DraftContext:
    return DraftContext(
        received_on=snapshot.received_on,
        service_date=snapshot.service_date,
        service_date_status=snapshot.service_date_status,
        policy=snapshot.policy,
        sources=snapshot.sources,
        gaps=snapshot.gaps,
    )


def check_draft(raw: str, snapshot: Snapshot) -> tuple[Claim, ...]:
    """Return the statements, or raise an error that names the failed check."""
    try:
        draft = _DraftOut.model_validate_json(raw)
    except ValidationError:
        # The original error can repeat the draft's text, so it is not kept.
        raise OutputValidationError("BAD_STRUCTURE") from None
    claims = tuple(
        Claim(
            statement=c.statement,
            citations=tuple(Citation(**q.model_dump()) for q in c.citations),
        )
        for c in draft.claims
    )
    check_claims(claims, snapshot)
    return claims


def check_claims(claims: tuple[Claim, ...], snapshot: Snapshot) -> None:
    passages = {
        (s.document_id, s.version, p.passage_id): p.text
        for s in snapshot.sources
        for p in s.passages
    }
    for claim in claims:
        if not claim.statement.strip():
            raise OutputValidationError("BAD_STRUCTURE")
        for quote in claim.citations:
            text = passages.get((quote.document_id, quote.version, quote.passage_id))
            if text is None:
                raise OutputValidationError("UNKNOWN_CITATION")
            if not quote.quote.strip() or quote.quote not in text:
                raise OutputValidationError("QUOTE_MISMATCH")
        _check_known_facts(claim, snapshot)

    # Friday's lesson: a chosen policy without its passage cannot be checked by the reviewer.
    policy_text = [s for s in snapshot.sources if s.document_type is DocumentType.POLICY]
    if policy_text and not any(_cites_policy(c, snapshot) for c in claims):
        raise OutputValidationError("POLICY_NOT_EXPLAINED")
    if snapshot.sources and not claims:
        raise OutputValidationError("EMPTY_DRAFT")


def _cites_policy(claim: Claim, snapshot: Snapshot) -> bool:
    return any(q.label == snapshot.policy for q in claim.citations)


POLICY_LABEL = re.compile(r"\bPOL-[A-Z0-9-]+(?: v\d+)?\b", re.IGNORECASE)
_MONTH = "January|February|March|April|May|June|July|August|September|October|November|December"
_DATES = [
    (re.compile(rf"\b\d{{1,2}} (?:{_MONTH}) \d{{4}}\b", re.IGNORECASE), "%d %B %Y"),
    (re.compile(rf"\b(?:{_MONTH}) \d{{1,2}}, \d{{4}}\b", re.IGNORECASE), "%B %d, %Y"),
    (re.compile(r"\b\d{4}-\d{2}-\d{2}\b"), "%Y-%m-%d"),
]


def dates_in(text: str) -> set[date]:
    found = set()
    for pattern, layout in _DATES:
        for match in pattern.findall(text):
            try:
                found.add(datetime.strptime(match, layout).date())
            except ValueError:
                raise OutputValidationError("WRONG_DATE") from None
    return found


def _check_known_facts(claim: Claim, snapshot: Snapshot) -> None:
    """Compare dates and policy versions with the rules, not with the wording of a quote."""
    labels = set(POLICY_LABEL.findall(claim.statement))
    dates = dates_in(claim.statement)
    if labels:
        if labels != {snapshot.policy} or not _cites_policy(claim, snapshot):
            raise OutputValidationError("WRONG_POLICY")
        period = [dates_in(q.quote) for q in claim.citations if q.label == snapshot.policy]
        allowed = set().union(*period)
        if snapshot.service_date:
            allowed.add(snapshot.service_date)
    elif re.search(r"\bservices?\b", claim.statement, re.IGNORECASE):
        allowed = {snapshot.service_date} if snapshot.service_date else set()
    elif re.search(r"\breceived\b", claim.statement, re.IGNORECASE):
        allowed = {snapshot.received_on}
    else:
        allowed = set().union(*(dates_in(q.quote) for q in claim.citations))
    if not dates <= allowed:
        raise OutputValidationError("WRONG_DATE")
