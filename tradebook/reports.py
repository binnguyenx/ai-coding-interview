"""Turning positions and trades into rows, and rows into text."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import date, timezone
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Iterable, Mapping, Sequence

from .models import ZERO, Position, Side, Trade, utc_date

CENT = Decimal("0.01")
PRICE_STEP = Decimal("0.0001")

Row = dict[str, object]


def money(value: Decimal) -> str:
    return str(value.quantize(CENT, rounding=ROUND_HALF_EVEN))


def price(value: Decimal) -> str:
    return str(value.quantize(PRICE_STEP, rounding=ROUND_HALF_EVEN))


def position_rows(
    positions: Iterable[Position], marks: Mapping[str, Decimal] | None = None
) -> list[Row]:
    rows: list[Row] = []
    for position in positions:
        row: Row = {
            "account": position.account,
            "symbol": position.symbol,
            "quantity": position.quantity,
            "avg_cost": price(position.average_cost),
            "realized": money(position.realized_pnl),
            "fees": money(position.fees),
        }
        if marks is not None:
            mark = marks.get(position.symbol)
            row["mark"] = price(mark) if mark is not None else "-"
            row["unrealized"] = (
                money(position.unrealized_pnl(mark)) if mark is not None else "-"
            )
        rows.append(row)
    return rows


def blotter_rows(trades: Iterable[Trade]) -> list[Row]:
    """One row per live trade, oldest execution first."""
    ordered = sorted(trades, key=lambda t: (t.executed_at, t.trade_id))
    return [
        {
            "executed_utc": t.executed_at.astimezone(timezone.utc).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "trade_id": t.trade_id,
            "ver": t.version,
            "account": t.account,
            "symbol": t.symbol,
            "side": t.side.value,
            "quantity": t.quantity,
            "price": price(t.price),
            "fee": money(t.fee),
        }
        for t in ordered
    ]


def activity_rows(trades: Iterable[Trade]) -> list[Row]:
    """Traded volume and notional per account for each UTC trade date."""
    buckets: dict[tuple[date, str], list[Trade]] = defaultdict(list)
    for trade in trades:
        buckets[(utc_date(trade.executed_at), trade.account)].append(trade)

    rows: list[Row] = []
    for (day, account), group in sorted(buckets.items()):
        bought = sum((t.notional for t in group if t.side is Side.BUY), ZERO)
        sold = sum((t.notional for t in group if t.side is Side.SELL), ZERO)
        rows.append(
            {
                "trade_date": day.isoformat(),
                "account": account,
                "trades": len(group),
                "shares": sum(t.quantity for t in group),
                "bought": money(bought),
                "sold": money(sold),
            }
        )
    return rows


def render(rows: Sequence[Row], style: str = "table") -> str:
    if style == "json":
        return json.dumps(list(rows), indent=2)
    return _table(rows)


def _table(rows: Sequence[Row]) -> str:
    if not rows:
        return "(no rows)"
    headers = list(rows[0])
    cells = [[str(row[h]) for h in headers] for row in rows]
    widths = [
        max(len(header), *(len(line[i]) for line in cells))
        for i, header in enumerate(headers)
    ]
    lines = ["  ".join(h.ljust(w) for h, w in zip(headers, widths)).rstrip()]
    lines.append("  ".join("-" * w for w in widths))
    for line in cells:
        lines.append("  ".join(c.ljust(w) for c, w in zip(line, widths)).rstrip())
    return "\n".join(lines)
