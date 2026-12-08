import json
from pathlib import Path

from tradebook.cli import main

DATA = Path(__file__).parent.parent / "data"
DAY_ONE = str(DATA / "fills_0310.csv")


def test_positions_as_json(capsys):
    assert main(["positions", DAY_ONE, "--account", "BETA", "--format", "json"]) == 0
    out, err = capsys.readouterr()
    rows = {row["symbol"]: row for row in json.loads(out)}
    assert rows["NVDA"]["quantity"] == 20
    assert rows["NVDA"]["realized"] == "200.00"
    assert "fills_0310.csv:9: rejected" in err


def test_activity_uses_utc_trade_dates(capsys):
    assert main(["activity", DAY_ONE, "--format", "json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert {row["trade_date"] for row in rows} == {"2026-03-10"}


def test_missing_file_is_reported(capsys):
    assert main(["blotter", "no-such-file.csv"]) == 1
    assert "error:" in capsys.readouterr().err
