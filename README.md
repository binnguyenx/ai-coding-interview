# tradebook

Keeps an intraday ledger of trades from venue feeds and reports positions and
P&L by account. The same `TradeBook` object sits behind the command line and
the desk's position screens, where it stays up all day.

## Setup

Python 3.11 or newer. The application itself has no dependencies; the tests
need pytest.

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Usage

```
python -m tradebook positions data/fills_0310.csv --marks data/marks.csv
python -m tradebook blotter data/fills_0310.csv data/fills_0311.csv --account ALPHA
python -m tradebook activity data/fills_0310.csv data/fills_0311.csv
python -m tradebook replay data/fills_0310.csv data/fills_0311.csv
```

Every command takes `--format json`. Row-level problems go to stderr.

## Tests

```
python -m pytest
```

## Business rules

- `trade_id` identifies a trade. `event_id` identifies a message, and venues
  do resend messages.
- `NEW` opens a trade. `CORRECT` replaces every field of the trade.
  `CANCEL` removes the trade; its remaining columns are filled in by the venue
  for information only.
- A correction or cancel must carry a higher `version` than the trade has now.
  Older ones are ignored.
- Positions use the average-cost method, in order of execution. Trades executed
  at the same instant are taken in `trade_id` order.
- Realized P&L excludes fees, which are reported separately.
- Trade dates are UTC dates. Feed timestamps carry the venue's own offset.
- A position that has been closed out is still reported, with quantity 0, so
  that its realized P&L is visible.
