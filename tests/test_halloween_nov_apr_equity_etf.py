"""Tests für strategies/halloween_nov_apr_equity_etf.py — nur synthetische Daten, kein Netz, kein Datencache."""
from __future__ import annotations

import inspect

import numpy as np
import pandas as pd
import pytest

from qlab.calendar import month_end_flags
from qlab.data import Panel
from qlab.engine import CostModel, check_causality, run_backtest
from strategies import halloween_nov_apr_equity_etf as strat

ASSET, CASH, INTL = strat.ASSET, strat.CASH, strat.INTL
VARIANTS = {"base": {}, **strat.SPEC["variants"]}
START, END = "2001-01-02", "2014-06-13"        # endet mitten im Jahr, nicht an einem Oktober-/April-Monatsende


def _params(variant: str, **over) -> dict:
    return {**strat.SPEC["params"], **VARIANTS[variant], **over}


def _panel(seed=5, start=START, end=END, cols=(ASSET, CASH, INTL)) -> Panel:
    """Synthetischer Kalender (Mo-Fr) mit Zufallspfaden; Eröffnung weicht vom Vortagsschluss leicht ab."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, end)
    close = pd.DataFrame({c: 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(idx)))) for c in cols}, index=idx)
    op = close.shift(1).fillna(close.iloc[0]) * (1 + rng.normal(0, 0.002, close.shape))
    return Panel(op, close)


def _oracle_month_ends(idx: pd.DatetimeIndex, month: int) -> pd.DatetimeIndex:
    """Letzter Datentag jedes vollständigen Kalendermonats `month` (Orakel nur im Test; Monat muss vor dem Datenende enden)."""
    s = pd.Series(idx, index=idx)
    out = [g.index[-1] for (_, m), g in s.groupby([idx.year, idx.month]) if m == month and g.index[-1] < idx[-1]]
    return pd.DatetimeIndex(out)


def _states_by_month(w: pd.DataFrame, asset: str, months: pd.PeriodIndex) -> dict:
    """Zustand (1 = investiert) am ERSTEN Tag jedes Monats gemäß dem letzten Signal davor."""
    out = {}
    for p in months:
        prev = w[asset].loc[:p.start_time - pd.Timedelta(days=1)]
        out[p] = np.nan if prev.empty else float(prev.iloc[-1])
    return out


# --------------------------------------------------------------------------------------
# Vertrag / Form
# --------------------------------------------------------------------------------------

def test_spec_contract():
    spec = strat.SPEC
    assert spec["id"] == "halloween_nov_apr_equity_etf"
    assert spec["family"] == "calendar" and spec["sources"] and spec["start"] == "1993-01-01"
    assert (ASSET, CASH, INTL) == ("SPY", "IEF", "EFA")
    assert len(spec["variants"]) <= 3 and set(spec["variants"]) == {"cash_ief", "efa"}
    assert spec["variants"]["cash_ief"] == {"cash_asset": CASH} and spec["variants"]["efa"] == {"asset": INTL}
    sig = inspect.signature(strat.weights)
    for name in list(spec["params"]) + [k for v in spec["variants"].values() for k in v]:
        assert name in sig.parameters, name
    assert spec["params"] == {"asset": ASSET, "start_month": 11, "n_months": 6, "cash_asset": None}
    assert spec["cost_bps"] == {ASSET: 2.0, CASH: 2.0, INTL: 2.0}
    assert set(spec["tickers"]) == {ASSET, CASH, INTL}


@pytest.mark.parametrize("variant", list(VARIANTS))
def test_shape_and_range(variant):
    panel = _panel()
    p = _params(variant)
    w = strat.weights(panel, **p)
    expected_cols = [p["asset"]] + ([p["cash_asset"]] if p["cash_asset"] else [])
    assert list(w.columns) == expected_cols
    # Herleitung: Daten 2001-01-02..2014-06-13; je Oktober-Monatsende (2001..2013 = 13) und je April-Monatsende
    # (2001..2014 = 14) eine Zeile -> 27 Zeilen (alle Kurse vorhanden).
    assert len(w) == 13 + 14
    assert w.notna().all().all()
    assert set(np.unique(w.to_numpy())) <= {0.0, 1.0}
    assert (w.sum(axis=1) <= 1.0 + 1e-12).all() and (w >= 0).all().all()  # kein Hebel, kein Short
    flags = month_end_flags(panel.close.index)
    assert w.index.isin(flags.index[flags.to_numpy()]).all()
    assert w.index.is_monotonic_increasing and not w.index.has_duplicates
    assert set(w.index.month) <= {4, 10}


# --------------------------------------------------------------------------------------
# Regel
# --------------------------------------------------------------------------------------

def test_entry_last_trading_day_of_october_exit_last_trading_day_of_april():
    panel = _panel()
    idx = panel.close.index
    w = strat.weights(panel)[ASSET]
    octs, aprs = _oracle_month_ends(idx, 10), _oracle_month_ends(idx, 4)
    assert list(w.index[w == 1.0]) == list(octs)
    assert list(w.index[w == 0.0]) == list(aprs)
    assert len(octs) == 13 and len(aprs) == 14
    assert (np.abs(np.diff(w.to_numpy())) == 1.0).all()           # Entry und Exit wechseln sich strikt ab
    assert w.iloc[0] == 0.0                                       # erstes Ereignis ab Januar 2001 ist der April-Exit


def test_variant_efa_uses_efa_column_only():
    panel = _panel()
    w_efa = strat.weights(panel, **_params("efa"))
    w_spy = strat.weights(panel)
    assert list(w_efa.columns) == [INTL] and list(w_spy.columns) == [ASSET]
    assert np.allclose(w_efa[INTL].to_numpy(), w_spy[ASSET].to_numpy())
    assert w_efa.index.equals(w_spy.index)


def test_variant_cash_ief_gets_the_remainder_and_waits_for_ief_prices():
    panel = _panel()
    close = panel.close.copy()
    close.loc[:"2003-06-30", CASH] = np.nan                        # IEF noch nicht gelistet
    p2 = Panel(close.copy(), close)
    w = strat.weights(p2, **_params("cash_ief"))
    assert list(w.columns) == [ASSET, CASH]
    assert (w.sum(axis=1) == 1.0).all() and (w >= 0).all().all()  # voll investiert: SPY oder IEF
    assert w.index.min() > pd.Timestamp("2003-06-30")
    assert (w.loc[w[ASSET] == 1.0, CASH] == 0.0).all() and (w.loc[w[ASSET] == 0.0, CASH] == 1.0).all()
    assert not p2.close.loc[w.index, CASH].isna().any()
    base = strat.weights(p2)
    assert list(w.index) == list(base.loc[w.index[0]:].index)


def test_no_weights_on_nan_asset_prices():
    panel = _panel()
    close = panel.close.copy()
    cut = pd.Timestamp("2005-02-15")
    close.loc[:cut, ASSET] = np.nan                                # SPY noch nicht verfügbar
    p2 = Panel(close.copy(), close)
    w = strat.weights(p2)
    assert w.index[0] == pd.Timestamp("2005-04-29") and w.iloc[0, 0] == 0.0
    assert not p2.close.loc[w.index, ASSET].isna().any()
    hole = pd.Timestamp("2008-10-31")
    close2 = panel.close.copy()
    close2.loc[hole, ASSET] = np.nan
    w2 = strat.weights(Panel(close2.copy(), close2))
    assert hole not in w2.index and pd.Timestamp("2009-04-30") in w2.index
    assert w2.equals(strat.weights(panel).drop(hole))


@pytest.mark.parametrize("start_month", range(1, 13))
def test_start_month_windows_cover_six_consecutive_months(start_month):
    panel = _panel()
    w = strat.weights(panel, start_month=start_month)
    months = pd.period_range("2002-01", "2013-12", freq="M")
    st = _states_by_month(w, ASSET, months)
    window = {(start_month - 1 + k) % 12 + 1 for k in range(6)}
    for p, s in st.items():
        assert s == (1.0 if p.month in window else 0.0), (start_month, p)
    assert sum(1 for p in months if st[p] == 1.0) == 6 * 12


def test_default_is_november_start():
    panel = _panel()
    assert strat.weights(panel).equals(strat.weights(panel, start_month=11, n_months=6))


@pytest.mark.parametrize("kw", [dict(start_month=0), dict(start_month=13), dict(n_months=0), dict(n_months=12)])
def test_invalid_window_params(kw):
    with pytest.raises(ValueError):
        strat.weights(_panel(), **kw)
    with pytest.raises(ValueError):
        strat.weights(_panel(), asset=ASSET, cash_asset=ASSET)


def test_signal_ignores_prices_entirely():
    a, b = _panel(seed=1), _panel(seed=99)
    assert strat.weights(a).equals(strat.weights(b))
    assert strat.weights(a, **_params("cash_ief")).equals(strat.weights(b, **_params("cash_ief")))


# --------------------------------------------------------------------------------------
# Kausalität
# --------------------------------------------------------------------------------------

@pytest.mark.parametrize("variant", list(VARIANTS))
def test_causality_check(variant):
    panel = _panel()
    p = _params(variant)
    assert check_causality(lambda pn: strat.weights(pn, **p), panel) == []


def test_future_prices_do_not_change_past_weights():
    panel = _panel()
    base = strat.weights(panel)
    cut = panel.close.index[int(len(panel.close) * 0.6)]
    close = panel.close.copy()
    close.loc[close.index > cut] *= 0.01
    other = strat.weights(Panel(close.copy(), close))
    assert base.loc[:cut].equals(other.loc[:cut])


def test_last_data_day_mid_month_is_not_a_signal_but_calendar_month_end_is():
    panel = _panel()
    idx = panel.close.index
    eo = _oracle_month_ends(idx, 10)
    d = eo[eo.year == 2006][0]
    w2 = strat.weights(panel.truncate(d))[ASSET]
    assert w2.index.max() == d and w2.iloc[-1] == 1.0
    w3 = strat.weights(panel.truncate(idx[idx.get_loc(d) - 1]))[ASSET]
    assert w3.index.max() < d


# --------------------------------------------------------------------------------------
# Engine-Integration (Eröffnung des Folgetags)
# --------------------------------------------------------------------------------------

def _engine_run(panel, w, **kw):
    rf = pd.Series(0.0, index=panel.close.index)
    return run_backtest(panel, w, cost=CostModel(default_bps=2.0), rf=rf, **kw)


def test_engine_integration_timing_and_exposure():
    panel = _panel(cols=(ASSET,))
    idx = panel.close.index
    w = strat.weights(panel)
    res = _engine_run(panel, w)
    assert (res.gross_exposure <= 1.0 + 1e-3).all()
    assert (res.weights[ASSET] >= -1e-9).all()
    s = w.index[w[ASSET] == 1.0][0]
    assert res.weights.loc[s, ASSET] == 0.0                              # am Signaltag noch nicht investiert
    assert res.weights.loc[idx[idx.get_loc(s) + 1], ASSET] > 0.95
    e = w.index[w[ASSET] == 0.0]
    e = e[e > s][0]
    assert res.weights.loc[e, ASSET] > 0.9
    assert res.weights.loc[idx[idx.get_loc(e) + 1], ASSET] < 1e-9


def test_engine_exposure_is_about_half_the_time_and_cash_in_summer():
    panel = _panel(cols=(ASSET,))
    res = _engine_run(panel, strat.weights(panel))
    inner = res.weights[ASSET].loc["2002-01-01":"2013-12-31"]
    assert (inner[inner.index.month.isin([12, 1, 2, 3])] > 0.95).all()
    assert (inner[inner.index.month.isin([6, 7, 8, 9])].abs() < 1e-9).all()
    assert 0.45 < (inner > 0.5).mean() < 0.55


def test_engine_exec_close_trades_on_the_signal_day():
    panel = _panel(cols=(ASSET,))
    w = strat.weights(panel)
    res = _engine_run(panel, w, exec_mode="close")
    s = w.index[w[ASSET] == 1.0][0]
    assert res.weights.loc[s, ASSET] > 0.95
