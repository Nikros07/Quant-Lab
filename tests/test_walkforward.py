import numpy as np
import pandas as pd
import pytest

from qlab import walkforward as wf


IDX = pd.bdate_range("2000-01-03", periods=1000)


def test_folds_no_overlap_and_cover_end():
    folds = wf.make_folds(IDX, n_folds=4, train_ratio=0.6)
    assert folds[0].train_start == IDX[0]
    assert folds[-1].test_end == IDX[-1]
    for f in folds:
        assert f.train_end < f.test_start
    for a, b in zip(folds, folds[1:]):
        assert a.test_end < b.test_start
        assert IDX.get_loc(b.test_start) == IDX.get_loc(a.test_end) + 1
    total_test = sum(IDX.get_loc(f.test_end) - IDX.get_loc(f.test_start) + 1 for f in folds)
    assert total_test == 400


def test_folds_rolling_and_embargo():
    folds = wf.make_folds(IDX, n_folds=2, train_ratio=0.5, anchored=False, embargo=5)
    for f in folds:
        n_train = IDX.get_loc(f.train_end) - IDX.get_loc(f.train_start) + 1
        assert n_train == 500
        assert IDX.get_loc(f.test_start) - IDX.get_loc(f.train_end) == 6
    with pytest.raises(ValueError):
        wf.make_folds(IDX[:5], n_folds=4)


def test_walk_forward_picks_true_edge():
    rng = np.random.default_rng(0)
    noise = {f"n{i}": pd.Series(rng.normal(0, 0.01, len(IDX)), IDX) for i in range(5)}
    noise["edge"] = pd.Series(rng.normal(0.002, 0.01, len(IDX)), IDX)
    out = wf.walk_forward(noise, wf.make_folds(IDX, 4))
    assert set(out["folds"]["selected"]) == {"edge"}
    assert out["median_test_rank"] == pytest.approx(1.0)
    assert len(out["oos_returns"]) == 400


def test_walk_forward_test_window_never_used_for_selection():
    # Variante A ist im Training gut, im Test katastrophal; B umgekehrt. Auswahl muss A bleiben.
    a = pd.Series(0.001, IDX)
    b = pd.Series(-0.001, IDX)
    folds = wf.make_folds(IDX, 1, train_ratio=0.6)
    a.loc[folds[0].test_start:] = -0.01
    b.loc[folds[0].test_start:] = 0.01
    a = a + np.random.default_rng(1).normal(0, 1e-4, len(IDX))
    b = b + np.random.default_rng(2).normal(0, 1e-4, len(IDX))
    out = wf.walk_forward({"A": a, "B": b}, folds)
    assert out["folds"]["selected"].iloc[0] == "A"
    assert out["folds"]["test_rank"].iloc[0] == 0.0
    assert out["decay"] > 0


def test_parameter_sensitivity_plateau_vs_peak():
    plateau = {1: 0.5, 2: 0.9, 3: 1.0, 4: 0.95, 5: 0.92, 6: 0.4}
    r = wf.parameter_sensitivity(plateau)
    assert r["verdict"] == "stable_plateau"
    assert r["plateau_values"] == (2.0, 3.0, 4.0, 5.0)
    assert r["robust_value"] in (3.0, 4.0)
    peak = {1: 0.1, 2: 0.1, 3: 1.0, 4: 0.1, 5: 0.1}
    assert wf.parameter_sensitivity(peak)["verdict"] == "isolated_peak"
    assert wf.parameter_sensitivity({1: 1.0, 2: 2.0})["verdict"] == "insufficient_data"
    # Richtung umkehren (z. B. Drawdown: kleiner ist besser)
    r2 = wf.parameter_sensitivity({1: 0.3, 2: 0.1, 3: 0.3}, higher_is_better=False)
    assert r2["best_value"] == 2.0
