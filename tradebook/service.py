"""Application facade used by the CLI and by the desk screens."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from .feed import Reject, load_feed
from .ledger import ApplyResult, LedgerError, TradeLedger
from .models import Position, Trade, TradeEvent
from .positions import PositionBook


@dataclass
class IngestSummary:
    applied: int = 0
    duplicates: int = 0
    stale: int = 0
    errors: list[str] = field(default_factory=list)
    rejects: list[Reject] = field(default_factory=list)


class TradeBook:
    """A long-lived book. Files and events may arrive at any time of day."""

    def __init__(self) -> None:
        self._ledger = TradeLedger()
        self._positions = PositionBook(self._ledger)

    def ingest_file(self, path: str | Path) -> IngestSummary:
        feed = load_feed(path)
        summary = self.ingest(feed.events)
        summary.rejects.extend(feed.rejects)
        return summary

    def ingest(self, events: Iterable[TradeEvent]) -> IngestSummary:
        summary = IngestSummary()
        for event in events:
            try:
                result = self._ledger.apply(event)
            except LedgerError as exc:
                summary.errors.append(f"{event.event_id}: {exc}")
                continue

            if result is ApplyResult.DUPLICATE:
                summary.duplicates += 1
            elif result is ApplyResult.STALE:
                summary.stale += 1
            else:
                summary.applied += 1
                self._positions.invalidate(event.account, event.symbol)
        return summary

    def position(self, account: str, symbol: str) -> Position:
        return self._positions.get(account.upper(), symbol.upper())

    def positions(self, account: str | None = None) -> list[Position]:
        return self._positions.all(account.upper() if account else None)

    def trades(self, account: str | None = None) -> list[Trade]:
        trades = self._ledger.trades()
        if account:
            trades = [t for t in trades if t.account == account.upper()]
        return trades
