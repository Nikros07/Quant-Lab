"""Tests H-MA: GA, Makro-Merkmale, Regel (NO TRADE, Kausalität), schneller Bewerter gegen Engine."""
import numpy as np
import pandas as pd
import pytest

from qlab.data import Panel
from qlab.engine import CostModel, check_causality, run_backtest
from qlab.genetic_macro import Gene, optimise
from strategies import _macro_regime as mr


def _panel(n=900, seed=1, drift=None):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2010-01-01", periods=n)
    cols = {}
    for j, t in enumerate(mr.ALL_TICKERS):
        mu = 0.0003 if drift is None else drift.get(t, 0.0)
        px = 50 * np.exp(np.cumsum(rng.normal(mu, 0.01, n)))
        cols[t] = px
    close = pd.DataFrame(cols, index=idx)
    close["^TNX"] = 3 + np.cumsum(rng.normal(0, 0.02, n))
    close["^IRX"] = 1 + np.cumsum(rng.normal(0, 0.02, n))
    close["^VIX"] = 18 + np.abs(np.cumsum(rng.normal(0, 0.3, n))) % 20
    close["^VIX3M"] = close["^VIX"] * (1 + rng.normal(0.05, 0.03, n))
    open_ = close.shift(1).fillna(close.iloc[0]) * (1 + rng.normal(0, 0.002, (n, len(cols))))
    return Panel(open_, close)


def test_ga_findet_bekanntes_optimum():
    genes = [Gene("x", "float", -5, 5), Gene("n", "int", 0, 10), Gene("b", "bool")]
    res = optimise(genes, lambda g: -(g["x"] - 1.7) ** 2 - (g["n"] - 7) ** 2 + 3 * g["b"],
                   pop_size=30, generations=25, seed=3)
    assert abs(res.best["x"] - 1.7) < 0.1 and res.best["n"] == 7 and res.best["b"] == 1
    assert res.n_evaluated >= 30
    assert res.curve == sorted(res.curve)  # Elitismus: nie schlechter


def test_ga_deterministisch():
    genes = [Gene("x", "float", 0, 1)]
    a = optimise(genes, lambda g: g["x"], pop_size=8, generations=3, seed=9)
    b = optimise(genes, lambda g: g["x"], pop_size=8, generations=3, seed=9)
    assert a.best == b.best and a.history == b.history


def test_merkmale_im_bereich_und_kausal():
    p = _panel()
    f = mr.macro_features(p.close)
    for c in mr.MACRO:
        v = f[c].dropna()
        assert v.between(-1, 1).all()
    cut = p.close.index[500]
    f2 = mr.macro_features(p.close.loc[:cut])
    pd.testing.assert_frame_equal(f.loc[:cut], f2, check_freq=False)


def test_strategie_kausal():
    p = _panel()
    g = dict(mr.FIXED_TREND, w_curve=0.5, w_vix_ts=0.3, w_credit=0.7, L=4, k=2, rate_filter=1)
    assert check_causality(mr.weights_fn(g), p) == []


def test_no_trade_wenn_alles_faellt():
    drift = {t: -0.003 for t in mr.TRADED}
    p = _panel(drift=drift)
    w = mr.weights_fn(mr.FIXED_TREND)(p)
    late = w.iloc[12:]
    assert (late.abs().sum(axis=1) == 0).all()      # alles unter SMA -> Cash


def test_gewichte_nie_hebel_oder_short():
    p = _panel(seed=5)
    rng = np.random.default_rng(0)
    for _ in range(20):
        g = {gn.name: (int(rng.integers(0, 2)) if gn.kind == "bool" else
                       int(rng.integers(int(gn.lo), int(gn.hi) + 1)) if gn.kind == "int" else
                       float(rng.uniform(gn.lo, gn.hi))) for gn in mr.GENES}
        w = mr.weights_fn(g)(p)
        assert (w >= 0).all().all() and (w.sum(axis=1) <= 1 + 1e-12).all()


def test_schnellbewerter_nahe_engine():
    p = _panel(n=700, seed=7)
    g = dict(mr.FIXED_TREND, L=3)
    tgt = mr.weights_fn(g)(p)
    rf = pd.Series(0.0001, index=p.close.index)
    eng = run_backtest(p, tgt, cost=CostModel(default_bps=5.0), exec_mode="close_next", rf=rf)
    fast = mr.FastEval(p.close, rf, bps=5.0).returns(tgt)
    tot_e = float(eng.nav.iloc[-1] - 1)
    tot_f = float((1 + fast).prod() - 1)
    assert abs(tot_e - tot_f) < 0.03
    assert np.corrcoef(eng.ret.iloc[50:], fast.iloc[50:])[0, 1] > 0.97
