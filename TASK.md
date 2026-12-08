# Interview task

## Part 1: support ticket

> **Positions don't tie out after the 11 March file**
> Reported by: Desk Operations
>
> Two things look wrong on the position screen since we loaded
> `fills_0311.csv` on top of `fills_0310.csv`. You can see both with the
> `replay` command.
>
> 1. The venue corrected a 200-share MSFT trade that had been booked to ALPHA
>    by mistake. It belongs to BETA. BETA now shows it, but ALPHA still seems to
>    have it too. After a restart the numbers were fine.
> 2. Realized P&L for ALPHA in AAPL is 500.00. Our clearing broker has 750.00.
>    The share count agrees. Restarting did not help with this one.
>
> We don't know whether these are related. The clearing broker's numbers have
> been checked by hand and are right.

Find out what is happening, fix it, and add regression tests.

## Part 2: feature request

Finance wants to see positions as they stood at the end of a given trade date.

- `python -m tradebook positions ... --as-of 2026-03-10`
- `TradeBook.position(account, symbol, as_of=None)` and
  `TradeBook.positions(account=None, as_of=None)`, where `as_of` is a
  `datetime.date`.
- The result covers trades with a trade date on or before `as_of`. It uses what
  the book knows now: a correction that arrives later restates earlier days.
- `positions` leaves out an account and symbol with no trades by that date.
- An `--as-of` value that is not a valid `YYYY-MM-DD` date is a usage error
  (exit code 2).
- Without `as_of`, everything behaves as it does today.
- `--marks` still uses whatever mark file it is given.

## Part 3

Your interviewer will give you this when you have finished part 2.

## Constraints

- Standard library only, apart from pytest.
- Desk screens poll positions constantly, so do not remove the position cache.
- Existing tests should keep passing unmodified.
