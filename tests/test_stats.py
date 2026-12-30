import numpy as np
import pandas as pd
import pytest

from qlab import stats
from qlab.metrics import drawdown, summarize


def test_psr_monotone_and_half_at_reference():
    assert stats.psr(0.05, 0.05, 1000, 0.0, 3.0) == pytest.approx(0.5)
    assert stats.psr(0.08, 0.0, 1000, 0.0, 3.0) > stats.psr(0.03, 0.0, 1000, 0.0, 3.0)


def test_expected_max_sr_grows_with_trials():
    a = stats.expected_max_sr(10, 0.0001)
    b = stats.expected_max_sr(1000, 0.0001)
    assert 0 < a < b
    assert stats.expected_max_sr(1, 0.0001) == 0.0


def test_deflated_sharpe_penalises_many_trials():
    rng = np.random.default_rng(0)
    r = pd.Series(rng.normal(0.0006, 0.01, 2500), index=pd.bdate_range("2010", periods=2500))
    one = stats.deflated_sharpe(r, 1, 1e-4)
    many = stats.deflated_sharpe(r, 500, 1e-4)
    assert one["dsr"] == pytest.approx(one["psr_vs_zero"])
    assert many["dsr"] < one["dsr"]


def test_bootstrap_identical_series_is_not_significant():
    rng = np.random.default_rng(1)
    r = pd.Series(rng.normal(0.0003, 0.01, 2000), index=pd.bdate_range("2012", periods=2000))
    out = stats.bootstrap_sharpe_diff(r, r, n_boot=300)
    assert abs(out["sharpe_diff"]) < 1e-9
    assert out["p_value"] > 0.2


def test_bootstrap_detects_real_difference():
    rng = np.random.default_rng(2)
    idx = pd.bdate_range("2005", periods=3000)
    bench = pd.Series(rng.normal(0.0002, 0.01, 3000), index=idx)
    strat = bench + 0.0008 + rng.normal(0, 0.001, 3000)  # klar besser
    out = stats.bootstrap_sharpe_diff(strat, bench, n_boot=300)
    assert out["sharpe_diff"] > 0.5 and out["p_value"] < 0.05


def test_pbo_noise_is_near_half_and_skill_is_low():
    rng = np.random.default_rng(3)
    idx = pd.bdate_range("2000", periods=4000)
    noise = pd.DataFrame(rng.normal(0, 0.01, (4000, 30)), index=idx)
    p_noise = stats.pbo_cscv(noise)["pbo"]
    assert 0.25 < p_noise < 0.75
    skill = noise.copy()
    skill[0] = skill[0] + 0.001  # eine Variante hat dauerhaft Vorsprung
    assert stats.pbo_cscv(skill)["pbo"] < 0.1


def _bench_rf(n: int = 1500, seed: int = 4):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2010", periods=n)
    bench = pd.Series(rng.normal(0.0004, 0.01, n), index=idx)
    rf = pd.Series(rng.uniform(0.0, 0.0002, n), index=idx)
    return bench, rf, rng


def test_beta_matched_mix_recovers_half_benchmark_half_rf():
    bench, rf, _ = _bench_rf()
    ret = 0.5 * bench + 0.5 * rf                        # Überrendite = 0,5 · Überrendite der Benchmark
    mix = stats.beta_matched_mix(ret, bench, rf=rf)
    assert mix.attrs["beta"] == pytest.approx(0.5, abs=1e-12)
    assert mix.index.equals(ret.index)
    np.testing.assert_allclose(mix.to_numpy(), ret.to_numpy(), rtol=0, atol=1e-15)


def test_alpha_tstat_identical_series_has_no_alpha():
    bench, rf, _ = _bench_rf()
    out = stats.alpha_tstat(bench.copy(), bench, rf=rf)
    assert set(out) == {"alpha_ann", "beta", "t_nw", "lags", "n"}
    assert out["alpha_ann"] == pytest.approx(0.0, abs=1e-12)
    assert out["beta"] == pytest.approx(1.0, abs=1e-12)
    assert out["n"] == 1500 and out["lags"] == 7          # floor(4 * 15 ** (2/9)) = floor(7.30)


def test_alpha_tstat_finds_constant_daily_alpha():
    bench, rf, rng = _bench_rf()
    c = 0.0004
    ret = bench + c + pd.Series(rng.normal(0.0, 1e-4, len(bench)), index=bench.index)
    out = stats.alpha_tstat(ret, bench, rf=rf)
    # Standardfehler des Tages-Alphas etwa 1e-4 / sqrt(1500) = 2,6e-6, also t um 150 und Alpha auf 2 % genau
    assert out["alpha_ann"] == pytest.approx(c * 252, rel=0.02)
    assert out["beta"] == pytest.approx(1.0, abs=0.01)
    assert out["t_nw"] > 50
    assert stats.alpha_tstat(ret, bench)["alpha_ann"] == pytest.approx(c * 252, rel=0.02)   # ohne rf


def test_alpha_tstat_newey_west_widens_error_for_autocorrelated_residuals():
    bench, rf, rng = _bench_rf(3000, seed=6)
    e = np.zeros(3000)
    shocks = rng.normal(0.0, 0.002, 3000)
    for i in range(1, 3000):                            # AR(1) mit phi = 0,8: langfristige Varianz 9-mal so groß
        e[i] = 0.8 * e[i - 1] + shocks[i]
    ret = bench + 0.001 + pd.Series(e, index=bench.index)   # t mit 20 Lags um 5, ohne Lags um 16
    t0 = stats.alpha_tstat(ret, bench, rf=rf, lags=0)["t_nw"]
    t20 = stats.alpha_tstat(ret, bench, rf=rf, lags=20)["t_nw"]
    assert 0 < t20 < t0 / 2


def test_summarize_constant_growth():
    idx = pd.bdate_range("2015", periods=504)
    r = pd.Series(0.0004, index=idx)
    s = summarize(r)
    years = (idx[-1] - idx[0]).days / 365.25            # Annualisierung nach Kalenderjahren, nicht n/252
    assert s["cagr"] == pytest.approx((1.0004 ** len(idx)) ** (1 / years) - 1, rel=1e-6)
    assert s["max_dd"] == 0.0
    assert drawdown((1 + r).cumprod()).min() == 0.0


def test_summarize_annualisation_with_six_day_weeks():
    """Regression: alte French-Tagesdaten enthalten Samstage (~263 Zeilen/Jahr). CAGR darf nicht
    von der Zeilenzahl/252 abhängen, sondern von Kalenderjahren."""
    idx = pd.date_range("1930-01-01", periods=263 * 10, freq="D")
    idx = idx[idx.day_of_week < 6][: 313 * 3]            # Mo-Sa
    n = len(idx)
    years = (idx[-1] - idx[0]).days / 365.25
    daily = 1.10 ** (years / n) - 1                     # genau 10 % pro Kalenderjahr
    s = summarize(pd.Series(daily, index=idx))
    assert s["cagr"] == pytest.approx(0.10, abs=2e-3)
