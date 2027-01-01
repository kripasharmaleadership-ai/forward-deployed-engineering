"""Optional timing records, made with OpenTelemetry. They are off by default.

Each record is one line of JSON. Only the names listed here are written, so a new attribute, or one
that a library adds, stays out until someone allows it. These records help to find a fault. They are
not the history of the work: records may be dropped, but history may not.
"""

import json
import logging
import sys
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from typing import Any, TextIO

from opentelemetry.context import Context
from opentelemetry.metrics import Histogram
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import (
    HistogramDataPoint,
    MetricExporter,
    MetricExportResult,
    MetricsData,
    PeriodicExportingMetricReader,
)
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import ReadableSpan, TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SpanExporter, SpanExportResult
from opentelemetry.trace import INVALID_SPAN, NoOpTracer, Span, Tracer, get_current_span

from asteria import __version__
from asteria.errors import AsteriaError

ALLOWED = {
    "http.request.method",
    "http.route",  # The template, such as /packets/{packet_id}. Never the address.
    "http.response.status_code",
    "error.code",
    "provider.mode",
    "attempt",
}
FIELDS = {
    *("kind", "name", "release", "trace_id", "span_id", "parent_id", "start", "duration_ms"),
    *("count", "sum_ms", "buckets", "bounds_ms"),
}
QUEUE = 2048  # When this many records wait, new ones are dropped. Memory cannot grow without end.
BOUNDS = (5, 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000)
METHODS = {"GET", "POST", "PATCH", "HEAD"}

log = logging.getLogger("asteria.telemetry")
_tracer: Tracer = NoOpTracer()
_requests: Histogram | None = None
_traces: TracerProvider | None = None
_meters: MeterProvider | None = None


def _allowed(attributes: Any) -> dict[str, Any]:
    return {k: v for k, v in (attributes or {}).items() if k in ALLOWED}


def _write(out: TextIO, records: list[dict[str, Any]]) -> bool:
    try:
        out.write("".join(json.dumps({**r, "release": __version__}) + "\n" for r in records))
        out.flush()
    except (OSError, ValueError) as error:
        log.warning("%s timing records were lost: %s", len(records), type(error).__name__)
        return False
    return True


class _Spans(SpanExporter):
    def __init__(self, out: TextIO) -> None:
        self._out = out

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        # Events and status text are not written: an exception message may contain a note.
        written = _write(self._out, [_span(s) for s in spans])
        return SpanExportResult.SUCCESS if written else SpanExportResult.FAILURE


def _span(span: ReadableSpan) -> dict[str, Any]:
    start, end = span.start_time or 0, span.end_time or 0
    assert span.context is not None  # noqa: S101 - a finished span always has one
    return {
        "kind": "span",
        "name": span.name,
        "trace_id": f"{span.context.trace_id:032x}",
        "span_id": f"{span.context.span_id:016x}",
        "parent_id": f"{span.parent.span_id:016x}" if span.parent else None,
        "start": start // 1_000_000,
        "duration_ms": round((end - start) / 1e6, 2),
        **_allowed(span.attributes),
    }


class _Metrics(MetricExporter):
    def __init__(self, out: TextIO) -> None:
        super().__init__()
        self._out = out

    def export(
        self, metrics_data: MetricsData, timeout_millis: float = 10_000, **_: Any
    ) -> MetricExportResult:
        records = [
            {
                "kind": "metric",
                "name": metric.name,
                "count": point.count,
                "sum_ms": round(point.sum, 2),
                "buckets": list(point.bucket_counts),
                "bounds_ms": list(point.explicit_bounds),
                **_allowed(point.attributes),
            }
            for resource in metrics_data.resource_metrics
            for scope in resource.scope_metrics
            for metric in scope.metrics
            for point in metric.data.data_points
            if isinstance(point, HistogramDataPoint)
        ]
        written = not records or _write(self._out, records)
        return MetricExportResult.SUCCESS if written else MetricExportResult.FAILURE

    def force_flush(self, timeout_millis: float = 10_000) -> bool:
        return True

    def shutdown(self, timeout_millis: float = 30_000, **_: Any) -> None:
        pass


def start(mode: str, out: TextIO | None = None) -> None:
    global _tracer, _requests, _traces, _meters
    stop()
    if mode == "off":
        return
    target = out or sys.stdout
    # An empty resource: the default one reads names and values from the environment.
    nothing = Resource.get_empty()
    _traces = TracerProvider(resource=nothing)
    _traces.add_span_processor(BatchSpanProcessor(_Spans(target), max_queue_size=QUEUE))
    _tracer = _traces.get_tracer("asteria", __version__)
    reader = PeriodicExportingMetricReader(_Metrics(target), export_interval_millis=15_000)
    _meters = MeterProvider([reader], resource=nothing)
    _requests = _meters.get_meter("asteria", __version__).create_histogram(
        "http.server.request.duration", unit="ms", explicit_bucket_boundaries_advisory=BOUNDS
    )


def flush() -> None:
    if _traces and _meters:
        _traces.force_flush()
        _meters.force_flush()


def stop() -> None:
    """Write what is waiting, then turn the records off."""
    global _tracer, _requests, _traces, _meters
    if _traces and _meters:
        _traces.shutdown()
        _meters.shutdown()
    _tracer, _requests, _traces, _meters = NoOpTracer(), None, None, None


@contextmanager
def step(name: str, **attributes: str | int) -> Iterator[Span]:
    """Time one step. Attribute names use `_` here and `.` in the record."""
    with _tracer.start_as_current_span(
        name,
        attributes={k.replace("_", "."): v for k, v in attributes.items()},
        record_exception=False,
        set_status_on_exception=False,
    ) as span:
        try:
            yield span
        except Exception as error:
            span.set_attribute("error.code", _code(error))
            raise


@contextmanager
def web_request() -> Iterator[Span]:
    """The first step of a web request. A trace ID that the caller sends is not used."""
    with _tracer.start_as_current_span(
        "http.request", context=Context(), record_exception=False, set_status_on_exception=False
    ) as span:
        yield span


def trace_of(span: Span) -> str | None:
    """The ID to show to the user, or None when the records are off."""
    context = span.get_span_context()
    return f"{context.trace_id:032x}" if span is not INVALID_SPAN and context.is_valid else None


def note_error(code: str) -> None:
    get_current_span().set_attribute("error.code", code)


def finish_request(span: Span, method: str, route: str, status: int, seconds: float) -> None:
    labels: dict[str, str | int] = {
        "http.request.method": method if method in METHODS else "OTHER",
        "http.route": route,
        "http.response.status_code": status,
    }
    span.set_attributes(labels)
    if _requests:
        _requests.record(seconds * 1000, labels)


def _code(error: Exception) -> str:
    return error.code if isinstance(error, AsteriaError) else "INTERNAL"
