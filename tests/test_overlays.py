import numpy as np
import pandas as pd
import pytest

from qlab import overlays as ov

LADDER = [(0.20, 0.0), (0.10, 0.5)]


def _s(vals):
    return pd.Series(vals, index=pd.bdate_range("2021-01-01", periods=len(vals)), dtype=float)


def test_ladder_multiplier():
    assert ov.ladder_multiplier(0.05, LADDER) == 1.0
    assert ov.ladder_multiplier(-0.12, LADDER) == 0.5
    assert ov.ladder_multiplier(0.25, LADDER) == 0.0
    assert ov.ladder_multiplier(float("nan"), LADDER) == 0.0
    with pytest.raises(ValueError):
        ov.ladder_multiplier(0.1, [(0.1, 0.5), (0.2, 0.0)])


def test_rolling_drawdown_forgets_old_high():
    r = _s([0.0, -0.3, 0.0, 0.0, 0.0])
    dd_all = ov.rolling_drawdown(r, 100)
    dd_w = ov.rolling_drawdown(r, 2)
    assert dd_all.iloc[-1] == pytest.approx(-0.3)
    assert dd_w.iloc[-1] == pytest.approx(0.0)  # altes Hoch aus dem Fenster gefallen


def test_brake_is_causal():
    rng = np.random.default_rng(0)
    r = _s(rng.normal(0, 0.03, 300))
    m = ov.brake_multiplier(r, LADDER, window=60)
    # Zukunft verändern darf die Vergangenheit nicht ändern
    r2 = r.copy()
    r2.iloc[200:] = -0.2
    m2 = ov.brake_multiplier(r2, LADDER, window=60)
    pd.testing.assert_series_equal(m.iloc[:201], m2.iloc[:201])
    # Der Crash an Tag 200 wirkt erst ab Tag 201
    assert m2.iloc[201] == 0.0


def test_brake_reacts_and_recovers():
    r = _s([0.0] * 5 + [-0.15] + [0.0] * 30)
    m = ov.brake_multiplier(r, LADDER, window=10)
    assert m.iloc[5] == 1.0
    assert m.iloc[6] == 0.5
    assert m.iloc[-1] == 1.0  # nach Fensterende wieder voll


def test_apply_and_scale():
    r = _s([0.1, 0.1])
    m = pd.Series([1.0, 0.5], index=r.index)
    out = ov.apply_to_returns(r, m, cash=0.0)
    assert list(out) == pytest.approx([0.1, 0.05])
    w = pd.DataFrame({"A": [0.6, 0.6], "B": [0.4, 0.4]}, index=r.index)
    sw = ov.scale_weights(w, m)
    assert sw.iloc[1].sum() == pytest.approx(0.5)
