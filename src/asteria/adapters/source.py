"""The agreement with the document service: what it sends, and how it can fail.

Every source, synthetic or real, returns raw JSON text. It is checked here before use.
"""

import hashlib
import json
from typing import Annotated, Protocol, Self

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    ValidationError,
    model_validator,
)

from asteria.domain.models import DocumentType
from asteria.errors import SourceResponseError

Text = Annotated[str, StringConstraints(min_length=1, max_length=5000, pattern=r"\S")]
Identifier = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9-]{0,63}$")]


class DocumentSource(Protocol):
    @property
    def name(self) -> str: ...

    def fetch_page(self, cursor: str | None) -> str:
        """Return the page after this cursor, as JSON. Raise a SourceError if that fails."""
        ...


class _Strict(BaseModel):
    # Strict: "1" is not accepted as 1. Forbid: a new field is reported, not ignored.
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)


class SourcePassage(_Strict):
    passage_id: Identifier
    text: Text


class SourceDocument(_Strict):
    document_id: Identifier
    document_version: Annotated[int, Field(ge=1)]
    document_type: DocumentType
    request_id: Identifier | None = None
    case_reference: Identifier | None = None
    team_id: Identifier
    updated_at: AwareDatetime
    passages: Annotated[list[SourcePassage], Field(min_length=1, max_length=200)]

    @model_validator(mode="after")
    def _passage_ids_are_unique(self) -> Self:
        if len({p.passage_id for p in self.passages}) != len(self.passages):
            raise ValueError("passage IDs must be unique in a document version")
        return self

    @property
    def content_hash(self) -> str:
        """The same content always gives the same hash. updated_at and layout do not affect it."""
        content = self.model_dump(mode="json", exclude={"updated_at"})
        canonical = json.dumps(content, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class SourcePage(_Strict):
    documents: Annotated[list[SourceDocument], Field(max_length=100)]
    cursor: Annotated[str, StringConstraints(min_length=1, max_length=200)]
    has_more: bool


def parse_page(raw: str) -> SourcePage:
    try:
        return SourcePage.model_validate_json(raw)
    except ValidationError as error:
        # Name the fields, but never repeat the values: they may be sensitive.
        fields = sorted(
            {".".join(str(part) for part in e["loc"]) or "page" for e in error.errors()}
        )
        raise SourceResponseError(
            f"The document service sent data that breaks the agreement: {', '.join(fields[:5])}."
        ) from None
