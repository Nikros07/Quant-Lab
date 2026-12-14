"""Tests für qlab.trendmix (H-MS1/H-MS2) und qlab.genetic."""
import numpy as np
import pandas as pd
import pytest

from qlab import trendmix as tm
from qlab.genetic import decode, run_ga

CLASSES = {"A": "equity", "B": "equity", "C": "equity", "F1": "fx", "G": "commodity", "T": "bond"}


def _panel(n=900, seed=0, drift=None):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2001-01-01", periods=n)
    cols = list(CLASSES)
    mu = np.array(drift if drift is not None else [0.0] * len(cols))
    r = rng.normal(mu / 252, 0.01, size=(n, len(cols)))
    close = pd.DataFrame(100 * np.cumprod(1 + r, axis=0), index=idx, columns=cols)
    close.iloc[:300, 4] = np.nan  # spät startendes Symbol
    ex = close.pct_change(fill_method=None)
    rf = pd.Series(0.0001, index=idx)
    return close, ex, rf


def _u(close, ex, rf):
    return tm.Universe(close, ex, CLASSES, rf)


def test_kausal_gewichte_unabhaengig_von_zukunft():
    close, ex, rf = _panel()
    p = tm.Params(lb_a=2, lb_b=6, w_xs=0.5, rebal=5)
    W_full = tm.target_weights(_u(close, ex, rf), p, False)
    cut = 700
    c2, e2 = close.copy(), ex.copy()
    c2.iloc[cut + 1:] *= 3.0  # Zukunft verfälschen
    e2.iloc[cut + 1:] = 0.5
    W_cut = tm.target_weights(_u(c2, e2, rf), p, False)
    np.testing.assert_allclose(np.nan_to_num(W_full[:cut + 1]), np.nan_to_num(W_cut[:cut + 1]))


def test_rendite_wirkt_erst_zwei_tage_nach_entscheidung():
    close, ex, rf = _panel()
    u = _u(close, ex, rf)
    p = tm.Params(lb_a=1, lb_b=6, rebal=21)
    W = tm.target_weights(u, p, False)
    res = tm.run(u, p, tm.Costs(spread_bps={}, carry_pa=0.0), False)
    first = int(np.where(np.isfinite(W).all(axis=1) & (np.abs(np.nan_to_num(W)).sum(axis=1) > 0))[0][0])
    assert res["gross"].iloc[first] == 0 and res["gross"].iloc[first + 1] == 0
    assert res["gross"].iloc[first + 2] > 0


def test_kein_signal_kein_handel():
    idx = pd.bdate_range("2001-01-01", periods=600)
    close = pd.DataFrame(100.0, index=idx, columns=list(CLASSES))
    ex = close.pct_change(fill_method=None)
    u = tm.Universe(close, ex, CLASSES, pd.Series(0.0, index=idx))
    res = tm.run(u, tm.Params(), tm.COSTS_MS1, False)
    assert (res["gross"] == 0).all() and (res["ret"] == 0).all()


def test_long_only_und_brutto_deckel():
    close, ex, rf = _panel(drift=[-0.3, -0.3, 0.3, -0.2, 0.2, -0.2])
    u = _u(close, ex, rf)
    W = np.nan_to_num(tm.target_weights(u, tm.Params(max_gross=3.0, port_vol=0.15), True, max_gross_cap=1.0))
    assert W.min() >= 0
    assert np.abs(W).sum(axis=1).max() <= 1.0 + 1e-9


def test_short_eq_null_verbietet_index_shorts():
    close, ex, rf = _panel(drift=[-0.5, -0.5, -0.5, -0.5, -0.5, -0.5])
    u = _u(close, ex, rf)
    W = np.nan_to_num(tm.target_weights(u, tm.Params(short_eq=0, lb_a=1, lb_b=6), False))
    assert W[:, :3].min() >= 0
    assert W[:, 3:].min() < 0  # andere Klassen dürfen short


def test_trend_wird_erkannt_und_zufall_nicht_besser():
    close, ex, rf = _panel(n=2500, seed=3, drift=[0.4, -0.4, 0.4, 0.4, -0.4, 0.4])
    u = _u(close, ex, rf)
    c0 = tm.Costs(spread_bps={}, carry_pa=0.0)
    s = tm.sharpe_ann(tm.run(u, tm.Params(), c0, False)["excess"])
    rnd = [tm.sharpe_ann(tm.run(u, tm.Params(), c0, False, sign_rng=np.random.default_rng(i))["excess"])
           for i in range(20)]
    assert s > 1.0 and s > np.percentile(rnd, 95)


def test_kosten_senken_rendite():
    close, ex, rf = _panel()
    u = _u(close, ex, rf)
    a = tm.run(u, tm.Params(rebal=5), tm.Costs(spread_bps={}, carry_pa=0.0), False)["ret"].sum()
    b = tm.run(u, tm.Params(rebal=5), tm.COSTS_MS1, False)["ret"].sum()
    assert b < a


def test_depot_verzinst_cash():
    close, ex, rf = _panel()
    idx = close.index
    flat = pd.DataFrame(100.0, index=idx, columns=list(CLASSES))
    u = tm.Universe(flat, flat.pct_change(fill_method=None), CLASSES, rf)
    res = tm.run(u, tm.DEFAULT_MS2, tm.COSTS_MS2, True)
    assert np.allclose(res["ret"], 0.0001) and np.allclose(res["excess"], 0.0)


def test_neighbours_ein_gen_eine_stufe():
    rng = np.random.default_rng(0)
    p = tm.Params()
    for q in tm.neighbours(p, rng, 10, fixed={"max_gross": 2.0}):
        diff = [g for g in tm.GENES if getattr(q, g) != getattr(p, g)]
        assert len(diff) == 1 and diff[0] != "max_gross"
        g = diff[0]
        assert abs(tm.GENES[g].index(getattr(q, g)) - tm.GENES[g].index(getattr(p, g))) == 1


def test_ga_findet_optimum_deterministisch():
    grid = {"a": list(range(10)), "b": list(range(10)), "c": [0, 1]}

    def f(d):
        return -((d["a"] - 7) ** 2) - (d["b"] - 2) ** 2 + d["c"]

    r1 = run_ga(grid, f, pop=20, gens=30, seed=1)
    r2 = run_ga(grid, f, pop=20, gens=30, seed=1)
    assert decode(grid, r1.best) == {"a": 7, "b": 2, "c": 1}
    assert r1.best == r2.best and r1.history == r2.history


def test_ga_haelt_feste_gene():
    grid = {"a": list(range(5)), "b": list(range(5))}
    r = run_ga(grid, lambda d: d["a"] + d["b"], pop=10, gens=10, seed=0, fixed={"b": 1})
    assert all(g[1] == 1 for g in r.history)
    assert decode(grid, r.best) == {"a": 4, "b": 1}


def test_ga_ungueltige_groessen():
    with pytest.raises(ValueError):
        run_ga({"a": [1, 2]}, lambda d: 0.0, pop=1)


def test_depot_gewichte_long_only_und_summe_le_1():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location(
        "trendmix_depot", Path(__file__).resolve().parents[1] / "deploy" / "depot" / "trendmix_depot.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    close, ex, rf = _panel(n=800, drift=[0.3, -0.3, 0.3, 0.3, 0.3, -0.3])
    w = mod.weights_from(close, CLASSES, tm.DEFAULT_MS2)
    assert (w >= 0).all() and w.sum() <= 1.0 + 1e-9 and w.sum() > 0
