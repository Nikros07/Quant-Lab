import numpy as np
import pandas as pd
import pytest

from qlab import riskmetrics as rm


def _s(vals):
    return pd.Series(vals, index=pd.bdate_range("2020-01-01", periods=len(vals)))


def test_ulcer_hand_calc():
    # NAV 1.0, 0.9, 0.99, 1.1 -> dd 0, -0.1, -0.01, 0
    r = _s([0.0, -0.1, 0.1, 1.1 / 0.99 - 1])
    ui = rm.ulcer_index(r)
    assert ui == pytest.approx(np.sqrt((0.01 + 0.0001) / 4))


def test_ulcer_zero_when_monotone():
    assert rm.ulcer_index(_s([0.01] * 10)) == 0.0
    assert np.isnan(rm.martin_ratio(_s([0.01] * 10)))


def test_drawdown_durations_segments():
    r = _s([0.0, -0.1, 0.05, 0.1, -0.05])
    t = rm.drawdown_durations(r)
    assert list(t["days"]) == [2, 1]
    assert t["depth"].iloc[0] == pytest.approx(-0.1)
    assert pd.isna(t["end"].iloc[1])


def test_cdar_is_mean_of_worst_tail():
    r = _s([0.0, -0.1, 0.0, 0.0])  # dd: 0, .1, .1, .1
    assert rm.cdar(r, alpha=0.25) == pytest.approx(0.1)
    assert rm.cdar(r, alpha=0.99) == pytest.approx(0.075)
    with pytest.raises(ValueError):
        rm.cdar(r, alpha=0)
