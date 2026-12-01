"""Engine-Tests auf synthetischen Daten (kein Netz). Bekannte Antworten statt Vertrauen."""
import numpy as np
import pandas as pd
import pytest

from qlab.data import Panel
from qlab.engine import CostModel, check_causality, run_backtest


def make_panel(n=1500, tickers=("A", "B"), seed=1, drift=0.0003, vol=0.01):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2010-01-01", periods=n)
    closes, opens = {}, {}
    for k, t in enumerate(tickers):
        r_on = rng.normal(drift / 2, vol / 2, n)
        r_id = rng.normal(drift / 2, vol / 2, n)
        c = np.empty(n); o = np.empty(n)
        prev = 100.0
        for i in range(n):
            o[i] = prev * (1 + r_on[i])
            c[i] = o[i] * (1 + r_id[i])
            prev = c[i]
        closes[t], opens[t] = c, o
    close = pd.DataFrame(closes, index=idx)
    open_ = pd.DataFrame(opens, index=idx)
    return Panel(open_, close)


ZERO = CostModel(default_bps=0.0, short_fee_annual=0.0, lever_spread_annual=0.0)


def rf_zero(panel):
    return pd.Series(0.0, index=panel.close.index)


def test_buy_and_hold_matches_price_ratio():
    p = make_panel(tickers=("A",))
    tgt = pd.DataFrame({"A": [1.0]}, index=[p.close.index[0]])
    res = run_backtest(p, tgt, cost=ZERO, rf=rf_zero(p))
    # Signal an Tag 0, Kauf zur Eröffnung Tag 1 -> NAV-Ende = close[-1]/open[1]
    expected = p.close["A"].iloc[-1] / p.open["A"].iloc[1]
    assert res.nav.iloc[-1] == pytest.approx(expected, rel=1e-9)
    assert res.n_trades == 1


def test_exec_close_next_is_later_than_open():
    p = make_panel(tickers=("A",))
    tgt = pd.DataFrame({"A": [1.0]}, index=[p.close.index[0]])
    r = run_backtest(p, tgt, cost=ZERO, rf=rf_zero(p), exec_mode="close_next")
    expected = p.close["A"].iloc[-1] / p.close["A"].iloc[1]
    assert r.nav.iloc[-1] == pytest.approx(expected, rel=1e-9)


def test_single_round_trip_cost():
    p = make_panel(tickers=("A",), drift=0.0, vol=0.0)  # flache Preise
    idx = p.close.index
    tgt = pd.DataFrame({"A": [1.0, 0.0]}, index=[idx[0], idx[10]])
    res = run_backtest(p, tgt, cost=CostModel(default_bps=10.0), rf=rf_zero(p))
    # Zielgewicht gilt nach Kosten: Kauf auf Position 1/1,001, Cash danach exakt 0 (kein Kredit).
    # Verkauf der ganzen Position kostet 10 bp davon -> NAV-Ende 0,999 / 1,001.
    assert res.nav.iloc[-1] == pytest.approx(0.999 / 1.001, rel=1e-9)
    # Umschlag = Volumen / 2 / NAV: Kauf (1/1,001)/2/1, Verkauf (1/1,001)/2/(1/1,001) = 0,5.
    assert res.turnover.sum() == pytest.approx(0.5 / 1.001 + 0.5, rel=1e-9)


@pytest.mark.parametrize("exec_mode", ["open", "close_next", "close"])
def test_full_buy_has_no_cost_leverage(exec_mode):
    """Audit-Schwaeche 5: nach vollem Kauf darf das Gewicht nicht ueber dem Ziel liegen (vorher 1,001)."""
    p = make_panel(tickers=("A",), drift=0.0, vol=0.0)
    tgt = pd.DataFrame({"A": [1.0]}, index=[p.close.index[0]])
    res = run_backtest(p, tgt, cost=CostModel(default_bps=10.0), rf=rf_zero(p), exec_mode=exec_mode)
    assert res.weights["A"].max() == pytest.approx(1.0, abs=1e-12)
    assert res.weights["A"].iloc[-1] == pytest.approx(1.0, abs=1e-12)


