"""Reading venue feed files and mark files.

A malformed row never stops a load. It is reported as a ``Reject`` so that
operations can follow up with the venue.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable, Mapping

from .models import ZERO, EventType, Side, TradeEvent

REQUIRED_COLUMNS = (
    "event_id",
    "event_type",
    "trade_id",
    "version",
    "account",
    "symbol",
    "side",
    "quantity",
    "price",
    "fee",
    "executed_at",
)


class FeedFormatError(Exception):
    """The file as a whole cannot be read as a feed."""


@dataclass(frozen=True)
class Reject:
    line: int
    reason: str


@dataclass
class FeedResult:
    events: list[TradeEvent] = field(default_factory=list)
    rejects: list[Reject] = field(default_factory=list)


def load_feed(path: str | Path) -> FeedResult:
    with open(path, newline="", encoding="utf-8") as handle:
        return parse_feed(handle)


def parse_feed(lines: Iterable[str]) -> FeedResult:
    reader = csv.DictReader(lines)
    missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
    if missing:
        raise FeedFormatError(f"missing columns: {', '.join(missing)}")

    result = FeedResult()
    for row in reader:
        try:
            result.events.append(parse_event(row))
        except ValueError as exc:
            result.rejects.append(Reject(line=reader.line_num, reason=str(exc)))
    return result


def parse_event(row: Mapping[str, str | None]) -> TradeEvent:
    quantity = _integer(row, "quantity")
    if quantity <= 0:
        raise ValueError("quantity must be positive")
    version = _integer(row, "version")
    if version < 1:
        raise ValueError("version must be at least 1")
    price = _decimal(row, "price")
    if price < ZERO:
        raise ValueError("price must not be negative")

    return TradeEvent(
        event_id=_text(row, "event_id"),
        event_type=EventType(_text(row, "event_type").upper()),
        trade_id=_text(row, "trade_id"),
        version=version,
        account=_text(row, "account").upper(),
        symbol=_text(row, "symbol").upper(),
        side=Side(_text(row, "side").upper()),
        quantity=quantity,
        price=price,
        fee=_decimal(row, "fee"),
        executed_at=_timestamp(row, "executed_at"),
    )


def load_marks(path: str | Path) -> dict[str, Decimal]:
    """Read a ``symbol,price`` file. Later rows replace earlier ones."""
    marks: dict[str, Decimal] = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            marks[_text(row, "symbol").upper()] = _decimal(row, "price")
    return marks


def _text(row: Mapping[str, str | None], column: str) -> str:
    value = (row.get(column) or "").strip()
    if not value:
        raise ValueError(f"{column} is required")
    return value


def _integer(row: Mapping[str, str | None], column: str) -> int:
    raw = _text(row, column)
    try:
        return int(raw)
    except ValueError:
        raise ValueError(f"{column} is not an integer: {raw!r}") from None


def _decimal(row: Mapping[str, str | None], column: str) -> Decimal:
    raw = _text(row, column)
    try:
        value = Decimal(raw)
    except InvalidOperation:
        raise ValueError(f"{column} is not a number: {raw!r}") from None
    if not value.is_finite():
        raise ValueError(f"{column} is not a number: {raw!r}")
    return value


def _timestamp(row: Mapping[str, str | None], column: str) -> datetime:
    raw = _text(row, column)
    try:
        value = datetime.fromisoformat(raw)
    except ValueError:
        raise ValueError(f"{column} is not a timestamp: {raw!r}") from None
    if value.tzinfo is None:
        raise ValueError(f"{column} has no UTC offset: {raw!r}")
    return value
