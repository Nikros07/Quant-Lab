"""Tests für qlab/antialgo.py (Anti-Algorithmus-Batterie AA1–AA7)."""
import numpy as np
import pandas as pd
import pytest

from qlab import antialgo as aa
from qlab.data import Panel
from qlab.engine import CostModel, check_causality, run_backtest


def _bdays(start="2020-01-01", n=300):
    return pd.bdate_range(start, periods=n)


def _rw(n=600, seed=0, start="2019-01-01"):
    rng = np.random.default_rng(seed)
    idx = _bdays(start, n)
    c = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, n))), index=idx)
    return c


# ---------------------------------------------------------------- Helfer

def test_changes_only_keeps_first_and_changes():
    s = pd.DataFrame({"A": [1, 1, 0, 0, 1.0]}, index=_bdays(n=5))
    out = aa.changes_only(s)
    assert list(out["A"]) == [1, 0, 1]
    assert list(out.index) == [s.index[0], s.index[2], s.index[4]]


def test_event_hold_state_length_and_extension():
    idx = _bdays(n=12)
    ev = pd.DataFrame({"A": [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.0]}, index=idx)
    st = aa.event_hold_state(ev, 3)["A"].tolist()
    assert st == [0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0]
    ev.iloc[3, 0] = 1.0                        # verlängert
    st = aa.event_hold_state(ev, 3)["A"].tolist()
    assert st == [0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
    ev.iloc[4, 0] = -1.0                       # dreht
    st = aa.event_hold_state(ev, 3)["A"].tolist()
    assert st[4:8] == [-1, -1, -1, 0]


def test_event_hold_counts_only_valid_days_of_column():
    idx = _bdays(n=8)
    ev = pd.DataFrame({"A": [1, np.nan, np.nan, 0, 0, 0, 0, 0.0]}, index=idx)
    st = aa.event_hold_state(ev, 2)["A"].tolist()
    # Ereignistag + 1 gültiger Tag; NaN-Tage werden mit dem letzten Zustand gefüllt, zählen aber nicht
    assert st == [1, 1, 1, 1, 0, 0, 0, 0]


def test_hold_h_days_in_engine_open_exec():
    """Ereignis am Schluss e, H=3, exec open: genau die Renditen Open e+1 → Open e+4."""
    idx = _bdays(n=10)
    cl = pd.Series(np.arange(100, 110, dtype=float), index=idx)
    op = cl - 0.5
    ev = pd.DataFrame({"A": [0, 1, 0, 0, 0, 0, 0, 0, 0, 0.0]}, index=idx)
    tgt = aa.event_hold_targets(ev, 3, 1.0)
    res = run_backtest(Panel(op.to_frame("A"), cl.to_frame("A")), tgt, cost=CostModel(default_bps=0),
                       rf=pd.Series(0.0, index=idx))
    expect = op.iloc[5] / op.iloc[2]
    assert res.nav.iloc[-1] == pytest.approx(expect, rel=1e-12)


def test_random_events_like_keeps_counts():
    idx = _bdays(n=200)
    ev = pd.DataFrame({"A": 0.0, "B": 0.0}, index=idx)
    ev.iloc[[5, 50, 90], 0] = 1.0
    ev.iloc[[10, 11], 1] = -1.0
    ev.iloc[30, 1] = 1.0
    val = pd.DataFrame(True, index=idx, columns=["A", "B"])
    val.iloc[:20] = False
    r = aa.random_events_like(ev, val, seed=3)
    assert (r["A"] > 0).sum() == 3 and (r["A"] < 0).sum() == 0
    assert (r["B"] < 0).sum() == 2 and (r["B"] > 0).sum() == 1
    assert r.iloc[:20].isna().all().all()      # ungültige Tage bleiben leer
    r2 = aa.random_events_like(ev, val, seed=3)
    pd.testing.assert_frame_equal(r, r2)


# ---------------------------------------------------------------- Kalender

def test_trading_days_left_with_holiday():
    idx = pd.DatetimeIndex(["2022-12-23", "2022-12-30", "2022-11-23"])
    left = aa.trading_days_left_in_month(idx).tolist()
    assert left == [4, 0, 4]                   # 26.12. geschlossen; 24.11. Thanksgiving


def test_calendar_pre_1990_and_special_closures():
    idx = pd.DatetimeIndex(["1987-12-23", "1985-09-24", "1994-04-25"])
    # 25.12.1987 Fr geschlossen: 24., 28., 29., 30., 31. bleiben; Gloria 27.09.1985; Nixon 27.04.1994
    assert aa.trading_days_left_in_month(idx).tolist() == [5, 3, 3]


def test_opex_dates_known():
    d = aa.opex_dates("2008-03-01", "2008-03-31")
    assert list(d) == [pd.Timestamp("2008-03-20")]       # Karfreitag 21.03.2008
    d = aa.opex_dates("2014-04-01", "2014-04-30")
    assert list(d) == [pd.Timestamp("2014-04-17")]       # Karfreitag 18.04.2014
    d = aa.opex_dates("2020-01-01", "2020-03-31")
    assert list(d) == [pd.Timestamp("2020-01-17"), pd.Timestamp("2020-02-21"), pd.Timestamp("2020-03-20")]
    q = aa.opex_dates("2020-01-01", "2020-12-31", quarterly=True)
    assert [x.month for x in q] == [3, 6, 9, 12]


def test_aa2_cash_exactly_five_days_after_opex():
    idx = pd.bdate_range("2020-01-02", "2020-03-31")
    idx = idx[~idx.isin([pd.Timestamp("2020-01-20"), pd.Timestamp("2020-02-17")])]
    t = aa.aa2_targets(idx)["SPY"]
    zeros = t[t == 0].index
    assert pd.Timestamp("2020-01-17") in zeros and pd.Timestamp("2020-02-21") in zeros
    # nach dem 17.01.: Zeilen 17., 21., 22., 23., 24. = 0, Zeile 27.01. = 1
    state = t.reindex(idx).ffill()
    assert list(state.loc["2020-01-16":"2020-01-27"]) == [1, 0, 0, 0, 0, 0, 1]


def test_aa1_window_and_sign():
    idx = pd.bdate_range("2021-01-04", "2021-03-31")
    spy = pd.Series(np.linspace(100, 130, len(idx)), index=idx)     # Aktien laufen besser
    bond = pd.Series(100.0, index=idx)
    t = aa.aa1_targets(spy, bond, "ls")["SPY"].reindex(idx).ffill()
    left = aa.trading_days_left_in_month(idx)
    feb = idx[(idx.month == 2)]
    s = feb[(left.loc[feb] == 5).to_numpy()][0]
    last = feb[-1]
    assert t.loc[s] == -1.0
    assert t.loc[last] == 0.0
    assert (t.loc[s:last][:-1] == -1.0).all()
    tc = aa.aa1_targets(spy, bond, "lc")["SPY"].reindex(idx).ffill()
    assert tc.loc[s] == 0.0 and tc.loc[last] == 1.0
    lo = aa.aa1_targets(spy, bond, "lo")["SPY"].reindex(idx).ffill()
    assert lo.loc[s] == 0.0 and lo.iloc[0] == 0.0
    lo2 = aa.aa1_targets(spy * 0 + 100, pd.Series(np.linspace(100, 130, len(idx)), index=idx), "lo")["SPY"]
    lo2 = lo2.reindex(idx).ffill()
    assert lo2.loc[s] == 1.0 and lo2.loc[last] == 0.0 and lo2.loc[idx[0]] == 0.0
    t2 = aa.aa1_targets(spy * 0 + 100, pd.Series(np.linspace(100, 130, len(idx)), index=idx), "ls")
    assert t2["SPY"].reindex(idx).ffill().loc[s] == 1.0


def test_aa1_causal():
    c = _rw(700)
    b = _rw(700, seed=1)
    p = Panel(pd.concat([c, b], axis=1, keys=["SPY", "B"]), pd.concat([c, b], axis=1, keys=["SPY", "B"]))
    assert check_causality(lambda pn: aa.aa1_targets(pn.close["SPY"], pn.close["B"], "ls"), p) == []


def test_aa2_causal():
    c = _rw(700)
    p = Panel(c.to_frame("SPY"), c.to_frame("SPY"))
    assert check_causality(lambda pn: aa.aa2_targets(pn.close.index), p) == []


# ---------------------------------------------------------------- AA3

def test_cta_proxy_values():
    idx = _bdays(n=300)
    up = pd.Series(np.linspace(100, 200, 300), index=idx)
    p = aa.cta_proxy(up)
    assert p.iloc[:252].isna().all()
    assert p.iloc[-1] == 1.0
    dn = up.copy()
    dn.iloc[-21:] = np.linspace(190, 150, 21)
    p2 = aa.cta_proxy(dn)
    assert p2.iloc[-1] == -0.5      # 21/63/126 negativ, 252 positiv


def test_aa3_events_and_causality():
    rng = np.random.default_rng(5)
    idx = _bdays(n=900)
    cl = pd.DataFrame({k: 100 * np.exp(np.cumsum(rng.normal(0, 0.012, 900))) for k in "AB"}, index=idx)
    ev, val = aa.aa3_events(cl, both=True)
    assert set(np.unique(ev.dropna().to_numpy())) <= {-1.0, 0.0, 1.0}
    assert (ev.iloc[:253].fillna(0) == 0).all().all()
    p = Panel(cl.copy(), cl)

    def fn(pn):
        e, _ = aa.aa3_events(pn.close, both=True)
        return aa.event_hold_targets(e, 10, 0.5)
    assert check_causality(fn, p) == []


# ---------------------------------------------------------------- AA4

def test_aa4_false_breakdown_detected():
    idx = _bdays(n=30)
    c = pd.Series(100.0, index=idx)
    h = c + 1
    lo = c - 1
    lo.iloc[25] = 97.0      # unter 20-Tage-Tief (99)
    c.iloc[25] = 99.5       # Schluss wieder darüber
    e, ok = aa.aa4_events_one(h, lo, c)
    assert e.iloc[25] == 1.0
    assert e.fillna(0).sum() == 1.0
    c2 = c.copy()
    c2.iloc[25] = 98.0      # Schluss darunter = echter Bruch, kein Ereignis
    e2, _ = aa.aa4_events_one(h, lo, c2)
    assert e2.fillna(0).sum() == 0.0
    h2 = h.copy()
    h2.iloc[26] = 103.0
    c3 = c.copy()
    c3.iloc[26] = 100.5
    e3, _ = aa.aa4_events_one(h2, lo, c3, both=True)
    assert e3.iloc[26] == -1.0


def test_aa4_causal():
    rng = np.random.default_rng(2)
    idx = _bdays(n=500)
    c = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, 500))), index=idx)
    h = c * (1 + np.abs(rng.normal(0, 0.005, 500)))
    lo = c * (1 - np.abs(rng.normal(0, 0.005, 500)))
    full, _ = aa.aa4_events_one(h, lo, c, both=True)
    cut = idx[300]
    part, _ = aa.aa4_events_one(h.loc[:cut], lo.loc[:cut], c.loc[:cut], both=True)
    pd.testing.assert_series_equal(full.loc[:cut], part, check_names=False)


