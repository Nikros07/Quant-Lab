"""qlab.data offline: Cache-Verhalten, Wiederholungen, Rueckfall auf alten Cache, French-Download (alles ohne Netz, per Fake)."""
from __future__ import annotations

import io
import os
import sys
import time
import types
import zipfile

import numpy as np
import pandas as pd
import pytest

from qlab import data


@pytest.fixture(autouse=True)
def _cache_im_tmp(tmp_path, monkeypatch):
    monkeypatch.setattr(data, "CACHE", tmp_path)
    monkeypatch.setattr(data.time, "sleep", lambda s: None)  # Wiederholungen ohne Wartezeit
    return tmp_path


def _hist(n=5, start="2024-01-02"):
    idx = pd.date_range(start, periods=n, freq="B", tz="America/New_York")
    return pd.DataFrame({"Open": 1.0, "High": 2.0, "Low": 0.5, "Close": np.arange(n) + 1.0, "Volume": 10, "Extra": 0}, index=idx)


def _fake_yf(monkeypatch, handler):
    """handler(ticker) -> DataFrame oder Exception; zaehlt Aufrufe in .calls."""
    calls = []

    class _T:
        def __init__(self, t):
            self.t = t

        def history(self, **kw):
            calls.append(self.t)
            r = handler(self.t)
            if isinstance(r, Exception):
                raise r
            return r

    mod = types.SimpleNamespace(Ticker=_T)
    monkeypatch.setitem(sys.modules, "yfinance", mod)
    return calls


def test_safe_ersetzt_sonderzeichen():
    assert data._safe("^GSPC") == "_idx_GSPC"
    assert data._safe("CL=F") == "CL_eq_F"
    assert "/" not in data._safe("EUR/USD")


def test_fresh_alter_und_fehlende_datei(tmp_path):
    p = tmp_path / "x.parquet"
    assert not data._fresh(p, 3)
    p.write_text("x")
    assert data._fresh(p, 3)
    alt = time.time() - 5 * 86400
    os.utime(p, (alt, alt))
    assert not data._fresh(p, 3) and data._fresh(p, 10)


def test_load_ticker_normiert_und_cached(monkeypatch):
    calls = _fake_yf(monkeypatch, lambda t: _hist())
    df = data.load_ticker("SPY")
    assert list(df.columns) == ["Open", "High", "Low", "Close", "Volume"]
    assert df.index.tz is None and (df.index == df.index.normalize()).all()
    assert df.dtypes.eq(float).all()
    data.load_ticker("SPY")                       # zweiter Aufruf kommt aus dem Cache
    assert calls == ["SPY"]
    data.load_ticker("SPY", refresh=True)         # refresh erzwingt neuen Abruf
    assert calls == ["SPY", "SPY"]


def test_load_ticker_entfernt_doppelte_tage_und_sortiert(monkeypatch):
    h = _hist(4)
    h = pd.concat([h.iloc[[2, 3]], h.iloc[[0, 1]], h.iloc[[1]].assign(Close=99.0)])   # unsortiert, 1 Doppelter
    _fake_yf(monkeypatch, lambda t: h)
    df = data.load_ticker("SPY")
    assert df.index.is_monotonic_increasing and df.index.is_unique
    assert df["Close"].iloc[1] == 99.0            # bei Doppelten gilt der letzte


def test_load_ticker_wiederholt_dann_klappt_es(monkeypatch):
    zustand = {"n": 0}

    def h(t):
        zustand["n"] += 1
        return RuntimeError("Rate-Limit") if zustand["n"] < 3 else _hist()

    calls = _fake_yf(monkeypatch, h)
    assert len(data.load_ticker("SPY")) == 5
    assert len(calls) == 3


def test_load_ticker_leere_antwort_ohne_cache_ist_fehler(monkeypatch):
    _fake_yf(monkeypatch, lambda t: pd.DataFrame())
    with pytest.raises(RuntimeError, match="nicht ladbar"):
        data.load_ticker("XYZ")


def test_load_ticker_faellt_laut_auf_alten_cache_zurueck(monkeypatch, capsys, tmp_path):
    _fake_yf(monkeypatch, lambda t: _hist())
    alt = data.load_ticker("SPY")
    p = tmp_path / "px_SPY.parquet"
    old = time.time() - 30 * 86400
    os.utime(p, (old, old))
    _fake_yf(monkeypatch, lambda t: RuntimeError("down"))
    neu = data.load_ticker("SPY")
    pd.testing.assert_frame_equal(alt, neu, check_freq=False)
    assert "WARNUNG" in capsys.readouterr().out    # nie stillschweigend mit altem Stand rechnen


