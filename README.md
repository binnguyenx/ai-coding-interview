# tradebook

tradebook keeps a running record of trades and reports what each account holds
and how much money it has made.

Trading venues send files of trade messages. tradebook reads them, works out the
current state of every trade, and reports positions and P&L by account. Trading
desks use it on screens that stay up all day, so new files can arrive while
people are looking at positions. Operations compares its numbers with the
clearing broker's.

Open work is in [tickets/](tickets/).

## Setup

You need Python 3.11 or newer. Only the tests have a dependency (pytest).

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Usage

```
python -m tradebook <command> <feed file> [<feed file> ...]
```

Give the feed files in the order they arrived.

| Command | Shows |
|---|---|
| `positions` | Positions after all files are loaded |
| `replay` | Positions after each file, as a desk would see them |
| `blotter` | Every live trade, oldest first |
| `activity` | Traded volume per trade date and account |

| Option | Effect |
|---|---|
| `--account ALPHA` | Limits the output to one account |
| `--format json` | Prints JSON instead of a table |
| `--marks data/marks.csv` | Adds unrealized P&L (`positions` only) |

For example:

```
python -m tradebook positions data/fills_0310.csv --marks data/marks.csv
python -m tradebook replay data/fills_0310.csv data/fills_0311.csv
```

Rows that cannot be read are reported on stderr and skipped. The sample data
contains one on purpose.

## Feed format

Feeds are CSV files with one message per row.

| Column | Meaning |
|---|---|
| `event_id` | Identifies the message |
| `event_type` | `NEW`, `CORRECT` or `CANCEL` |
| `trade_id` | Identifies the trade the message is about |
| `version` | Version of the trade, starting at 1 |
| `account`, `symbol` | Where the trade is booked, and in what |
| `side` | `BUY` or `SELL` |
| `quantity`, `price`, `fee` | Shares, price per share, and total fee |
| `executed_at` | ISO 8601 execution time, with UTC offset |

## Business rules

- Venues do resend messages. A message that has already been applied is ignored.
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

## Tests

```
python -m pytest
```

## Contributing

- Use the standard library only, apart from pytest.
- Desk screens poll positions constantly, so keep the position cache.
- Add tests for every change. Existing tests should keep passing unmodified.
