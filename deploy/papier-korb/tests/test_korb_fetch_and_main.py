"""Datenabruf (mit Fake-yfinance) und Kommandozeile des Papier-Korbs: Wiederholung, Fehler je Markt, Exit-Codes, Rueckfall bei neuerem Zustand."""
from __future__ import annotations

import json
import sys
import types
from datetime import date

import pandas as pd

from korb import __main__ as cli
from korb import data as kd
from korb import run as R
from korb_helpers import make_bars


def _fake_yf(monkeypatch, handler):
    calls = []

    class _T:
        def __init__(self, t):
            self.t = t

        def history(self, **kw):
            calls.append(self.t)
            r = handler(self.t, len(calls))
            if isinstance(r, Exception):
                raise r
            return r

    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(Ticker=_T))
    return calls


def _hist(closes, start="2026-01-02", tz="America/New_York"):
    idx = pd.date_range(start, periods=len(closes), freq="B", tz=tz)
    return pd.DataFrame({"Close": closes}, index=idx)


def test_fetch_liefert_sortierte_tage_ohne_doppelte(monkeypatch):
    df = pd.concat([_hist([1.0, 2.0, 3.0]), _hist([9.0], start="2026-01-05")])   # 05.01. doppelt, letzter Wert zaehlt
    _fake_yf(monkeypatch, lambda t, n: df)
    bars, errors = kd.fetch(["A"], pause=0)
    assert errors == {}
    assert [d for d, _ in bars["A"]] == sorted({d for d, _ in bars["A"]})
    assert dict(bars["A"])[date(2026, 1, 5)] == 9.0


def test_fetch_wiederholt_und_meldet_fehler_je_markt(monkeypatch):
    def h(t, n):
        if t == "BAD":
            return RuntimeError("Rate-Limit")
        return _hist([1.0, 2.0])

    calls = _fake_yf(monkeypatch, h)
    bars, errors = kd.fetch(["OK", "BAD"], retries=2, pause=0)
    assert "OK" in bars and "BAD" not in bars          # ein Fehler stoppt nicht den Rest
    assert errors["BAD"].startswith("RuntimeError") and "OK" not in errors
    assert calls.count("BAD") == 2


def test_fetch_leere_antwort_ist_fehler(monkeypatch):
    _fake_yf(monkeypatch, lambda t, n: pd.DataFrame({"Close": [float("nan")]}, index=pd.DatetimeIndex(["2026-01-02"])))
    bars, errors = kd.fetch(["X"], retries=1, pause=0)
    assert bars == {} and "keine Kurse" in errors["X"]


def _universe(day=date(2026, 12, 31)):
    rising = [100.0 + i for i in range(14)]
    bars = make_bars(2025, 11, rising, current=[(date(2026, 12, 30), 120.0)])
    return {t: bars for t in R.MARKETS}


def test_main_schreibt_logs_und_gibt_0(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(kd, "fetch", lambda tickers, **kw: (_universe(), {}))
    rc = cli.main(["--today", "2026-12-31", "--dir", str(tmp_path)])
    assert rc == 0
    for f in ("nav.csv", "trades.csv", "signals.csv", "state.json"):
        assert (tmp_path / f).exists(), f
    assert "Lauf 2026-12-31" in capsys.readouterr().out


def test_main_ohne_kurse_ist_rot(tmp_path, monkeypatch):
    monkeypatch.setattr(kd, "fetch", lambda tickers, **kw: ({}, {t: "down" for t in tickers}))
    assert cli.main(["--today", "2026-12-31", "--dir", str(tmp_path)]) == 1


def test_main_ignoriert_aelteren_lauf_als_zustand(tmp_path, monkeypatch, capsys):
    (tmp_path).mkdir(exist_ok=True)
    st = R.new_state(date(2026, 12, 1))
    st["last_run"] = "2026-12-31"
    (tmp_path / "state.json").write_text(json.dumps(st), encoding="utf-8")

    def nie(*a, **k):
        raise AssertionError("darf nicht abrufen")

    monkeypatch.setattr(kd, "fetch", nie)
    assert cli.main(["--today", "2026-12-15", "--dir", str(tmp_path)]) == 0
    assert "nichts zu tun" in capsys.readouterr().out
    assert not (tmp_path / "nav.csv").exists()


def test_state_json_wird_atomar_ersetzt(tmp_path, monkeypatch):
    monkeypatch.setattr(kd, "fetch", lambda tickers, **kw: (_universe(), {}))
    cli.main(["--today", "2026-12-31", "--dir", str(tmp_path)])
    assert not (tmp_path / "state.json.tmp").exists()
    assert json.loads((tmp_path / "state.json").read_text(encoding="utf-8"))["last_run"] == "2026-12-31"
