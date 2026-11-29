"""Tests fuer scripts/check_basket_dsr_pbo.py: nur synthetische Daten, kein Netz."""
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
import check_basket_dsr_pbo as ck  # noqa: E402
from qlab import trials  # noqa: E402
from qlab.stats import deflated_sharpe, expected_max_sr  # noqa: E402


def _no_rf(idx):
    return pd.Series(0.0, index=idx)


def _make_results(d: Path, end: str = "2022-12-30", n: int = 400) -> Path:
    idx = pd.bdate_range(end=end, periods=n)
    rng = np.random.default_rng(3)
    for fname in sorted({s[1] for s in bt.SPECS}):
        cols = sorted({c for s in bt.SPECS if s[1] == fname for c in s[2]})
        pd.DataFrame(rng.normal(0.0003, 0.01, (n, len(cols))), index=idx, columns=cols).rename_axis("date").to_csv(d / fname)
    rows = bt.compute_rows(d, rf_func=_no_rf)
    bt.write_rows(rows, d / "trials_backfill.csv")
    for i in range(5):
        trials.record_trial("run_all", "s", f"v{i}", 0.01 * i, 100, "x", path=d / "trials_ledger.csv", now="2026-01-01T00:00:00Z")
    pd.DataFrame({"hypothesis": ["H1", "H2"], "count": [3, 0], "reason": ["a", "b"], "source": ["s", "s"]}).to_csv(d / "trials_manual.csv", index=False)
    return d


def test_classify_thresholds():
    assert ck.classify_dsr(0.95) == "bestanden" and ck.classify_dsr(0.9499) == "grenzwertig"
    assert ck.classify_dsr(0.90) == "grenzwertig" and ck.classify_dsr(0.8999) == "nicht bestanden"
    assert ck.classify_pbo(0.2) == "gering" and ck.classify_pbo(0.2001) == "maessig"
    assert ck.classify_pbo(0.5) == "maessig" and ck.classify_pbo(0.5001).startswith("Ueberanpassung")


def test_counts_and_variances(tmp_path):
    d = _make_results(tmp_path)
    c = ck.counts(d / "trials_ledger.csv", d / "trials_backfill.csv", d / "trials_manual.csv")
    assert (c["n_ledger"], c["n_backfill"], c["n_manual"], c["n_main"]) == (5, 20, 3, 28)
    bf = trials.load_trials(d / "trials_backfill.csv")["sharpe"]
    assert c["var_b"] == pytest.approx(bf.var(ddof=1))
    assert c["var_a"] == pytest.approx(pd.concat([pd.Series([0, .01, .02, .03, .04]), bf]).var(ddof=1))


def test_dsr_known_value():
    rng = np.random.default_rng(0)
    r = pd.Series(rng.normal(0.001, 0.01, 2000), index=pd.bdate_range("2010-01-01", periods=2000))
    c = dict(n_main=100, var_a=1e-4, var_b=4e-5)
    rows = ck.dsr_rows(r, None, c)
    assert len(rows) == 12  # 6 n-Laeufe x 2 Varianzen
    hn = [x for x in rows if x["lauf"] == "Haupt-n" and x["varianz"].startswith("b")][0]
    assert hn["wert"] == pytest.approx(deflated_sharpe(r, 100, 4e-5)["dsr"])
    assert hn["sr0_annual"] == pytest.approx(expected_max_sr(100, 4e-5) * np.sqrt(252))
    assert [x["n_versuche"] for x in rows if x["varianz"].startswith("a")] == [100, 137, 170, 190, 250, 120]
    # groessere Versuchszahl -> niedrigerer DSR
    a = [x["wert"] for x in rows if x["varianz"].startswith("a")]
    assert a[1] > a[2] > a[3] > a[4]


def test_pbo_pure_noise_is_not_low_and_trending_winner_is(tmp_path):
    rng = np.random.default_rng(5)
    idx = pd.bdate_range("2000-01-03", periods=1600)
    noise = pd.DataFrame(rng.normal(0, 0.01, (1600, 12)), index=idx, columns=[f"H1:c{i}" for i in range(12)])
    rows = ck.pbo_rows(noise)
    assert [r["n_versuche"] for r in rows] == [12, 12, 12]
    assert 0.3 < rows[0]["wert"] < 0.7
    strong = noise.copy()
    strong["H1:c0"] += 0.01   # klar beste Variante in jeder Scheibe
    assert ck.pbo_rows(strong)[0]["wert"] < 0.1


def test_pbo_run2_excludes_phi_and_tranche():
    idx = pd.bdate_range("2000-01-03", periods=1600)
    rng = np.random.default_rng(6)
    cols = ["H11:a", "H11:b", "H11:c", "H16:phi00", "H16:phi01", "H16:tranche21", "H20:tranche4"]
    df = pd.DataFrame(rng.normal(0, 0.01, (1600, 7)), index=idx, columns=cols)
    rows = ck.pbo_rows(df)
    assert [r["n_versuche"] for r in rows] == [7, 3, 7]




def test_full_run_writes_outputs(tmp_path):
    d = _make_results(tmp_path)
    res = ck.run(d, rf_func=_no_rf, out_csv=tmp_path / "o.csv", out_md=tmp_path / "o.md")
    out = pd.read_csv(tmp_path / "o.csv")
    assert set(out["art"]) == {"DSR", "PBO"} and len(out) == 15
    md = (tmp_path / "o.md").read_text(encoding="utf-8")
    assert "keine Anlageberatung" in md.lower() or "Keine Anlageberatung" in md
    assert res["counts"]["n_main"] == 28


def test_run_aborts_on_holdout_date(tmp_path):
    d = _make_results(tmp_path)
    idx = pd.bdate_range("2022-12-20", periods=10)
    df = pd.read_csv(d / "H11_basket_returns.csv", index_col=0, parse_dates=True)
    bad = pd.concat([df, pd.DataFrame(0.0, index=pd.DatetimeIndex(["2023-01-03"]), columns=df.columns)])
    bad.rename_axis("date").to_csv(d / "H11_basket_returns.csv")
    with pytest.raises(SystemExit):
        ck.run(d, rf_func=_no_rf, out_csv=tmp_path / "o.csv", out_md=tmp_path / "o.md")
    assert not (tmp_path / "o.csv").exists()
