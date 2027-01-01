"""One ID for each web request, so that a user's error can be matched to a log line."""

import uuid
from contextvars import ContextVar

_current: ContextVar[str | None] = ContextVar("trace_id", default=None)


def start_trace(value: str | None = None) -> str:
    """Use the ID of the timing records when they are on, so that one ID finds both."""
    value = value or uuid.uuid4().hex
    _current.set(value)
    return value


def trace_id() -> str:
    return _current.get() or start_trace()
