"""Command line entry point: ``python -m tradebook``."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from .feed import FeedFormatError, load_marks
from .reports import activity_rows, blotter_rows, position_rows, render
from .service import IngestSummary, TradeBook


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tradebook")
    commands = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("feeds", nargs="+", help="feed files, in arrival order")
    common.add_argument("--account", help="limit output to one account")
    common.add_argument("--format", choices=("table", "json"), default="table")

    positions = commands.add_parser(
        "positions", parents=[common], help="positions after loading every feed"
    )
    positions.add_argument("--marks", help="mark file for unrealized P&L")

    commands.add_parser("blotter", parents=[common], help="list live trades")
    commands.add_parser("activity", parents=[common], help="volume per trade date")
    commands.add_parser(
        "replay", parents=[common], help="show positions after each feed, as a desk would"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return _run(args)
    except (FeedFormatError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def _run(args: argparse.Namespace) -> int:
    book = TradeBook()

    for feed in args.feeds:
        _report_problems(feed, book.ingest_file(feed))
        if args.command == "replay":
            print(f"== after {feed}")
            print(render(position_rows(book.positions(args.account)), args.format))
            print()

    if args.command == "positions":
        marks = load_marks(args.marks) if args.marks else None
        rows = position_rows(book.positions(args.account), marks)
        print(render(rows, args.format))
    elif args.command == "blotter":
        print(render(blotter_rows(book.trades(args.account)), args.format))
    elif args.command == "activity":
        print(render(activity_rows(book.trades(args.account)), args.format))
    return 0


def _report_problems(feed: str, summary: IngestSummary) -> None:
    for reject in summary.rejects:
        print(f"{feed}:{reject.line}: rejected: {reject.reason}", file=sys.stderr)
    for error in summary.errors:
        print(f"{feed}: {error}", file=sys.stderr)
