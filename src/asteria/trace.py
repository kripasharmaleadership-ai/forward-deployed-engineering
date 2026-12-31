"""One ID for each web request, so that a user's error can be matched to a log line."""

import uuid
from contextvars import ContextVar

_current: ContextVar[str | None] = ContextVar("trace_id", default=None)


def start_trace() -> str:
    value = uuid.uuid4().hex
    _current.set(value)
    return value


def trace_id() -> str:
    return _current.get() or start_trace()
