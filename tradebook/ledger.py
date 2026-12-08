"""The ledger holds the current state of every trade."""

from __future__ import annotations

from enum import Enum

from .models import EventType, PositionKey, Trade, TradeEvent


class LedgerError(Exception):
    """An event that contradicts the state of the ledger."""


class ApplyResult(Enum):
    APPLIED = "applied"
    DUPLICATE = "duplicate"
    STALE = "stale"


class TradeLedger:
    def __init__(self) -> None:
        self._trades: dict[str, Trade] = {}
        self._by_key: dict[PositionKey, dict[str, Trade]] = {}
        self._cancelled: set[str] = set()
        self._seen_events: set[str] = set()

    def apply(self, event: TradeEvent) -> ApplyResult:
        """Apply one event.

        Raises ``LedgerError`` if the event cannot be applied. A rejected event
        is not remembered, so the venue may send it again later.
        """
        if event.event_id in self._seen_events:
            return ApplyResult.DUPLICATE

        if event.event_type is EventType.NEW:
            self._open(event)
        else:
            current = self._require_live(event.trade_id)
            if event.version <= current.version:
                self._seen_events.add(event.event_id)
                return ApplyResult.STALE
            self._remove(current)
            if event.event_type is EventType.CORRECT:
                self._insert(Trade.from_event(event))
            else:
                self._cancelled.add(event.trade_id)

        self._seen_events.add(event.event_id)
        return ApplyResult.APPLIED

    def get(self, trade_id: str) -> Trade | None:
        return self._trades.get(trade_id)

    def trades(self) -> list[Trade]:
        return list(self._trades.values())

    def trades_for(self, account: str, symbol: str) -> list[Trade]:
        return list(self._by_key.get((account, symbol), {}).values())

    def keys(self) -> list[PositionKey]:
        """Every (account, symbol) that has at least one live trade."""
        return sorted(self._by_key)

    def _open(self, event: TradeEvent) -> None:
        if event.trade_id in self._trades or event.trade_id in self._cancelled:
            raise LedgerError(f"trade {event.trade_id} already exists")
        self._insert(Trade.from_event(event))

    def _require_live(self, trade_id: str) -> Trade:
        if trade_id in self._cancelled:
            raise LedgerError(f"trade {trade_id} is cancelled")
        trade = self._trades.get(trade_id)
        if trade is None:
            raise LedgerError(f"trade {trade_id} is unknown")
        return trade

    def _insert(self, trade: Trade) -> None:
        self._trades[trade.trade_id] = trade
        self._by_key.setdefault(trade.key, {})[trade.trade_id] = trade

    def _remove(self, trade: Trade) -> None:
        del self._trades[trade.trade_id]
        bucket = self._by_key[trade.key]
        del bucket[trade.trade_id]
        if not bucket:
            del self._by_key[trade.key]
