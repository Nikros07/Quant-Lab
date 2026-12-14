import numpy as np
import pandas as pd
import pytest

from qlab import montecarlo as mc


def test_stationary_indices_shape_range_and_blocks():
    rng = np.random.default_rng(1)
    idx = mc.stationary_indices(100, 500, 10.0, rng, n_paths=50)
    assert idx.shape == (50, 500)
    assert idx.min() >= 0 and idx.max() < 100
    # Mittlere Blocklänge ~10: Anteil "Fortsetzung" (idx[t]=idx[t-1]+1 mod n) ~0.9
    cont = ((idx[:, 1:] - idx[:, :-1]) % 100 == 1).mean()
    assert 0.87 < cont < 0.93


def test_block_one_is_iid_and_matches_p5_script_logic():
    rng = np.random.default_rng(2)
    idx = mc.stationary_indices(1000, 5000, 1.0, rng)
    cont = ((idx[:, 1:] - idx[:, :-1]) % 1000 == 1).mean()
    assert cont < 0.01


def test_path_max_drawdown_hand():
    p = np.array([[0.1, -0.5, 0.2], [-0.2, 0.0, 0.0]])
    mdd = mc.path_max_drawdowns(p)
    assert mdd[0] == pytest.approx(0.5)
    assert mdd[1] == pytest.approx(0.2)  # Startwert 1.0 zählt als Hoch


def test_longest_underwater():
    p = np.array([[-0.1, 0.05, 0.0, 0.2, -0.01]])
    assert mc.path_longest_underwater(p)[0] == 3


def test_analyse_returns_constant_positive_has_no_risk():
    r = pd.Series([0.001] * 500)
    out = mc.analyse_returns(r, horizon=252, n_paths=200, seed=0)
    assert out["maxdd_p99"] == 0.0
    assert out["prob_ruin"] == 0.0
    assert out["terminal_p50"] == pytest.approx(1.001 ** 252)


def test_analyse_returns_reproducible_and_ordered():
    rng = np.random.default_rng(3)
    r = pd.Series(rng.normal(0.0003, 0.012, 3000))
    a = mc.analyse_returns(r, horizon=1260, n_paths=500, seed=7)
    b = mc.analyse_returns(r, horizon=1260, n_paths=500, seed=7)
    assert a == b
    assert a["maxdd_p50"] <= a["maxdd_p95"] <= a["maxdd_p99"]
    assert a["prob_dd_over_20"] >= a["prob_dd_over_30"]


def test_ruin_analytic_textbook():
    # a=b=1: (q/p)^U, U = 0.5/0.1 = 5
    got = mc.risk_of_ruin(0.6, 1.0, 1.0, 0.1, ruin_threshold=0.5, method="analytic")
    assert got == pytest.approx((0.4 / 0.6) ** 5, rel=1e-6)
    assert mc.risk_of_ruin(0.4, 1.0, 1.0, 0.1, method="analytic") == 1.0


def test_ruin_simulation_bounds():
    assert mc.risk_of_ruin(1.0, 1.0, 1.0, 0.02, seed=0) == 0.0
    assert mc.risk_of_ruin(0.0, 1.0, 1.0, 0.2, n_trades=50, seed=0) == 1.0
    # Simulation (multiplikativ, endlich) <= Lundberg (additiv, unendlich)
    sim = mc.risk_of_ruin(0.55, 1.0, 1.0, 0.05, n_trades=300, n_paths=4000, seed=1)
    ana = mc.risk_of_ruin(0.55, 1.0, 1.0, 0.05, method="analytic")
    assert sim <= ana + 0.02


def test_simulate_equity_r_clips_at_zero():
    eq = mc.simulate_equity_r(np.array([[-30.0, 5.0]]), 0.05)
    assert eq[0, 1] == 0.0 and eq[0, 2] == 0.0