# ---------------------------------------------------------------- AA5

def test_vol_target_flow_sign():
    idx = _bdays(n=60)
    r = np.full(60, 0.001)
    r[40] = -0.05            # Schock: σ springt, Exposure fällt
    c = pd.Series(100 * np.exp(np.cumsum(r)), index=idx)
    f = aa.vol_target_flow(c)
    assert f.iloc[40] < -0.10
    assert f.iloc[:22].isna().all()
    # Schock fällt nach 21 Tagen aus dem Fenster: Exposure steigt
    c2 = pd.Series(100 * np.exp(np.cumsum(np.r_[r, np.full(30, 0.001)])), index=_bdays(n=90))
    f2 = aa.vol_target_flow(c2)
    assert f2.iloc[61] > 0.10


def test_aa5_events():
    idx = _bdays(n=60)
    r = np.full(60, 0.001)
    r[40] = -0.05
    c = pd.Series(100 * np.exp(np.cumsum(r)), index=idx)
    e = aa.aa5_events(c)
    assert e.iloc[40] == -1.0
    assert (e.dropna().abs() <= 1).all()


# ---------------------------------------------------------------- AA6

def test_overnight_intraday_math():
    idx = _bdays(n=3)
    o = pd.Series([100.0, 102.0, 99.0], index=idx)
    c = pd.Series([101.0, 100.0, 100.0], index=idx)
    r = aa.overnight_intraday(o, c, bps=0)
    assert r["night"].iloc[0] == pytest.approx(102 / 101 - 1)
    assert r["day"].iloc[0] == pytest.approx(100 / 102 - 1)
    r2 = aa.overnight_intraday(o, c, bps=5)
    assert r2["night"].iloc[0] == pytest.approx(102 / 101 - 1 - 0.001)
    # Produkt Nacht × Tag ohne Kosten = Schluss zu Schluss
    tot = (1 + r["night"]) * (1 + r["day"])
    assert tot.iloc[-1] == pytest.approx(100 / 100)


