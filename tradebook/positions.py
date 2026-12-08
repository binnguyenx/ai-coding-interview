"""Average-cost positions derived from the ledger."""

from __future__ import annotations

from typing import Iterable

from .ledger import TradeLedger
from .models import ZERO, Position, PositionKey, Trade


def build_position(account: str, symbol: str, trades: Iterable[Trade]) -> Position:
    """Fold trades into a position using the average-cost method.

    Trades that extend a position move its average cost. Trades that reduce it
    realize P&L against the average cost. A trade that takes the position
    through zero closes it and opens the remainder at the trade price.
    """
    quantity = 0
    average_cost = ZERO
    realized = ZERO
    fees = ZERO
    count = 0

    for trade in trades:
        delta = trade.signed_quantity
        fees += trade.fee
        count += 1

        if quantity == 0 or (quantity > 0) == (delta > 0):
            total_cost = average_cost * abs(quantity) + trade.notional
            quantity += delta
            average_cost = total_cost / abs(quantity)
            continue

        direction = 1 if quantity > 0 else -1
        closed = min(abs(delta), abs(quantity))
        realized += (trade.price - average_cost) * closed * direction
        remaining = quantity + delta
        if remaining == 0:
            average_cost = ZERO
        elif (remaining > 0) != (quantity > 0):
            average_cost = trade.price
        quantity = remaining

    return Position(
        account=account,
        symbol=symbol,
        quantity=quantity,
        average_cost=average_cost,
        realized_pnl=realized,
        fees=fees,
        trade_count=count,
    )


class PositionBook:
    """Serves positions, rebuilding one only after its trades have changed.

    Desk screens poll positions far more often than trades arrive.
    """

    def __init__(self, ledger: TradeLedger) -> None:
        self._ledger = ledger
        self._cache: dict[PositionKey, Position] = {}

    def get(self, account: str, symbol: str) -> Position:
        key = (account, symbol)
        position = self._cache.get(key)
        if position is None:
            trades = self._ledger.trades_for(account, symbol)
            position = build_position(account, symbol, trades)
            self._cache[key] = position
        return position

    def all(self, account: str | None = None) -> list[Position]:
        return [
            self.get(*key)
            for key in self._ledger.keys()
            if account is None or key[0] == account
        ]

    def invalidate(self, account: str, symbol: str) -> None:
        self._cache.pop((account, symbol), None)
