import json

import pandas as pd
import pytest

from igpaper import __main__ as cli
from igpaper import data
from helpers import breakout_day, trend_history


def candle(t, o, h, l, c, v=10, complete=True):
    return {"time": t, "complete": complete, "volume": v, "mid": {"o": str(o), "h": str(h), "l": str(l), "c": str(c)}}


def test_parse_oanda_keeps_only_complete_candles_and_volume():
    df = data.parse_oanda({"candles": [
        candle("2026-12-03T10:00:00.000000000Z", 1, 2, 0.5, 1.5, 42),
        candle("2026-12-03T10:05:00.000000000Z", 1, 2, 0.5, 1.5, 7, complete=False)]})
    assert list(df.index) == [pd.Timestamp("2026-12-03 10:00", tz="UTC")]
    assert df.iloc[0].to_dict() == {"open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 42.0}


class Resp:
    def __init__(self, payload, code=200):
        self.payload, self.code = payload, code

    def raise_for_status(self):
        if self.code != 200:
            raise RuntimeError("http")

    def json(self):
        return self.payload


def test_fetch_oanda_pages_and_sends_token_only_in_header(monkeypatch):
    monkeypatch.setattr(data, "OANDA_PAGE", 2)
    monkeypatch.setattr(data.time, "sleep", lambda s: None)
    pages = [
        {"candles": [candle("2026-12-03T10:00:00.000000000Z", 1, 2, 0, 1), candle("2026-12-03T10:05:00.000000000Z", 1, 2, 0, 1)]},
        {"candles": [candle("2026-12-03T10:10:00.000000000Z", 1, 2, 0, 1)]},
    ]
    seen = []

    def fake_get(url, params, headers, timeout):
        seen.append((url, params, headers))
        return Resp(pages[len(seen) - 1])

    df = data.fetch_oanda("XAU_USD", "GEHEIM", pd.Timestamp("2026-12-03 10:00", tz="UTC"),
                          pd.Timestamp("2026-12-03 11:00", tz="UTC"), get=fake_get)
    assert len(df) == 3 and len(seen) == 2
    assert seen[1][1]["from"].startswith("2026-12-03T10:10:00")
    assert all("GEHEIM" not in u and "GEHEIM" not in json.dumps(p) for u, p, _ in seen)
    assert "candles" in seen[0][0] and "/orders" not in seen[0][0] and "/accounts" not in seen[0][0]


def test_fetch_oanda_error_message_has_no_token(monkeypatch):
    monkeypatch.setattr(data.time, "sleep", lambda s: None)
    with pytest.raises(RuntimeError) as e:
        data.fetch_oanda("XAU_USD", "GEHEIM", pd.Timestamp("2026-12-03", tz="UTC"), pd.Timestamp("2026-12-04", tz="UTC"),
                         get=lambda *a, **k: Resp({}, 401))
    assert "GEHEIM" not in str(e.value)


def test_find_gaps_only_in_trading_hours():
    idx = pd.date_range("2026-12-03 06:00", "2026-12-03 18:00", freq="5min", tz="UTC", inclusive="left")
    df = pd.DataFrame({"open": 1.0, "high": 1, "low": 1, "close": 1, "volume": 1}, index=idx)
    df = df.drop(df.index[(df.index >= "2026-12-03 09:00") & (df.index < "2026-12-03 09:30")])   # 6 Kerzen fehlen
    gaps = data.find_gaps(df, pd.Timestamp("2026-12-03 06:00", tz="UTC"), pd.Timestamp("2026-12-03 18:00", tz="UTC"))
    assert gaps == [("2026-12-03 09:00:00+00:00", "2026-12-03 09:30:00+00:00")]
    # 1-2 fehlende Kerzen oder Luecken ausserhalb 07-17 UTC zaehlen nicht
    df2 = df.drop(df.index[(df.index >= "2026-12-03 06:00") & (df.index < "2026-12-03 06:45")])
    assert data.find_gaps(df2, pd.Timestamp("2026-12-03 06:00", tz="UTC"),
                          pd.Timestamp("2026-12-03 18:00", tz="UTC")) == gaps


def test_source_switch_keeps_old_result_and_never_logs_token(tmp_path, monkeypatch):
    hist = trend_history()
    frame = pd.concat([hist, breakout_day(hist)])
    cfg = cli.load_config()
    cfg["start"] = "2026-11-30T00:00:00+01:00"
    cfgp = tmp_path / "config.json"
    cfgp.write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setattr(data, "fetch_yahoo", lambda *a, **k: frame)
    monkeypatch.setattr(data, "fetch_oanda", lambda *a, **k: frame)
    out = tmp_path / "log"
    args = ["--dir", str(out), "--config", str(cfgp), "--now", "2026-12-02T18:00:00"]

    monkeypatch.delenv("OANDA_TOKEN", raising=False)
    assert cli.main(args) == 0
    st = json.loads((out / "state.json").read_text(encoding="utf-8"))
    assert st["quelle"] == "yahoo" and (out / "bars" / "XAUUSD_5m.csv").exists()

    monkeypatch.setenv("OANDA_TOKEN", "GEHEIM-TOKEN")
    assert cli.main(args) == 0
    st = json.loads((out / "state.json").read_text(encoding="utf-8"))
    assert st["quelle"] == "oanda" and (out / "bars" / "XAUUSD_5m_oanda.csv").exists()
    assert any(p.name.startswith("trades_yahoo_bis_") for p in (out / "verlauf").iterdir())
    assert "Kursquelle gewechselt" in (out / "STATUS.md").read_text(encoding="utf-8") or st["hinweise"]
    for p in out.rglob("*"):
        if p.is_file():
            assert "GEHEIM-TOKEN" not in p.read_text(encoding="utf-8", errors="ignore"), p