def test_stale_open_years():
    idx = pd.bdate_range("2000-01-03", "2001-12-31")
    c = pd.Series(np.linspace(100, 120, len(idx)), index=idx)
    o = c.shift(1).fillna(100.0) + 0.1
    o.loc["2000"] = c.shift(1).loc["2000"].fillna(100.0)   # 2000 komplett veraltet
    assert aa.stale_open_years(o, c) == [2000]


def test_annual_tax_with_loss_carry():
    idx = pd.DatetimeIndex(["2020-06-01", "2020-12-31", "2021-06-01", "2021-12-31"])
    r = pd.Series([-0.10, 0.0, 0.20, 0.0], index=idx)
    out = aa.annual_tax(r, rate=0.25)
    nav = (1 + out).prod()
    # 2020: −0,1 Verlustvortrag; 2021: Gewinn 0,18 (0,9·0,2), steuerpflichtig 0,08, Steuer 0,02
    assert nav == pytest.approx(0.9 * 1.2 - 0.02)


# ---------------------------------------------------------------- AA7

@pytest.mark.parametrize("ts", ["2000-01-06 18:14", "2017-08-21 18:30", "1999-08-11 11:08", "2024-04-08 18:21",
                                "2009-07-22 02:35"])
def test_new_moons_known(ts):
    t = pd.Timestamp(ts)
    nm = aa.new_moons(str((t - pd.Timedelta(days=20)).date()), str((t + pd.Timedelta(days=20)).date()))
    d = np.min(np.abs((nm - t).total_seconds())) / 60
    assert d < 5     # Minuten


def test_new_moon_window_share():
    idx = pd.date_range("2000-01-01", "2010-12-31", freq="D")
    w = aa.new_moon_window(idx)
    assert 0.46 < w.mean() < 0.49      # 14 von 29,53 Tagen
    assert w.loc["2000-01-06"] and not w.loc["2000-01-21"]   # Vollmond 21.01.2000
