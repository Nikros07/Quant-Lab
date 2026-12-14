"""Tests für scripts/check_crypto_kr.py (Prüfblock KR): Holdout-Schnitt, Signal-Logik, Kausalität."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("check_crypto_kr", ROOT / "scripts" / "check_crypto_kr.py")
kr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kr)

from qlab import engine  # noqa: E402


def synth_panel(n=900, coins=("btc", "eth", "xrp"), seed=3):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2016-01-01", periods=n, freq="D")
    close = pd.DataFrame({c: 100 * np.exp(np.cumsum(rng.normal(0.001, 0.04, n))) for c in coins}, index=idx)
    close.iloc[:50, 1] = np.nan          # eth später gelistet
    mvrv = pd.DataFrame({c: 1.5 + np.cumsum(rng.normal(0, 0.05, n)) for c in coins}, index=idx).abs() + 0.2
    cap = close * pd.Series({c: 1e6 * (i + 1) for i, c in enumerate(coins)})
    return kr.KRPanel(close, mvrv, cap)


def test_cut_holdout_removes_2023():
    idx = pd.date_range("2022-12-25", "2023-01-10", freq="D")
    df = pd.DataFrame({"PriceUSD": 1.0}, index=idx)
    out = kr.cut_holdout(df)
    assert out.index.max() == pd.Timestamp("2022-12-31")


def test_ens_vote_hand():
    c = pd.Series(np.arange(1.0, 301.0))   # stetig steigend -> alle SMA-Regeln "über"
    v = kr.ens_vote(c)
    assert (v.iloc[:199] == 0).all()        # vor 200 Closes kein Gewicht
    assert v.iloc[199] == 1.0 and v.iloc[-1] == 1.0
    assert (kr.ens_vote(-c + 400).iloc[199:] == 0).all()


def test_mvrv_state_machine():
    vals = [1.0] * 10 + [5.0] + [3.0] * 3 + [0.9] + [1.0] * 3
    m = pd.Series(vals, index=pd.date_range("2020-01-01", periods=len(vals)))
    out = kr.mvrv_out_state(m, q_hi=0.95, min_hist=5)
    # MVRV wird einen Tag verzögert: Spitze an Tag 10 wirkt ab Tag 11
    assert not out.iloc[10] and out.iloc[11]
    assert out.iloc[14]                       # 3,0 liegt über dem Median -> bleibt raus
    assert not out.iloc[16]                   # 0,9 an Tag 14 -> ab Tag 15/16 wieder drin (Median 1,0)


def test_halving_window_bounds():
    idx = pd.DatetimeIndex(["2015-07-09", "2015-07-10", "2017-12-31", "2018-01-01", "2014-06-01"])
    w = kr.halving_window(idx)
    assert list(w) == [False, True, True, False, False]   # 2016-07-09 - 365 = 2015-07-10 (Schaltjahr)


def test_vol_scale_caps_at_one():
    c = pd.Series(100 * np.exp(np.cumsum(np.full(100, 0.0001))))
    assert kr.vol_scale(c).iloc[-1] == 1.0


def test_rotation_only_sundays_and_cash_when_negative():
    p = synth_panel()
    w = kr.w_rotation(p, 60)
    rows = w.dropna(how="all")
    assert (rows.index.day_of_week == 6).all()
    assert rows.sum(axis=1).isin([0.0, 1.0]).all()
    down = kr.KRPanel(p.close.iloc[::-1].set_axis(p.close.index), p.mvrv, p.cap)   # fallende Kurse
    assert (kr.w_rotation(down, 60).dropna(how="all").iloc[-50:].sum(axis=1) == 0).any()


def test_top10_members_k_and_no_unlisted():
    p = synth_panel()
    mem = kr.top10_members(p, k=2, min_hist=90)
    assert (mem.sum(axis=1) <= 2).all()
    # eth hat erst ab Tag 50 Kurs, darf vor 90 Kurstagen nicht im Korb sein
    first_eth = mem.index[mem["eth"] > 0].min()
    assert first_eth >= p.close.index[50 + 89]


@pytest.mark.parametrize("fn", [kr.w_mvrv_gate, kr.w_ens_x_mvrv, kr.w_halving, kr.w_ens_x_halving,
                                kr.w_ens_voltarget, lambda p: kr.w_rotation(p, 60), kr.w_top10_trend,
                                kr.w_top10_bh])
def test_causality(fn):
    p = synth_panel()
    assert engine.check_causality(fn, p, n_cuts=4) == []


def test_weights_bounded_no_leverage():
    p = synth_panel()
    for fn in (kr.w_ens_voltarget, kr.w_top10_trend, kr.w_ens_x_mvrv):
        w = fn(p).fillna(0.0)
        assert (w >= 0).all().all() and (w.sum(axis=1) <= 1.0 + 1e-12).all()


def test_backtest_starts_invested_on_window_start():
    p = synth_panel()
    w = kr.w_buyhold(p, ("btc",))
    res = kr.backtest(p, w, ("2016-06-01", "2018-06-01"), rf=pd.Series(0.0, index=p.close.index))
    assert res.weights["btc"].iloc[1] > 0.95
