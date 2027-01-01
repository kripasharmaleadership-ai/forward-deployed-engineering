"""Commands for the chapter exercises. Run `asteria --help` to see them."""

import argparse
import sys

import uvicorn
from sqlalchemy import Engine, inspect
from sqlalchemy.exc import OperationalError

from asteria import telemetry
from asteria.adapters.mock_provider import DelayedMock
from asteria.adapters.synthetic import SIMULATIONS, SOURCE_NAME, build_source
from asteria.config import Settings
from asteria.errors import (
    AsteriaError,
    ConfigurationError,
    DatabaseUnavailableError,
    NotFoundError,
)
from asteria.main import HOST, create_app
from asteria.services.evidence import EvidenceService
from asteria.services.refusals import recent_refusals
from asteria.services.seed import seed
from asteria.services.status import read_status
from asteria.services.sync import sync
from asteria.storage.database import connect, migrate, reset


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="asteria",
        description="Prepare evidence packets with invented records and a synthetic source.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup", help="create the tables and load the invented people and requests")

    run = commands.add_parser("sync", help="import documents from the synthetic service")
    run.add_argument(
        "--simulate",
        choices=SIMULATIONS,
        help="; ".join(f"{name}: {text}" for name, text in SIMULATIONS.items()),
    )
    run.add_argument("--from-start", action="store_true", help="read every page again")

    show = commands.add_parser("evidence", help="show what supports a request and what is missing")
    show.add_argument("request_id")
    show.add_argument("--as", dest="user", required=True, help="invented user, such as nina")

    quote = commands.add_parser("passage", help="show one exact passage, such as REC-402 1 p2")
    quote.add_argument("document_id")
    quote.add_argument("version", type=int)
    quote.add_argument("passage_id")
    quote.add_argument("--request", required=True)
    quote.add_argument("--as", dest="user", required=True, help="invented user, such as nina")

    web = commands.add_parser("web", help="open the web pages and API to this computer only")
    web.add_argument("--port", type=int, default=8000)

    commands.add_parser("status", help="show what works now, and what was not checked")

    refused = commands.add_parser("refusals", help="show who was refused, what action, and when")
    refused.add_argument("--limit", type=int, default=20, help="how many to show, newest first")

    wipe = commands.add_parser("reset", help="delete every row in the local database")
    wipe.add_argument("--confirm", metavar="DATABASE_NAME")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        settings = Settings()
        engine = connect(settings)
        telemetry.start(settings.telemetry)
        try:
            return _run(args, settings, engine)
        except OperationalError as error:
            raise DatabaseUnavailableError from error
        finally:
            telemetry.stop()
            engine.dispose()
    except AsteriaError as error:
        print(f"{error.code}: {error.message}\nNext: {error.next_action}", file=sys.stderr)
        return 1


def _run(args: argparse.Namespace, settings: Settings, engine: Engine) -> int:
    if args.command != "setup" and not inspect(engine).has_table("sync_state"):
        raise ConfigurationError("The database has no tables yet.", "Run: asteria setup")
    if args.command in ("web", "refusals", "status") and not inspect(engine).has_table("refusals"):
        raise ConfigurationError("The database needs the newer tables.", "Run: asteria setup")
    match args.command:
        case "setup":
            migrate(engine)
            added = seed(engine, settings.sample_data)
            print("Tables are ready.")
            for table, count in added.items():
                print(f"  {table}: {count} added")
        case "sync":
            if args.simulate:
                print(f"Simulation: {SIMULATIONS[args.simulate]}", flush=True)
            result = sync(
                engine,
                build_source(settings.sample_data, args.simulate),
                from_start=args.from_start,
            )
            print(
                f"Import finished from the synthetic service.\n"
                f"  Pages: {result.pages}\n"
                f"  Added: {result.added}\n"
                f"  Already stored: {result.already_stored}\n"
                f"  Retries: {result.retries}"
            )
        case "evidence":
            _print_evidence(EvidenceService(engine, SOURCE_NAME), args.user, args.request_id)
        case "passage":
            _print_passage(EvidenceService(engine, SOURCE_NAME), args)
        case "web":
            print(f"Open http://{HOST}:{args.port} (stop with Ctrl+C)", flush=True)
            delay = settings.draft_delay_ms / 1000
            provider = DelayedMock(delay, settings.draft_delay_every) if delay else None
            app = create_app(engine, provider)
            uvicorn.run(app, host=settings.web_host(), port=args.port, access_log=False)
        case "status":
            return _print_status(engine)
        case "refusals":
            _print_refusals(engine, args.limit)
        case "reset":
            reset(engine, settings, args.confirm)
            print(f"Every row in '{settings.db_name}' was deleted. Run: asteria setup")
        case _:
            raise NotFoundError("Unknown command.")
    return 0


