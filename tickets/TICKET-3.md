# TICKET-3: Positions as of a past trade date

**Type:** Feature
**Requested by:** Finance

## Description

Finance wants to see positions as they stood at the end of a given trade date.

```
python -m tradebook positions data/fills_0310.csv data/fills_0311.csv --as-of 2026-03-10
```

The same should be available in code, where `as_of` is a `datetime.date`:

- `TradeBook.position(account, symbol, as_of=None)`
- `TradeBook.positions(account=None, as_of=None)`

## Requirements

- The result covers trades with a trade date on or before `as_of`.
- It uses what the book knows now: a correction that arrives later restates
  earlier days.
- `positions` leaves out an account and symbol with no trades by that date.
- An `--as-of` value that is not a valid `YYYY-MM-DD` date is a usage error
  (exit code 2).
- `--marks` still uses whatever mark file it is given.
- Without `as_of`, everything behaves as it does today.

## Done when

- The requirements above are met and tested.
