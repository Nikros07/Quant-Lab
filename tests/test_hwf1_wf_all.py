"""Tests für scripts/check_hwf1_wf_all.py (H-WF1): Holdout-Sperre, Walk-forward-Auswertung, Korrektur, Einstufung."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_hwf1_wf_all as hwf  # noqa: E402


def _idx(n, start="2000-01-03"):
    return pd.bdate_range(start, periods=n)


def _series(n, mu, sd, seed, start="2000-01-03"):
    rng = np.random.default_rng(seed)
    return pd.Series(rng.normal(mu, sd, n), index=_idx(n, start))


def test_guard_holdout_blocks_2023():
    s = pd.Series([0.0, 0.01], index=pd.to_datetime(["2022-12-30", "2023-01-03"]))
    with pytest.raises(hwf.HoldoutError):
        hwf.guard_holdout(s)
    hwf.guard_holdout(s.iloc[:1])  # bis 2022 erlaubt


def test_evaluate_rejects_holdout_data():
    base = _series(1500, 0.0003, 0.01, 1, start="2017-01-02")  # reicht bis 2022-09 -> ok
    hwf.evaluate({"base": base}, base * 0, base * 0, n_boot=50, mc_paths=50)
    late = _series(1700, 0.0003, 0.01, 1, start="2017-01-02")   # reicht in 2023
    with pytest.raises(hwf.HoldoutError):
        hwf.evaluate({"base": late}, late * 0, late * 0, n_boot=50, mc_paths=50)


def test_evaluate_oos_only_test_windows_and_embargo():
    n = 2000
    base = _series(n, 0.0004, 0.01, 2)
    bench = _series(n, 0.0002, 0.012, 3)
    rf = pd.Series(0.0, index=base.index)
    ev = hwf.evaluate({"base": base}, bench, rf, n_boot=100, mc_paths=100)
    oos = ev["oos"]
    # Training (erste Hälfte) und Embargo liegen nie in der OOS-Reihe
    assert oos.index.min() >= base.index[int(n * hwf.TRAIN_RATIO) + hwf.EMBARGO]
    assert len(oos) == n - int(n * hwf.TRAIN_RATIO) - hwf.N_FOLDS * hwf.EMBARGO
    pd.testing.assert_series_equal(oos, base.loc[oos.index], check_names=False)
    r = ev["row"]
    assert r["n_variants"] == 1 and 0 <= r["p_sharpe"] <= 1 and 0 <= r["p_alpha"] <= 1
    assert r["ulcer"] > 0 and r["cdar5"] >= r["ulcer"] * 0.5


def test_evaluate_picks_training_best_variant():
    n = 2000
    good = _series(n, 0.001, 0.01, 4)
    bad = _series(n, -0.001, 0.01, 5)
    ev = hwf.evaluate({"base": bad, "v1": good}, bad * 0, bad * 0, n_boot=50, mc_paths=50)
    assert set(ev["folds"]["selected"]) == {"v1"}
    assert ev["row"]["median_test_rank"] == 1.0


def test_evaluate_deterministic():
    base = _series(1500, 0.0003, 0.01, 6)
    bench = _series(1500, 0.0002, 0.01, 7)
    a = hwf.evaluate({"base": base}, bench, bench * 0, n_boot=200, mc_paths=200)["row"]
    b = hwf.evaluate({"base": base}, bench, bench * 0, n_boot=200, mc_paths=200)["row"]
    assert a["p_sharpe"] == b["p_sharpe"] and a["mc_maxdd_p95"] == b["mc_maxdd_p95"]


def test_built_in_edge_is_found_and_noise_is_not():
    """Selbsttest: eingebauter Vorteil wird Holm-signifikant, reine Rauschstrategien nicht."""
    n = 5000
    bench = _series(n, 0.0002, 0.01, 10)
    rf = pd.Series(0.0, index=bench.index)
    rows = {}
    edge = bench * 0.5 + _series(n, 0.0008, 0.004, 11)   # klar positives Alpha, halbes Beta
    rows["edge"] = hwf.evaluate({"base": edge}, bench, rf, n_boot=400, mc_paths=100)["row"]
    for k in range(6):
        noise = bench * 0.5 + _series(n, 0.0, 0.004, 20 + k)
        rows[f"noise{k}"] = hwf.evaluate({"base": noise}, bench, rf, n_boot=400, mc_paths=100)["row"]
    df = hwf.add_corrections(pd.DataFrame.from_dict(rows, orient="index"))
    assert bool(df.loc["edge", "p_alpha_holm_sig"]) and bool(df.loc["edge", "p_sharpe_holm_sig"])
    assert not df.drop(index="edge")["p_alpha_holm_sig"].any()


def _row(**kw):
    base = dict(p_sharpe_holm_sig=False, p_alpha_holm_sig=False, sharpe=0.5, bench_sharpe=0.5, dsr=0.5,
                ulcer=0.10, bench_ulcer=0.10, cagr=0.05, mc_maxdd_p95=0.30)
    base.update(kw)
    return base


def test_classify_rules():
    assert hwf.classify(_row()) == "kein Vorteil"
    assert hwf.classify(_row(p_sharpe_holm_sig=True, p_alpha_holm_sig=True, sharpe=0.9, dsr=0.96)) == "Edge-Kandidat"
    # DSR zu klein -> kein Edge
    assert hwf.classify(_row(p_sharpe_holm_sig=True, p_alpha_holm_sig=True, sharpe=0.9, dsr=0.90)) == "kein Vorteil"
    # nur eine Familie signifikant -> kein Edge
    assert hwf.classify(_row(p_sharpe_holm_sig=True, sharpe=0.9, dsr=0.99)) == "kein Vorteil"
    safe = _row(ulcer=0.04, sharpe=0.45, mc_maxdd_p95=0.20)
    assert hwf.classify(safe) == "Sicherer Halter"
    assert hwf.classify({**safe, "ulcer": 0.051}) == "kein Vorteil"          # Ulcer > 0,5 × Bench
    assert hwf.classify({**safe, "sharpe": 0.39}) == "kein Vorteil"          # Sharpe mehr als 0,10 unter Bench
    assert hwf.classify({**safe, "mc_maxdd_p95": 0.25}) == "kein Vorteil"    # p95 nicht unter 25 %
    assert hwf.classify({**safe, "cagr": -0.01}) == "kein Vorteil"
    assert hwf.classify({**safe, "ulcer": float("nan")}) == "kein Vorteil"


def test_monthly_alpha_fixes_month_end_grid():
    """Monatsrendite nur am Monatsende auf Tagesraster: Tages-Beta ~0, Monats-Beta ~1."""
    idx = _idx(2520)
    bench = _series(2520, 0.0003, 0.01, 30)
    m = (1 + bench).groupby(idx.to_period("M")).prod() - 1
    grid = pd.Series(0.0, index=idx)
    last = bench.groupby(idx.to_period("M")).apply(lambda s: s.index.max())
    grid.loc[last.values] = m.values
    rf = pd.Series(0.0, index=idx)
    from qlab import stats
    assert abs(stats.alpha_tstat(grid, bench, rf=rf)["beta"]) < 0.3
    out = hwf.monthly_alpha(grid, bench, rf)
    assert abs(out["beta_monthly"] - 1.0) < 1e-6
    assert abs(out["alpha_ann_monthly"]) < 1e-9
