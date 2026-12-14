import math

import pytest

from qlab import multitest as mt


def test_bonferroni_threshold_and_nan():
    p = {"a": 0.01, "b": 0.02, "c": float("nan")}
    assert mt.bonferroni(p, 0.05) == {"a": True, "b": False, "c": False}
    assert mt.bonferroni({}) == {}


def test_holm_at_least_as_strong_as_bonferroni():
    p = {"a": 0.01, "b": 0.02, "c": 0.04}
    # Holm: 0.01<=0.05/3, 0.02<=0.05/2, 0.04<=0.05/1 -> alle; Bonferroni nur a
    assert mt.holm(p) == {"a": True, "b": True, "c": True}
    assert mt.bonferroni(p) == {"a": True, "b": False, "c": False}


def test_holm_stops_at_first_failure():
    p = {"a": 0.001, "b": 0.04, "c": 0.0011}
    # sortiert: a(0.001<=.0167) c(0.0011<=.025) b(0.04<=.05) -> alle
    assert all(mt.holm(p).values())
    p2 = {"a": 0.03, "b": 0.001}
    assert mt.holm(p2) == {"a": True, "b": True}
    p3 = {"a": 0.03, "b": 0.03}
    assert mt.holm(p3) == {"a": False, "b": False}


def test_bh_textbook_example():
    # Benjamini-Hochberg 1995-artig: m=5, q=0.05 -> Schwellen 0.01,0.02,0.03,0.04,0.05
    p = {"a": 0.005, "b": 0.011, "c": 0.02, "d": 0.045, "e": 0.9}
    # grösster i mit p_(i)<=q*i/m: i=3 (0.02<=0.03); d: 0.045>0.04
    assert mt.benjamini_hochberg(p) == {"a": True, "b": True, "c": True, "d": False, "e": False}


def test_adjusted_holm_monotone_and_capped():
    adj = mt.adjusted_pvalues_holm({"a": 0.01, "b": 0.04, "c": 0.5, "d": float("nan")})
    assert adj["a"] == pytest.approx(0.04)
    assert adj["b"] == pytest.approx(0.12)
    assert adj["c"] == pytest.approx(1.0)
    assert math.isnan(adj["d"])
    # Konsistenz: holm signifikant <=> adjustiert <= alpha
    p = {"x": 0.004, "y": 0.02, "z": 0.3}
    sig = mt.holm(p)
    adj = mt.adjusted_pvalues_holm(p)
    assert all(sig[k] == (adj[k] <= 0.05) for k in p)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        mt.holm({"a": 1.5})
    with pytest.raises(ValueError):
        mt.bonferroni({"a": 0.1}, alpha=0)
