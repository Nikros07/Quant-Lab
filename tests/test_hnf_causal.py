"""Kausalitaets- und Handrechnungstests fuer scripts/check_hnf.py (H-NF1, H-NF2)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_hnf as h  # noqa: E402


def _me_series(vals):
    return pd.Series(vals, index=pd.date_range("2000-01-31", periods=len(vals), freq="ME"))


def test_alarm_needs_three_negative_months_and_three_above_half():
    s = _me_series([1, -0.1, -0.2, 0.3, 0.4, 0.6, 0.6, 0.6, 0.6])
    st = h.alarm_states(s)
    # Monate 2,3 negativ, Monat 4 positiv -> Zaehler reset, kein Alarm
    assert not st.any()
    s = _me_series([1, -0.1, -0.2, -0.3, -0.1, 0.4, 0.6, 0.6, 0.4, 0.6, 0.6, 0.6])
    st = h.alarm_states(s)
    assert list(st.astype(int)) == [0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0]
    # 0.4 unterbricht die Serie ueber 0,5 (Monat 8), erst Monate 9-11 sind drei in Folge


def test_alarm_state_ignores_future():
    rng = np.random.default_rng(0)
    s = _me_series(rng.normal(0.5, 1.0, 80))
    full = h.alarm_states(s)
    cut = s.index[40]
    short = h.alarm_states(s.loc[:cut])
    assert (full.loc[:cut] == short).all()


def test_weights_delay_and_levels():
    idx = pd.bdate_range("2020-01-01", "2020-06-30")
    me = idx[idx.to_series().groupby([idx.year, idx.month]).transform("max") == idx]
    st = pd.Series([False, True, True, False, False, False][: len(me)], index=me)
    w = h.weights_from_alarm(st, idx)
    sig = me[1]                                            # Alarm beginnt am Signaltag
    pos = idx.get_loc(sig)
    assert w.iloc[pos] != 0.5 and w.iloc[pos + 1] != 0.5   # noch nicht wirksam
    assert w.iloc[pos + h.DELAY] == 0.5
    assert w.iloc[:h.DELAY + 1].isna().all() or w.iloc[0] != w.iloc[0]


def test_mix_return_costs_on_weight_change():
    idx = pd.bdate_range("2021-01-01", periods=5)
    w = pd.Series([1, 1, 0.5, 0.5, 1.0], index=idx)
    eq = pd.Series(0.01, index=idx)
    alt = pd.Series(0.0, index=idx)
    r = h.mix_return(w, eq, alt, cost_bp=10.0)
    assert abs(r.iloc[0] - 0.01) < 1e-12
    assert abs(r.iloc[2] - (0.005 - 0.5 * 10 / 1e4)) < 1e-12      # Umschichtung 0,5 -> 5 bp Kosten
    assert abs(r.iloc[4] - (0.01 - 0.5 * 10 / 1e4)) < 1e-12


def _factors(n=1500, seed=3):
    idx = pd.bdate_range("2010-01-01", periods=n)
    rng = np.random.default_rng(seed)
    return pd.DataFrame(rng.normal(0.0003, 0.01, (n, 3)), index=idx, columns=["A", "B", "C"])


def test_factor_weights_ignore_future_and_are_delayed():
    f = _factors()
    w = h.factor_weights(f)
    cut = f.index[900]
    f2 = f.copy()
    f2.loc[f2.index > cut] *= -5.0
    w2 = h.factor_weights(f2)
    early = w.dropna().index[w.dropna().index <= cut]
    assert len(early) > 100
    assert np.allclose(w.loc[early].to_numpy(), w2.loc[early].to_numpy())


def test_factor_return_hand_calc_and_cap():
    idx = pd.bdate_range("2020-01-01", periods=4)
    f = pd.DataFrame({"A": [0.01, 0.01, 0.01, 0.01], "B": [0.0, 0.0, 0.0, 0.0]}, index=idx)
    rf = pd.Series(0.0001, index=idx)
    w = pd.DataFrame({"A": [1.0, 1.0, -1.0, -1.0], "B": [0.5, 0.5, 0.5, 0.5]}, index=idx)
    r = h.factor_return(f, rf, w, cost_bp=10.0)
    assert abs(r.iloc[0] - (0.0001 + 1.0 * 0.01 / 2)) < 1e-12
    assert abs(r.iloc[2] - (0.0001 - 0.01 / 2 - (2.0 / 2) * 10 / 1e4)) < 1e-12   # Vorzeichenwechsel A: |dw|/2 = 1


def test_factor_weight_cap():
    idx = pd.bdate_range("2010-01-01", periods=600)
    f = pd.DataFrame({"A": np.where(np.arange(600) % 2 == 0, 1e-5, -1e-5) + 1e-6}, index=idx)   # fast keine Vol
    w = h.factor_weights(f, cap=3.0).dropna()
    assert w.abs().to_numpy().max() <= 3.0 + 1e-12