def test_weights_after_costs_equal_targets_two_assets():
    p = make_panel(tickers=("A", "B"), drift=0.0, vol=0.0)
    tgt = pd.DataFrame({"A": [0.6], "B": [0.4]}, index=[p.close.index[0]])
    res = run_backtest(p, tgt, cost=CostModel(default_bps=25.0), rf=rf_zero(p), exec_mode="close_next")
    assert res.weights.iloc[-1].to_list() == pytest.approx([0.6, 0.4], abs=1e-12)


def test_cash_earns_risk_free():
    p = make_panel(tickers=("A",))
    rf = pd.Series(0.0001, index=p.close.index)
    tgt = pd.DataFrame({"A": [0.0]}, index=[p.close.index[0]])
    res = run_backtest(p, tgt, cost=ZERO, rf=rf)
    assert res.nav.iloc[-1] == pytest.approx(1.0001 ** len(p.close), rel=1e-9)


def test_leverage_pays_financing():
    p = make_panel(tickers=("A",), drift=0.0, vol=0.0)
    rf = pd.Series(0.0002, index=p.close.index)
    tgt = pd.DataFrame({"A": [2.0]}, index=[p.close.index[0]])
    res = run_backtest(p, tgt, cost=CostModel(default_bps=0.0, lever_spread_annual=0.0), rf=rf)
    # Flache Preise, Hebel 2: Kredit 1.0 zahlt RF -> NAV fällt
    assert res.nav.iloc[-1] < 1.0
    assert res.gross_exposure.iloc[5] == pytest.approx(2.0, rel=1e-3)


def test_drift_without_signal_has_no_turnover():
    p = make_panel(tickers=("A", "B"))
    tgt = pd.DataFrame({"A": [0.5], "B": [0.5]}, index=[p.close.index[0]])
    res = run_backtest(p, tgt, cost=CostModel(default_bps=5.0), rf=rf_zero(p))
    assert res.n_trades == 2
    w_end = res.weights.iloc[-1]
    assert abs(w_end["A"] - 0.5) > 1e-3  # Gewichte driften


def test_unknown_ticker_raises():
    p = make_panel(tickers=("A",))
    tgt = pd.DataFrame({"ZZZ": [1.0]}, index=[p.close.index[0]])
    with pytest.raises(KeyError):
        run_backtest(p, tgt, cost=ZERO, rf=rf_zero(p))


def test_nan_price_blocks_trade_then_executes():
    p = make_panel(tickers=("A",))
    idx = p.close.index
    p.open.iloc[1:4, 0] = np.nan  # nicht handelbar an Tagen 1..3
    p.close.iloc[1:4, 0] = np.nan
    tgt = pd.DataFrame({"A": [1.0]}, index=[idx[0]])
    res = run_backtest(p, tgt, cost=ZERO, rf=rf_zero(p))
    assert res.skipped_orders >= 1
    assert res.weights["A"].iloc[10] > 0.9  # später doch gekauft


def _open_gap_panel(bad_open):
    idx = pd.bdate_range("2020-01-01", periods=10)
    cl = pd.DataFrame({"A": [100, 101, 102, 103, 110, 111, 112, 113, 114, 115.0]}, index=idx)
    op = cl.copy()
    op.iloc[4, 0] = bad_open          # Open fehlt an Tag 4, Close 110 ist da
    return Panel(op, cl), idx


