import pytest

from tradebook.ledger import ApplyResult, LedgerError, TradeLedger


def test_resent_event_is_a_duplicate(make_event):
    ledger = TradeLedger()
    event = make_event()
    assert ledger.apply(event) is ApplyResult.APPLIED
    assert ledger.apply(event) is ApplyResult.DUPLICATE
    assert len(ledger.trades()) == 1


def test_old_correction_is_stale(make_event):
    ledger = TradeLedger()
    ledger.apply(make_event())
    ledger.apply(make_event(event_type="CORRECT", version=3, quantity=70))
    result = ledger.apply(make_event(event_type="CORRECT", version=2, quantity=80))
    assert result is ApplyResult.STALE
    assert ledger.get("T1").quantity == 70


def test_correcting_an_unknown_trade_is_an_error(make_event):
    with pytest.raises(LedgerError, match="unknown"):
        TradeLedger().apply(make_event(event_type="CORRECT", version=2))


def test_cancelled_trade_cannot_be_corrected(make_event):
    ledger = TradeLedger()
    ledger.apply(make_event())
    ledger.apply(make_event(event_type="CANCEL", version=2))
    assert ledger.keys() == []
    with pytest.raises(LedgerError, match="cancelled"):
        ledger.apply(make_event(event_type="CORRECT", version=3))
