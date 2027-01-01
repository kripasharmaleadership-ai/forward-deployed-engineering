"""Put the parts together and serve them on this computer only."""

import logging
import time
import traceback
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy import Engine, text
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException
from starlette.middleware.trustedhost import TrustedHostMiddleware

from asteria import __version__, telemetry
from asteria.adapters.mock_provider import MockProvider
from asteria.adapters.provider import DraftProvider
from asteria.adapters.synthetic import SOURCE_NAME
from asteria.api import routes
from asteria.api.common import USER_COOKIE, error_body, status_of
from asteria.errors import AsteriaError, DatabaseUnavailableError, InputError, NotFoundError
from asteria.services.evidence import EvidenceService
from asteria.services.follow_ups import FollowUpService
from asteria.services.packets import PacketService
from asteria.services.refusals import record_refusal
from asteria.trace import start_trace, trace_id
from asteria.web import pages

log = logging.getLogger("asteria")
HOST = "127.0.0.1"
REFUSALS = {404: "NOT_FOUND", 403: "FORBIDDEN_ACTION"}
MAX_BODY = 64_000  # bytes. The longest note is far smaller.
HEADERS = {
    "Content-Security-Policy": "default-src 'none'; style-src 'self'; form-action 'self'; "
    "base-uri 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
    "Cache-Control": "no-store",
}


class InternalError(AsteriaError):
    code = "INTERNAL"
    next_action = "Try again. If it happens again, contact support with this reference."
    retryable = True


class TooLargeError(AsteriaError):
    code = "TOO_LARGE"
    next_action = "Send less text."


class OtherSiteError(AsteriaError):
    code = "OTHER_SITE"
    next_action = "Open this application directly and try again."


def create_app(engine: Engine, provider: DraftProvider | None = None) -> FastAPI:
    evidence = EvidenceService(engine, SOURCE_NAME)
    packets = PacketService(engine, evidence, provider or MockProvider())

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        packets.interrupt_unfinished()
        yield

    # The interactive API pages load scripts from the internet, so they are turned off.
    app = FastAPI(
        title="Asteria Evidence Assistant (invented data, local practice only)",
        version=__version__,
        docs_url=None,
        redoc_url=None,
        openapi_url="/api/v1/openapi.json",
        lifespan=lifespan,
    )
    app.state.evidence = evidence
    app.state.packets = packets
    app.state.follow_ups = FollowUpService(engine, evidence, packets)
    app.include_router(routes.router)
    app.include_router(pages.router)
    app.mount("/static", StaticFiles(directory=Path(pages.__file__).parent / "static"))

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/health/ready")
    def ready() -> JSONResponse:
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1 FROM packets, queue_items, refusals LIMIT 1"))
        except SQLAlchemyError:
            return JSONResponse({"status": "unavailable"}, 503)
        return JSONResponse({"status": "ok"})

    def report(request: Request, error: AsteriaError, status: int) -> Response:
        telemetry.note_error(error.code)
        if request.url.path.startswith("/api/"):
            return JSONResponse(error_body(error).model_dump(), status)
        page = pages.error_page(error, request.cookies.get(USER_COOKIE))
        page.status_code = status
        return page

    @app.exception_handler(AsteriaError)
    async def expected(request: Request, error: AsteriaError) -> Response:
        return report(request, error, status_of(error))

    @app.exception_handler(OperationalError)
    @app.exception_handler(PoolTimeoutError)
    async def no_database(request: Request, error: Exception) -> Response:
        log.error("%s %s", trace_id(), type(error).__name__)
        return report(request, DatabaseUnavailableError(), 503)

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, error: RequestValidationError) -> Response:
        # Name the fields, but do not repeat the values.
        fields = sorted({".".join(str(p) for p in e["loc"][1:]) for e in error.errors()})
        problem = InputError(f"Check these values: {', '.join(f for f in fields if f) or 'body'}.")
        return report(request, problem, 422)

    @app.exception_handler(HTTPException)
    async def http_problem(request: Request, error: HTTPException) -> Response:
        if error.status_code == 404:
            return report(request, NotFoundError("This page was not found."), 404)
        return report(request, InputError("This request is not supported."), error.status_code)

    async def note_refusal(request: Request, status: int) -> None:
        """Pages answer some refusals themselves, so this looks at every finished answer."""
        route = request.scope.get("route")
        user = request.headers.get("x-practice-user") or request.cookies.get(USER_COOKIE)
        if status not in REFUSALS or route is None or not user:
            return
        # The route has no IDs in it: "/packets/{packet_id}", and not the packet that was asked for.
        action = f"{request.method} {route.path}"
        try:
            await run_in_threadpool(record_refusal, engine, user, action, REFUSALS[status])
        except SQLAlchemyError as error:
            log.error("%s a refusal was not recorded: %s", trace_id(), type(error).__name__)

    @app.middleware("http")
    async def protect(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        started = time.perf_counter()
        with telemetry.web_request() as span:
            start_trace(telemetry.trace_of(span))
            response = await answer(request, call_next)
            route = getattr(request.scope.get("route"), "path", "unmatched")
            took = time.perf_counter() - started
            telemetry.finish_request(span, request.method, route, response.status_code, took)
        return response

    async def answer(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        if _from_another_site(request):
            response = report(request, OtherSiteError("Another site sent this action."), 403)
        elif _too_large(request):
            response = report(request, TooLargeError("This request is too large."), 413)
        else:
            try:
                response = await call_next(request)
                await note_refusal(request, response.status_code)
            except Exception as error:
                # The message may contain a note or source text, so only the place is logged.
                place = "".join(traceback.format_tb(error.__traceback__)[-3:])
                log.error("%s %s\n%s", trace_id(), type(error).__name__, place)
                response = report(request, InternalError("Something went wrong."), 500)
        response.headers.update(HEADERS)
        response.headers["X-Trace-Id"] = trace_id()
        return response

    # Refuse other host names, so that another website cannot point its name at this server.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=[HOST, "localhost"])
    return app


def _too_large(request: Request) -> bool:
    """A body must state its size, so that it can be refused before it is read."""
    if "transfer-encoding" in request.headers:
        return True
    size = request.headers.get("content-length", "0")
    return not size.isdecimal() or int(size) > MAX_BODY


def _from_another_site(request: Request) -> bool:
    """The practice cookie is sent automatically, so check where each change comes from."""
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return False
    origin = request.headers.get("origin")
    if origin is not None:
        return origin != f"{request.url.scheme}://{request.headers.get('host', '')}"
    return request.headers.get("sec-fetch-site", "none") not in ("none", "same-origin")