def test_load_panel_laesst_luecken_als_nan(monkeypatch):
    def h(t):
        return _hist(5) if t == "A" else _hist(3, "2024-01-03")

    _fake_yf(monkeypatch, h)
    pn = data.load_panel(["A", "B"])
    assert pn.tickers == ["A", "B"]
    assert pn.close["B"].isna().sum() > 0           # nicht stillschweigend gefuellt
    assert pn.open.index.equals(pn.close.index)


def test_panel_truncate_und_slice():
    idx = pd.date_range("2024-01-01", periods=10, freq="D")
    c = pd.DataFrame({"A": np.arange(10.0)}, index=idx)
    pn = data.Panel(c.copy(), c)
    assert pn.truncate("2024-01-05").close.index[-1] == pd.Timestamp("2024-01-05")
    s = pn.slice("2024-01-03", "2024-01-06")
    assert len(s.close) == 4 and s.close.index[0] == pd.Timestamp("2024-01-03")
    assert len(pn.slice().close) == 10


def test_panel_from_returns_nan_bleibt_nicht_handelbar():
    idx = pd.date_range("2024-01-01", periods=4, freq="D")
    r = pd.DataFrame({"A": [np.nan, 0.1, 0.1, 0.1]}, index=idx)
    pn = data.panel_from_returns(r)
    assert pn.close["A"].isna().iloc[0]
    assert pn.close["A"].iloc[1] == pytest.approx(110.0)
    assert pn.open.equals(pn.close)


FRENCH_CSV = """ This file was created by CMPT_ME_BEME_RETS using the 202401 CRSP database.

,Mkt-RF,SMB,HML,RF
202401,  1.00,  2.00, -1.00, 0.50
202402,-99.99,  1.00,  1.00, 0.40

 Annual Factors: January-December
,Mkt-RF,SMB,HML,RF
2023,10,1,1,5
"""


def _zip_von(text: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("datei.CSV", text.encode("latin-1"))
    return buf.getvalue()


def test_french_blocks_monat_nan_und_jahrestabelle_ignoriert():
    bl = data._french_blocks(FRENCH_CSV)
    assert len(bl) == 1                                 # Jahrestabelle (4-stellig) zaehlt nicht
    df = bl[0]
    assert list(df.columns) == ["Mkt-RF", "SMB", "HML", "RF"]
    assert df.loc["2024-01-01", "Mkt-RF"] == pytest.approx(0.01)   # Prozent -> Dezimal
    assert np.isnan(df.loc["2024-02-01", "Mkt-RF"])                # -99.99 = fehlend


def test_french_blocks_ohne_daten_ist_fehler():
    with pytest.raises(ValueError):
        data._french_blocks("nur Text\nkeine Zahlen")


def test_french_laedt_einmal_und_nutzt_dann_cache(monkeypatch):
    n = {"calls": 0}

    class R:
        content = _zip_von(FRENCH_CSV)

        def raise_for_status(self):
            pass

    def fake_get(url, **kw):
        n["calls"] += 1
        assert url.endswith("F-F_Research_Data_Factors_daily_CSV.zip")
        return R()

    monkeypatch.setattr(data.requests, "get", fake_get)
    a = data.french("F-F_Research_Data_Factors", daily=True)
    b = data.french("F-F_Research_Data_Factors", daily=True)
    pd.testing.assert_frame_equal(a, b, check_freq=False)
    assert n["calls"] == 1
    with pytest.raises(IndexError):
        data.french("F-F_Research_Data_Factors", daily=True, table=3, max_age_days=0)


def test_risk_free_daily_fuellt_luecken_mit_letztem_wert(monkeypatch):
    rf = pd.DataFrame({"RF": [0.0001, 0.0002]}, index=pd.to_datetime(["2024-01-02", "2024-01-03"]))
    monkeypatch.setattr(data, "french", lambda *a, **k: rf)
    idx = pd.to_datetime(["2023-12-29", "2024-01-02", "2024-01-03", "2024-01-04"])
    out = data.risk_free_daily(idx)
    assert out.tolist() == [0.0, 0.0001, 0.0002, 0.0002]
