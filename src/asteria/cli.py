"""Commands for the chapter exercises. Run `asteria --help` to see them."""

import argparse
import sys

import uvicorn
from sqlalchemy import Engine, inspect

from asteria.adapters.synthetic import SIMULATIONS, SOURCE_NAME, build_source
from asteria.config import Settings
from asteria.errors import AsteriaError, ConfigurationError, NotFoundError
from asteria.main import HOST, create_app
from asteria.services.evidence import EvidenceService
from asteria.services.refusals import recent_refusals
from asteria.services.seed import seed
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
        try:
            _run(args, settings, engine)
        finally:
            engine.dispose()
    except AsteriaError as error:
        print(f"{error.code}: {error.message}\nNext: {error.next_action}", file=sys.stderr)
        return 1
    return 0


def _run(args: argparse.Namespace, settings: Settings, engine: Engine) -> None:
    if args.command != "setup" and not inspect(engine).has_table("sync_state"):
        raise ConfigurationError("The database has no tables yet.", "Run: asteria setup")
    if args.command in ("web", "refusals") and not inspect(engine).has_table("refusals"):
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
            uvicorn.run(create_app(engine), host=HOST, port=args.port, access_log=False)
        case "refusals":
            _print_refusals(engine, args.limit)
        case "reset":
            reset(engine, settings, args.confirm)
            print(f"Every row in '{settings.db_name}' was deleted. Run: asteria setup")
        case _:
            raise NotFoundError("Unknown command.")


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
