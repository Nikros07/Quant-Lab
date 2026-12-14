"""Holdout-Sperre ab 2023-01-01 in Walk-forward und Monte-Carlo."""
import numpy as np
import pandas as pd
import pytest

from qlab.holdout import HOLDOUT_START, HoldoutError, assert_before_holdout
from qlab.montecarlo import analyse_returns, bootstrap_paths
from qlab.walkforward import make_folds


def _ret(end):
    idx = pd.bdate_range(end=end, periods=800)
    return pd.Series(np.random.default_rng(0).normal(0.0004, 0.01, len(idx)), index=idx)


def test_vor_holdout_ok():
    r = _ret("2022-12-30")
    assert_before_holdout(r)
    assert len(make_folds(r.index, n_folds=4)) == 4
    assert analyse_returns(r, horizon=250, n_paths=50)["horizon"] == 250


def test_ab_holdout_abgelehnt():
    r = _ret("2023-01-02")
    with pytest.raises(HoldoutError):
        make_folds(r.index)
    with pytest.raises(HoldoutError):
        analyse_returns(r, horizon=250, n_paths=50)
    with pytest.raises(HoldoutError):
        bootstrap_paths(r, 100, 10)


def test_grenztag_genau_2023_01_01():
    idx = pd.DatetimeIndex([HOLDOUT_START - pd.Timedelta(days=1), HOLDOUT_START])
    with pytest.raises(HoldoutError):
        assert_before_holdout(idx)
    assert_before_holdout(idx[:1])


def test_bewusst_oeffnen_und_arrays_ohne_datum():
    r = _ret("2024-06-28")
    assert len(make_folds(r.index, n_folds=3, allow_holdout=True)) == 3
    assert bootstrap_paths(r, 50, 5, allow_holdout=True).shape == (5, 50)
    assert bootstrap_paths(r.to_numpy(), 50, 5).shape == (5, 50)   # kein Datumsindex -> nicht prüfbar
