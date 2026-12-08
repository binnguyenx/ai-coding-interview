from decimal import Decimal

import pytest

from tradebook.feed import FeedFormatError, parse_feed

HEADER = (
    "event_id,event_type,trade_id,version,account,symbol,side,"
    "quantity,price,fee,executed_at"
)


def test_parses_and_normalizes_a_row():
    result = parse_feed(
        [HEADER, "E1,new,T1,1,alpha, aapl ,buy,100,180.10,1.00,2026-03-10T10:30:00-04:00"]
    )
    (event,) = result.events
    assert (event.account, event.symbol) == ("ALPHA", "AAPL")
    assert event.price == Decimal("180.10")
    assert event.executed_at.utcoffset() is not None
    assert result.rejects == []


def test_bad_rows_are_rejected_with_their_line_number():
    result = parse_feed(
        [
            HEADER,
            "E1,NEW,T1,1,ALPHA,AAPL,BUY,ten,180,1,2026-03-10T14:30:00+00:00",
            "E2,NEW,T2,1,ALPHA,AAPL,BUY,10,180,1,2026-03-10T14:30:00+00:00",
            "E3,NEW,T3,1,ALPHA,AAPL,BUY,10,180,1,2026-03-10T14:30:00",
        ]
    )
    assert [e.event_id for e in result.events] == ["E2"]
    assert [r.line for r in result.rejects] == [2, 4]
    assert "quantity" in result.rejects[0].reason
    assert "offset" in result.rejects[1].reason


def test_missing_column_fails_the_file():
    with pytest.raises(FeedFormatError, match="executed_at"):
        parse_feed([HEADER.replace(",executed_at", "")])
