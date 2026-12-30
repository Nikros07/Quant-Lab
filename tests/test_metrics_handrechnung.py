"""qlab.metrics: Kennzahlen gegen Handrechnung (Geldrechnung nur mit Tests aendern)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from qlab import metrics as m


def _bdays(n, start="2020-01-01"):
    return pd.bdate_range(start, periods=n)


def test_sharpe_daily_handrechnung():
    assert m.sharpe_daily([0.01, 0.02, 0.03]) == pytest.approx(2.0)          # Mittel 0,02 / Std 0,01
    assert m.sharpe_daily([0.01, 0.02, 0.03], rf=0.01) == pytest.approx(1.0)  # Ueberrendite 0,01 / 0,01
    assert m.sharpe_daily(pd.Series([0.01, 0.02, 0.03]), rf=pd.Series([0.0, 0.0, 0.0])) == pytest.approx(2.0)


def test_sharpe_daily_randfaelle_geben_nan():
    assert np.isnan(m.sharpe_daily([0.01, 0.02]))            # zu kurz
    assert np.isnan(m.sharpe_daily([0.01, 0.01, 0.01]))      # keine Streuung
    assert np.isnan(m.sharpe_daily([np.nan, np.nan, 0.01]))  # NaN wird verworfen, Rest zu kurz
    assert m.sharpe_daily([np.nan, 0.01, 0.02, 0.03]) == pytest.approx(2.0)


def test_periods_per_year():
    idx = pd.date_range("2020-01-01", periods=731, freq="D")   # 730 Tage = 1,9986 Jahre
    assert m.periods_per_year(idx) == pytest.approx(731 / (730 / 365.25))
    assert m.periods_per_year(idx[:1]) == m.TRADING_DAYS       # eine Beobachtung: Standard


def test_drawdown_handrechnung():
    nav = pd.Series([1.0, 2.0, 1.0, 1.5, 3.0])
    assert m.drawdown(nav).tolist() == pytest.approx([0.0, 0.0, -0.5, -0.25, 0.0])


def test_underwater_days_laengste_strecke():
    assert m.underwater_days(pd.Series([1.0, 2.0, 1.0, 1.5, 1.9, 3.0])) == 3
    assert m.underwater_days(pd.Series([1.0, 1.1, 1.2])) == 0
    assert m.underwater_days(pd.Series([1.0, 0.9, 1.1, 1.0, 0.95, 1.2])) == 2   # 2 Strecken zu 1 bzw. 2 Tagen


def test_summarize_zu_kurz_liefert_nur_anzahl():
    assert m.summarize(pd.Series(0.01, index=_bdays(10))) == {"n_days": 10}
    assert m.summarize(pd.Series([np.nan] * 5 + [0.01] * 10, index=_bdays(15))) == {"n_days": 10}


def test_summarize_konstante_rendite():
    n = 300
    r = pd.Series(0.001, index=_bdays(n))
    s = m.summarize(r)
    assert s["total_return"] == pytest.approx(1.001 ** n - 1)
    assert s["max_dd"] == pytest.approx(0.0)
    assert np.isnan(s["calmar"])                                # kein Verlust -> kein Calmar
    # Hinweis: sharpe ist hier KEIN NaN, sondern ~1e16: die Std ist Rundungsrauschen (~1e-19), und "std > 0" prueft nur auf exakt 0.
    # Bei echten Renditen irrelevant; eine Reihe, die exakt dem Zins folgt, hat Ueberrendite exakt 0 (siehe naechster Test).
    assert s["underwater_days"] == 0 and s["pos_years"] == 1.0
    ppy = m.periods_per_year(r.index)
    assert s["cagr"] == pytest.approx((1.001 ** n) ** (ppy / n) - 1)


def test_summarize_reihe_gleich_zins_hat_kein_sharpe():
    idx = _bdays(100)
    rf = pd.Series(0.0001, index=idx)
    s = m.summarize(rf.copy(), rf=rf)
    assert np.isnan(s["sharpe"]) and np.isnan(s["sortino"])


def test_summarize_ein_einbruch_bestimmt_max_dd():
    r = pd.Series(0.001, index=_bdays(300))
    r.iloc[150] = -0.10
    s = m.summarize(r)
    assert s["max_dd"] == pytest.approx(-0.10 * 1.0, abs=1e-12)   # nav faellt genau um die Tagesrendite
    assert s["calmar"] == pytest.approx(s["cagr"] / 0.10, rel=1e-9)
    assert s["worst_year"] < s["best_year"] or s["worst_year"] == s["best_year"]
    assert s["skew"] < 0


def test_summarize_rf_senkt_sharpe():
    rng = np.random.default_rng(1)
    r = pd.Series(rng.normal(0.0005, 0.01, 500), index=_bdays(500))
    ohne = m.summarize(r)["sharpe"]
    mit = m.summarize(r, rf=pd.Series(0.0002, index=r.index))["sharpe"]
    assert mit < ohne


def test_summarize_zusatzkennzahlen():
    rng = np.random.default_rng(2)
    idx = _bdays(400)
    b = pd.Series(rng.normal(0.0004, 0.01, 400), index=idx)
    r = 2.0 * b
    s = m.summarize(r, turnover=pd.Series(0.5, index=idx), cost=pd.Series(0.0001, index=idx),
                    bench=b, exposure=pd.Series(1.5, index=idx))
    ppy = m.periods_per_year(idx)
    assert s["turnover_per_year"] == pytest.approx(0.5 * ppy)
    assert s["cost_drag_per_year"] == pytest.approx(0.0001 * ppy)
    assert s["avg_gross"] == pytest.approx(1.5)
    assert s["beta"] == pytest.approx(2.0) and s["corr"] == pytest.approx(1.0)
    assert s["alpha_ann"] == pytest.approx(0.0, abs=1e-9)


def test_summarize_benchmark_zu_kurz_laesst_beta_weg():
    idx = _bdays(100)
    r = pd.Series(np.random.default_rng(3).normal(0, 0.01, 100), index=idx)
    assert "beta" not in m.summarize(r, bench=r.iloc[:50])                      # <= 60 Werte


def test_rolling_window_table():
    idx = _bdays(5 * 252 + 400)
    bench = pd.Series(0.0003, index=idx)
    vorn = m.rolling_window_table(bench + 0.0002, bench)
    assert vorn["windows"] >= 3 and vorn["share_beating"] == 1.0 and vorn["median_excess_cagr"] > 0
    hinten = m.rolling_window_table(bench - 0.0002, bench)
    assert hinten["share_beating"] == 0.0
    assert m.rolling_window_table(bench.iloc[:300], bench.iloc[:300]) == {"windows": 0}   # zu kurz
