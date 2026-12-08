from datetime import datetime, timedelta, timezone
from decimal import Decimal

from tradebook import TradeBook

OPEN = datetime(2026, 3, 10, 14, 0, tzinfo=timezone.utc)


def at(minutes):
    return OPEN + timedelta(minutes=minutes)


def test_buys_are_averaged_and_sells_realize(make_event):
    book = TradeBook()
    book.ingest(
        [
            make_event("T1", quantity=100, price="10", executed_at=at(0)),
            make_event("T2", quantity=100, price="12", executed_at=at(1)),
            make_event("T3", side="SELL", quantity=50, price="15", executed_at=at(2)),
        ]
    )
    position = book.position("ALPHA", "AAPL")
    assert position.quantity == 150
    assert position.average_cost == Decimal("11")
    assert position.realized_pnl == Decimal("200")


def test_selling_through_zero_opens_a_short(make_event):
    book = TradeBook()
    book.ingest(
        [
            make_event("T1", quantity=100, price="10", executed_at=at(0)),
            make_event("T2", side="SELL", quantity=150, price="13", executed_at=at(1)),
        ]
    )
    position = book.position("ALPHA", "AAPL")
    assert position.quantity == -50
    assert position.average_cost == Decimal("13")
    assert position.realized_pnl == Decimal("300")


def test_closed_position_is_still_reported(make_event):
    book = TradeBook()
    book.ingest(
        [
            make_event("T1", quantity=100, price="10", executed_at=at(0)),
            make_event("T2", side="SELL", quantity=100, price="11", executed_at=at(1)),
        ]
    )
    (position,) = book.positions()
    assert position.quantity == 0
    assert position.realized_pnl == Decimal("100")


def test_position_follows_a_price_correction(make_event):
    book = TradeBook()
    book.ingest([make_event("T1", quantity=100, price="10")])
    assert book.position("ALPHA", "AAPL").average_cost == Decimal("10")

    book.ingest([make_event("T1", "CORRECT", version=2, quantity=100, price="10.5")])
    assert book.position("ALPHA", "AAPL").average_cost == Decimal("10.5")


def test_positions_can_be_limited_to_an_account(make_event):
    book = TradeBook()
    book.ingest([make_event("T1"), make_event("T2", account="BETA")])
    assert [p.account for p in book.positions("beta")] == ["BETA"]
