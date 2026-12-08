"""Domain types shared across the trade book."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal
from enum import Enum

ZERO = Decimal("0")

PositionKey = tuple[str, str]


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

    @property
    def sign(self) -> int:
        return 1 if self is Side.BUY else -1


class EventType(str, Enum):
    NEW = "NEW"
    CORRECT = "CORRECT"
    CANCEL = "CANCEL"


@dataclass(frozen=True)
class TradeEvent:
    """A single message from a venue about one trade."""

    event_id: str
    event_type: EventType
    trade_id: str
    version: int
    account: str
    symbol: str
    side: Side
    quantity: int
    price: Decimal
    fee: Decimal
    executed_at: datetime


@dataclass(frozen=True)
class Trade:
    """The current state of a trade after all of its events."""

    trade_id: str
    version: int
    account: str
    symbol: str
    side: Side
    quantity: int
    price: Decimal
    fee: Decimal
    executed_at: datetime

    @classmethod
    def from_event(cls, event: TradeEvent) -> Trade:
        return cls(
            trade_id=event.trade_id,
            version=event.version,
            account=event.account,
            symbol=event.symbol,
            side=event.side,
            quantity=event.quantity,
            price=event.price,
            fee=event.fee,
            executed_at=event.executed_at,
        )

    @property
    def key(self) -> PositionKey:
        return (self.account, self.symbol)

    @property
    def signed_quantity(self) -> int:
        return self.side.sign * self.quantity

    @property
    def notional(self) -> Decimal:
        return self.price * self.quantity


@dataclass(frozen=True)
class Position:
    """Holding in one symbol for one account, valued at average cost."""

    account: str
    symbol: str
    quantity: int = 0
    average_cost: Decimal = ZERO
    realized_pnl: Decimal = ZERO
    fees: Decimal = ZERO
    trade_count: int = 0

    def unrealized_pnl(self, mark: Decimal) -> Decimal:
        return (mark - self.average_cost) * self.quantity


def utc_date(moment: datetime) -> date:
    """Calendar date of ``moment`` in UTC."""
    return moment.astimezone(timezone.utc).date()
