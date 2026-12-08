# TICKET-2: Realized P&L does not match the clearing broker

**Type:** Bug
**Reported by:** Desk Operations

## Description

Since we loaded the 11 March file, realized P&L for ALPHA in AAPL differs from
the clearing broker's. The share count agrees. Restarting does not help. The
broker's figure has been checked by hand and is right.

We noticed this on the same day as TICKET-1 and don't know whether the two are
related.

## Steps to reproduce

```
python -m tradebook positions data/fills_0310.csv data/fills_0311.csv --account ALPHA
```

| Account | Symbol | Field | Shown | Expected |
|---|---|---|---|---|
| ALPHA | AAPL | quantity | 150 | 150 |
| ALPHA | AAPL | realized | 500.00 | 750.00 |

## Done when

- Realized P&L and average cost follow the business rules in the README.
- A regression test covers the problem.