def _print_status(engine: Engine) -> int:
    """Only counts and codes, because an operator may not open evidence."""
    now = read_status(engine, SOURCE_NAME)
    last = f"{now.last_success_at:%Y-%m-%d %H:%M} UTC" if now.last_success_at else "never"
    print(f"Release:     {now.release}, tables {now.tables}")
    print("Database:    ready")
    if now.source_checked:
        print(f"Documents:   checked {last}")
    else:
        print(f"Documents:   NOT CHECKED. {now.problem} Last complete import: {last}")
    print(f"Packets:     {now.packets or 'none'}")
    print(f"Follow-ups:  {now.queued} recorded, nothing sent")
    print(f"Failed drafts in the last day: {now.failed_drafts or 'none'}")
    return 0 if now.source_checked else 1


def _print_evidence(service: EvidenceService, user: str, request_id: str) -> None:
    view = service.report(user, request_id)
    report = view.report
    request = report.request
    day = request.service_date or request.service_date_status.value.lower()
    print(f"{request.request_id} (invented data)")
    print(f"  Received:     {request.received_at:%Y-%m-%d}")
    print(f"  Service date: {day}")
    print(f"  Policy:       {report.policy.selected.label if report.policy.selected else 'none'}")
    print(f"                {report.policy.reason}")
    print(f"  Evidence:     {'COMPLETE' if report.complete else 'PARTIAL'}")
    if not view.source_checked:
        if view.last_success_at:
            when = f"The last complete import was {view.last_success_at:%Y-%m-%d %H:%M} UTC."
            print(f"  Warning:      the last import did not finish. {when}")
        else:
            print("  Warning:      no import has finished yet.")
    print("\nUsed")
    for document in report.used:
        print(f"  {document.label} ({document.document_type.value.replace('_', ' ')})")
        for passage in document.passages:
            print(f"    {passage.passage_id}: {passage.text}")
    if not report.used:
        print("  Nothing yet")
    if report.left_out:
        print("\nLeft out")
        for item in report.left_out:
            print(f"  {item.label}: {item.reason}")
    if report.gaps:
        print("\nGaps")
        for gap in report.gaps:
            print(f"  {gap.kind.value}: {gap.item}")
            print(f"    Owner: {gap.owner}")
            print(f"    Next:  {gap.next_action}")


def _print_refusals(engine: Engine, limit: int) -> None:
    rows = recent_refusals(engine, max(limit, 0))
    for row in rows:
        when = f"{row.created_at:%Y-%m-%d %H:%M:%S} UTC"
        print(f"{when}  {row.actor_id}  {row.code}  {row.action}  {row.trace_id}")
    if not rows:
        print("No refused attempts were recorded.")


def _print_passage(service: EvidenceService, args: argparse.Namespace) -> None:
    view = service.passage(args.user, args.request, args.document_id, args.version, args.passage_id)
    print(f"{view.document} {view.passage_id}: {view.text}")
    print(f"  Source:       {view.source_system}")
    print(f"  Retrieved:    {view.retrieved_at:%Y-%m-%d %H:%M} UTC")
    print(f"  Content hash: {view.content_hash}")
    if view.newer_version:
        print(f"  Note:         version {view.newer_version} exists. This older text was kept.")


if __name__ == "__main__":
    sys.exit(main())
