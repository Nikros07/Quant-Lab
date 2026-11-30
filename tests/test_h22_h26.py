"""Tests für H22–H26 (strategies/vrp_timing_btz, industry_seasonality_klm, absorption_ratio_kritzman,
avg_correlation_pollet_wilson, industry_lead_combo_htv). Nur synthetische Daten, kein Netz."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from qlab.calendar import month_end_flags
from qlab.data import Panel
from qlab.engine import check_causality
from strategies import _french_panel as fp
from strategies import absorption_ratio_kritzman as h24
from strategies import avg_correlation_pollet_wilson as h25
from strategies import industry_lead_combo_htv as h26
from strategies import industry_seasonality_klm as h23
from strategies import vrp_timing_btz as h22


def _variants(mod):
    return {"base": dict(mod.SPEC["params"]), **{k: {**mod.SPEC["params"], **v} for k, v in mod.SPEC["variants"].items()}}


# ---------------------------------------------------------------- H22
def _vrp_panel(n=1400, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("1995-01-02", periods=n)
    spy = 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.011, n)))
    vix = 18 + 6 * np.sin(np.arange(n) / 50) + rng.normal(0, 1, n)
    close = pd.DataFrame({h22.SPY: spy, h22.VIX: vix}, index=idx)
    return Panel(close.copy(), close)


def test_vrp_hand_calc():
    p = _vrp_panel()
    v = h22.vrp_series(p.close[h22.SPY], p.close[h22.VIX])
    t = 300
    lr = np.diff(np.log(p.close[h22.SPY].to_numpy()))[t - 21:t]
    expect = (p.close[h22.VIX].iloc[t] / 100) ** 2 - 252 * np.mean(lr ** 2)
    assert v.iloc[t] == pytest.approx(expect, rel=1e-12)
    assert v.iloc[:21].isna().all() and np.isfinite(v.iloc[21])


def test_vrp_weights_rule_and_calendar():
    p = _vrp_panel()
    w = h22.weights(p)
    v = h22.vrp_series(p.close[h22.SPY], p.close[h22.VIX])
    me = v.index[month_end_flags(v.index).to_numpy()]
    x = v.loc[me].dropna()
    assert list(w.index) == list(x.index[h22.MIN_MONTHS - 1:])
    t = w.index[5]
    med = x.loc[:t].median()
    assert w.loc[t, h22.SPY] == (1.0 if x.loc[t] > med else 0.0)
    assert set(np.unique(h22.weights(p, low_weight=0.5)[h22.SPY])) <= {0.5, 1.0}
    wp = h22.weights(p, mode="pos")
    assert (wp[h22.SPY] == (x.loc[wp.index] > 0).astype(float)).all()


# ---------------------------------------------------------------- H23
def _ind_panel(n_years=24, n_ind=6, seed=2, start="1990-01-01", with_mkt=False):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=int(n_years * 261))
    cols = [f"I{i}" for i in range(n_ind)]
    r = pd.DataFrame(rng.normal(0.0003, 0.01, (len(idx), n_ind)), index=idx, columns=cols)
    mkt = r.mean(axis=1) if with_mkt else None
    rf = pd.Series(0.0001, index=idx) if with_mkt else None
    return fp.build_panel(r, mkt, rf), r


def test_seasonal_scores_hand_calc():
    p, _ = _ind_panel()
    mret = fp.monthly_returns(p.close[fp.industry_columns(p)])
    sc = h23.seasonal_scores(mret)
    t = sc.index[3]
    ty, tm = (t.year + 1, 1) if t.month == 12 else (t.year, t.month + 1)
    rows = [d for d in mret.index if d.month == tm and ty - 20 <= d.year <= ty - 1]
    assert len(rows) == 20
    np.testing.assert_allclose(sc.loc[t].to_numpy(), mret.loc[rows].mean().to_numpy(), rtol=1e-12)


def test_seasonality_picks_planted_month():
    p, r = _ind_panel()
    # I0 gewinnt jeden März deutlich, I5 verliert jeden März deutlich
    mar = r.index.month == 3
    r.loc[mar, "I0"] += 0.004
    r.loc[mar, "I5"] -= 0.004
    p = fp.build_panel(r)
    w = h23.weights(p)
    feb_ends = [d for d in w.index if d.month == 2]
    assert feb_ends
    for d in feb_ends:
        assert w.loc[d, "I0"] == 0.5 and w.loc[d, "I5"] == -0.5
    assert np.allclose(w.sum(axis=1), 0.0) and np.allclose(w.abs().sum(axis=1), 2.0)
    lo = h23.weights(p, long_only=True)
    assert np.allclose(lo.sum(axis=1), 1.0) and (lo >= 0).all().all()


# ---------------------------------------------------------------- H24
def test_absorption_ratio_extremes():
    rng = np.random.default_rng(3)
    f = rng.normal(0, 0.01, 600)
    one_factor = f[:, None] + rng.normal(0, 1e-5, (600, 10))
    indep = rng.normal(0, 0.01, (600, 10))
    ar1 = h24.absorption_ratio(one_factor, n_eig=2, window=500)
    ar0 = h24.absorption_ratio(indep, n_eig=2, window=500)
    assert np.isnan(ar1[:499]).all()
    assert ar1[-1] > 0.999
    assert 0.15 < ar0[-1] < 0.35          # 2 von 10 Eigenwerten bei unabhängigen Reihen ~ 0,2–0,3


def test_absorption_weights_states():
    p, _ = _ind_panel(n_years=6, n_ind=10, with_mkt=True)
    w = h24.weights(p)
    assert set(np.unique(w[fp.MKT])) <= {0.0, 0.5, 1.0}
    assert (w[fp.MKT].diff().iloc[1:] != 0).all()            # nur Wechsel
    wb = h24.weights(p, binary=True)
    assert set(np.unique(wb[fp.MKT])) <= {0.0, 1.0}


# ---------------------------------------------------------------- H25
def test_avg_corr_hand_calc():
    rng = np.random.default_rng(4)
    x = rng.normal(size=(63, 5))
    c = pd.DataFrame(x).corr().to_numpy()
    expect = c[np.triu_indices(5, 1)].mean()
    assert h25.avg_corr(x) == pytest.approx(expect, rel=1e-12)


def test_avg_corr_weights_rule():
    p, _ = _ind_panel(n_years=14, n_ind=6, with_mkt=True)
    w = h25.weights(p)
    assert len(w) > 0 and set(np.unique(w[fp.MKT])) <= {0.0, 1.0}
    assert all(month_end_flags(p.close.index).loc[w.index])


# ---------------------------------------------------------------- H26
def test_combo_forecast_matches_polyfit():
    rng = np.random.default_rng(5)
    T, J = 300, 4
    x = rng.normal(0, 0.05, (T, J))
    y = 0.005 + 0.1 * np.r_[0.0, x[:-1, 0]] + rng.normal(0, 0.04, T)
    F, hm = h26.combo_forecast(x, y)
    p = 280
    fs = []
    for j in range(J):
        b, a = np.polyfit(x[:p, j], y[1:p + 1], 1)
        fs.append(a + b * x[p, j])
    assert F[p] == pytest.approx(np.mean(fs), rel=1e-9)
    assert hm[p] == pytest.approx(y[1:p + 1].mean(), rel=1e-12)
    assert np.isnan(F[:h26.MIN_PAIRS]).all()


def test_combo_weights_bounds():
    p, _ = _ind_panel(n_years=26, n_ind=5, with_mkt=True)
    for vn, kw in _variants(h26).items():
        w = h26.weights(p, **kw)[fp.MKT]
        assert len(w) > 0 and (w >= 0).all() and (w <= 1).all(), vn


# ---------------------------------------------------------------- Kausalität für alle Module und Varianten
@pytest.mark.parametrize("mod,maker", [
    (h22, lambda: _vrp_panel()),
    (h23, lambda: _ind_panel(n_ind=10)[0]),
    (h24, lambda: _ind_panel(n_years=6, n_ind=10, with_mkt=True)[0]),
    (h25, lambda: _ind_panel(n_years=14, n_ind=6, with_mkt=True)[0]),
    (h26, lambda: _ind_panel(n_years=26, n_ind=5, with_mkt=True)[0]),
])
def test_causality_all_variants(mod, maker):
    p = maker()
    for vn, kw in _variants(mod).items():
        probs = check_causality(lambda q, _kw=kw: mod.weights(q, **_kw), p, n_cuts=6)
        assert not probs, f"{mod.SPEC['id']}:{vn} {probs[:2]}"


def test_no_forced_trade_on_empty_history():
    p, _ = _ind_panel(n_years=1, n_ind=10, with_mkt=True)      # zu kurz für jedes Signal
    for mod in (h24, h25, h26):
        w = mod.weights(p)
        assert w.dropna(how="all").empty or (w.fillna(0) == 0).all().all() or len(w) == 0
    assert h23.weights(fp.build_panel(_ind_panel(n_years=5)[1])).empty
