"""Tests fuer scripts/backfill_trials.py: nur synthetische Daten, kein Netz."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import backfill_trials as bt  # noqa: E402
from qlab import trials  # noqa: E402


def _no_rf(idx):
    return pd.Series(0.0, index=idx)


def _make_results(tmp_path: Path, end: str = "2022-12-30") -> Path:
    idx = pd.bdate_range(end=end, periods=300)
    rng = np.random.default_rng(1)
    for fname in sorted({s[1] for s in bt.SPECS}):
        cols = sorted({c for s in bt.SPECS if s[1] == fname for c in s[2]})
        pd.DataFrame(rng.normal(0.0004, 0.01, (len(idx), len(cols))), index=idx, columns=cols).rename_axis("date").to_csv(tmp_path / fname)
    return tmp_path


def test_known_sharpe_value(tmp_path):
    idx = pd.bdate_range("2020-01-01", periods=4)
    r = pd.Series([0.01, -0.01, 0.02, 0.0], index=idx)
    rf = pd.Series(0.001, index=idx)
    s, n = bt.excess_sharpe(r, rf)
    ex = r - 0.001
    assert n == 4 and s == pytest.approx(ex.mean() / ex.std(ddof=1))


def test_rows_count_and_idempotent(tmp_path):
    res = _make_results(tmp_path)
    out = tmp_path / "bf.csv"
    rows = bt.compute_rows(res, rf_func=_no_rf)
    assert len(rows) == bt.N_BACKFILL == 20
    assert bt.write_rows(rows, out) == 20
    first = out.read_bytes()
    assert bt.write_rows(bt.compute_rows(res, rf_func=_no_rf), out) == 0
    assert out.read_bytes() == first
    assert list(trials.load_trials(out).columns) == trials.COLUMNS
    assert trials.n_trials(out) == 20


def test_group_is_median_of_21_phi_plus_tranche(tmp_path):
    res = _make_results(tmp_path)
    rows = {r["hypothesis"] + ":" + r["variant"]: r for r in bt.compute_rows(res, rf_func=_no_rf)}
    df = pd.read_csv(res / "H16_basket_returns.csv", index_col=0)
    expected = np.median([df[c].mean() / df[c].std(ddof=1) for c in bt.PHI])
    assert rows["H16:phi00-phi20 (Gruppe Median)"]["sharpe"] == pytest.approx(expected)


def test_holdout_date_aborts(tmp_path):
    res = _make_results(tmp_path, end="2023-01-02")
    with pytest.raises(SystemExit):
        bt.compute_rows(res, rf_func=_no_rf)


def test_last_day_before_holdout_ok(tmp_path):
    res = _make_results(tmp_path, end="2022-12-30")
    assert len(bt.compute_rows(res, rf_func=_no_rf)) == 20


def test_dry_run_writes_nothing(tmp_path, monkeypatch):
    rows = bt.compute_rows(_make_results(tmp_path), rf_func=_no_rf)
    out = tmp_path / "x.csv"
    monkeypatch.setattr(bt, "OUT", out)
    monkeypatch.setattr(bt, "compute_rows", lambda *a, **k: rows)
    assert bt.main(["--dry-run"]) == 0
    assert not out.exists()
    assert bt.main([]) == 0
    assert out.exists() and trials.n_trials(out) == 20
