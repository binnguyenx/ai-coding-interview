from datetime import datetime, timezone
from decimal import Decimal
from itertools import count

import pytest

from tradebook.models import EventType, Side, TradeEvent


@pytest.fixture
def make_event():
    """Build events with sensible defaults and a fresh event id each time."""
    ids = count(1)

    def _make(trade_id="T1", event_type="NEW", **overrides):
        fields = {
            "event_id": f"E{next(ids)}",
            "event_type": EventType(event_type),
            "trade_id": trade_id,
            "version": 1,
            "account": "ALPHA",
            "symbol": "AAPL",
            "side": "BUY",
            "quantity": 100,
            "price": "10",
            "fee": "0",
            "executed_at": datetime(2026, 3, 10, 14, 0, tzinfo=timezone.utc),
        }
        fields.update(overrides)
        fields["side"] = Side(fields["side"])
        fields["price"] = Decimal(fields["price"])
        fields["fee"] = Decimal(fields["fee"])
        return TradeEvent(**fields)

    return _make
