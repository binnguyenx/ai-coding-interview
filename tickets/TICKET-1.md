# TICKET-1: Corrected trade shows up in two accounts

**Type:** Bug
**Reported by:** Desk Operations

## Description

The venue corrected a 200-share MSFT trade, `T-1004`, that had been booked to
ALPHA by mistake. It belongs to BETA. BETA now shows the trade, but ALPHA still
seems to have it too. After a restart the numbers were fine.

## Steps to reproduce

```
python -m tradebook replay data/fills_0310.csv data/fills_0311.csv
```

After the second file:

| Account | Symbol | Shown | Expected |
|---|---|---|---|
| ALPHA | MSFT | 300 | 100 |
| BETA | MSFT | 200 | 200 |

## Done when

- Positions are right after every message, without a restart.
- A regression test covers the problem.
