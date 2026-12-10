import re
from pathlib import Path

import pandas as pd

from igpaper.data import merge_archive

SRC = Path(__file__).resolve().parent.parent / "igpaper"


def frame(times):
    idx = pd.DatetimeIndex(times, tz="UTC")
    return pd.DataFrame({"open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 1.0}, index=idx)


def test_merge_drops_running_and_off_grid_bars_and_freezes_old():
    now = pd.Timestamp("2026-12-03 10:33:00", tz="UTC")
    old = frame(["2026-12-03 10:10", "2026-12-03 10:15"])
    old.loc[old.index[0], "close"] = 9.0
    new = frame(["2026-12-03 10:10", "2026-12-03 10:15", "2026-12-03 10:20", "2026-12-03 10:25", "2026-12-03 10:30",
                 "2026-12-03 10:23:51"])
    out = merge_archive(old, new, now)
    assert list(out.index.strftime("%H:%M:%S")) == ["10:10:00", "10:15:00", "10:20:00", "10:25:00"]
    assert out.loc[pd.Timestamp("2026-12-03 10:10", tz="UTC"), "close"] == 9.0   # bestehende Kerze bleibt


def test_paper_only_no_broker_or_order_code():
    """Nur Papiergeld: kein Order-, Konto- oder Wallet-Code."""
    bad = re.compile(r"/orders|/trades|/positions|place_order|submit_order|private_key|api[_-]?secret|wallet", re.I)
    for f in SRC.glob("*.py"):
        assert not bad.search(f.read_text(encoding="utf-8")), f"{f.name} sieht nach Order-/Broker-Code aus"