@pytest.mark.parametrize("bad_open", [np.nan, 0.0, -1.0])
def test_bad_open_replaced_by_previous_close(bad_open):
    """Prüfstand-Befund 2026-11-30: Open NaN kostete den Tagesgewinn, Open 0 setzte den NAV auf 0."""
    p, idx = _open_gap_panel(bad_open)
    tgt = pd.DataFrame({"A": [1.0]}, index=[idx[0]])
    res = run_backtest(p, tgt, cost=ZERO, rf=pd.Series(0.0, index=idx))
    assert res.nav.iloc[-1] == pytest.approx(115 / 101, rel=1e-12)   # Kauf zum Open von Tag 1 (=101)
    assert res.nav.iloc[4] == pytest.approx(110 / 101, rel=1e-12)
    assert res.open_filled == 1


def test_bad_open_trade_executes_at_previous_close():
    p, idx = _open_gap_panel(np.nan)
    tgt = pd.DataFrame({"A": [1.0]}, index=[idx[3]])               # Signal am Schluss von Tag 3, Handel Tag 4
    res = run_backtest(p, tgt, cost=ZERO, rf=pd.Series(0.0, index=idx))
    assert res.skipped_orders == 0
    assert res.nav.iloc[-1] == pytest.approx(115 / 103, rel=1e-12)


def test_bad_open_on_first_day_is_not_tradable():
    idx = pd.bdate_range("2020-01-01", periods=5)
    cl = pd.DataFrame({"A": [100, 101, 102, 103, 104.0]}, index=idx)
    op = cl.copy(); op.iloc[0, 0] = 0.0
    from qlab.engine import _repair_open
    arr, n = _repair_open(op, cl)
    assert np.isnan(arr[0, 0]) and n == 0


# ---- Kausalität ---------------------------------------------------------------------

def honest_momentum(panel):
    px = panel.close["A"]
    sig = (px / px.shift(60) - 1 > 0).astype(float)
    sig = sig[sig.index.to_series().dt.is_month_end | True]  # täglich
    out = pd.DataFrame({"A": sig})
    out.iloc[:60] = np.nan
    return out


def cheating_strategy(panel):
    px = panel.close["A"]
    sig = (px.shift(-1) / px - 1 > 0).astype(float)  # schaut einen Tag in die Zukunft
    out = pd.DataFrame({"A": sig})
    return out


def full_sample_zscore(panel):
    px = panel.close["A"].pct_change()
    z = (px - px.mean()) / px.std()  # globale Statistik = Look-ahead
    return pd.DataFrame({"A": (z > 0).astype(float)})


def test_causality_passes_honest_strategy():
    assert check_causality(honest_momentum, make_panel(tickers=("A",))) == []


def test_causality_detects_future_peek():
    assert check_causality(cheating_strategy, make_panel(tickers=("A",)))


def test_causality_detects_full_sample_statistics():
    assert check_causality(full_sample_zscore, make_panel(tickers=("A",)))


def test_cheater_would_profit_but_check_flags_it():
    p = make_panel(tickers=("A",))
    res = run_backtest(p, cheating_strategy(p), cost=ZERO, rf=rf_zero(p))
    # Der Betrüger erzielt (wegen Open-Ausführung) nur teilweise Vorteil, muss aber auffallen:
    assert check_causality(cheating_strategy, p)
    assert np.isfinite(res.nav.iloc[-1])


def test_missing_or_zero_open_does_not_lose_return():
    """Open = NaN oder 0 bei vorhandenem Close darf die Tagesrendite nicht verlieren (Audit 2026-12-01)."""
    import numpy as np
    import pandas as pd
    from qlab.data import Panel
    from qlab.engine import CostModel, run_backtest

    idx = pd.bdate_range("2020-01-01", periods=10)
    cl = pd.DataFrame({"A": [100, 101, 102, 103, 110, 111, 112, 113, 114, 115.]}, index=idx)
    tgt = pd.DataFrame({"A": [1.0]}, index=[idx[0]])
    rf = pd.Series(0.0, index=idx)
    for bad in (np.nan, 0.0):
        op = cl.copy()
        op.iloc[4, 0] = bad
        r = run_backtest(Panel(op, cl), tgt, cost=CostModel(default_bps=0), rf=rf)
        assert abs(r.nav.iloc[-1] - 115 / 101) < 1e-9
