"""Kausalitaetstest der Signalfunktionen von scripts/check_hns_vortest.py (H-NS3, 19, 25, 34, 39, 45).

Regel: Signale bis Tag t duerfen sich nicht aendern, wenn alle Daten nach t abgeschnitten werden.
Synthetische Daten, kein Netz. Jede Funktion muss ausserdem Signale liefern (sonst waere der Test leer).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from qlab.calendar import NYSE_BDAY

_spec = importlib.util.spec_from_file_location("check_hns_vortest", Path(__file__).resolve().parent.parent / "scripts" / "check_hns_vortest.py")
hns = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hns)

N = 2200


def _idx(n=N):
    return pd.date_range("2005-01-03", periods=n, freq=NYSE_BDAY)


def _price(seed, n=N, drift=0.0004, vol=0.011, shocks=True):
    rng = np.random.default_rng(seed)
    r = drift + vol * rng.standard_t(4, n) / np.sqrt(2.0)
    if shocks:                                              # Crash-Phasen: starke Tagesverluste mit Erholung
        for k in rng.choice(np.arange(300, n - 60), 12, replace=False):
            r[k] = -0.05
            r[k + 1:k + 8] += 0.006
    return pd.Series(100 * np.exp(np.cumsum(r)), index=_idx(n))


def _ohlc(seed):
    c = _price(seed)
    rng = np.random.default_rng(seed + 1)
    spread = np.abs(rng.normal(0.006, 0.003, len(c)))
    return c, c * (1 + spread), c * (1 - spread)


def _cuts(n=N):
    return [int(n * f) for f in (0.35, 0.5, 0.62, 0.8, 0.95)]


def _same(a, b, tol=1e-12):
    a, b = a.dropna(how="all") if isinstance(a, pd.DataFrame) else a.dropna(), b.dropna(how="all") if isinstance(b, pd.DataFrame) else b.dropna()
    assert list(a.index) == list(b.index)
    if len(a):
        diff = (a.astype(float) - b.astype(float)).abs()
        assert float(np.nanmax(np.asarray(diff))) <= tol


def _check_series(fn, *series):
    full = fn(*series)
    assert len(full) > 2, "keine Signale: Test waere leer"
    for c in _cuts():
        part = fn(*[s.iloc[:c] for s in series])
        cut_date = series[0].index[c - 1]
        _same(full.loc[:cut_date], part.loc[:cut_date])


def test_ns3_causal():
    _check_series(hns.sig_ns3, _price(1))


def test_ns19_causal():
    spy = _price(2)
    ratio = _price(3, drift=0.0, vol=0.004) * 0.8
    den = pd.Series(100.0, index=spy.index)
    _check_series(hns.sig_ns19, spy, ratio, den)


def test_ns34_causal():
    spy = _price(4)
    vix = 16 + 600 * spy.pct_change().abs().rolling(5).mean().fillna(0.01)
    for hold in (5, 20):
        _check_series(lambda a, b, h=hold: hns.sig_ns34(a, b, h), spy, vix)


def test_ns39_causal():
    c, hi, lo = _ohlc(5)
    for fib in ((0.382, 0.618), (0.15, 0.35)):
        _check_series(lambda a, b, d, f=fib: hns.sig_ns39(a, b, d, fib=f), c, hi, lo)
    # Pivots selbst: Bestaetigungstag darf nicht vor dem Extremtag liegen, abgeschnittene Pivot-Liste = Praefix
    thr = 3 * hns.atr20(hi, lo, c).to_numpy()
    piv = hns.causal_zigzag(c.to_numpy(), thr)
    assert len(piv) > 10 and all(p[1] > p[0] for p in piv)
    for cut in _cuts():
        part = hns.causal_zigzag(c.to_numpy()[:cut], thr[:cut])
        assert part == [p for p in piv if p[1] < cut]


def test_ns25_causal():
    idx = _idx()
    close = pd.DataFrame({f"E{i}": _price(10 + i, shocks=False, drift=0.0003 + 0.0001 * (i % 3)).values for i in range(8)}, index=idx)
    full = hns.sig_ns25(close)
    assert len(full) > 20 and (full.sum(axis=1) > 0).any()
    for c in _cuts():
        part = hns.sig_ns25(close.iloc[:c])
        _same(full.loc[:close.index[c - 1]], part.loc[:close.index[c - 1]])


def test_ns45_causal():
    idx = _idx()
    g = _price(20, shocks=False)
    close = pd.DataFrame({"SPY": g.values * 0.1, "^GSPC": g.values}, index=idx)
    base, ov, h = hns.sig_ns45(close)
    assert len(ov) > 20 and len(h) > 20 and (ov["SPY"] == 0).any() and (ov["SPY"] == 1).any()
    for c in _cuts():
        b2, o2, h2 = hns.sig_ns45(close.iloc[:c])
        d = close.index[c - 1]
        _same(base.loc[:d], b2.loc[:d])
        _same(ov.loc[:d], o2.loc[:d])
        _same(h.loc[:d], h2.loc[:d])


def test_dfa_white_noise_near_half():
    x = np.random.default_rng(0).normal(size=5000)
    assert 0.4 < np.mean([hns.dfa_hurst(x[i:i + 252]) for i in range(0, 4000, 252)]) < 0.6
