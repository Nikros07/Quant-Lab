import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_p5_dd_perzentile as p5  # noqa: E402


def test_indices_bereich_laenge_und_start():
    idx = p5.stationary_indices(100, 250, 21, np.random.default_rng(1))
    assert len(idx) == 250 and idx.min() >= 0 and idx.max() < 100


def test_indices_blocklaenge_eins_ist_iid_und_grosse_laenge_laeuft_durch():
    idx = p5.stationary_indices(50, 40, 1e12, np.random.default_rng(3))
    assert np.array_equal(np.diff(idx) % 50, np.ones(39))  # ein Block, zyklisch
    idx1 = p5.stationary_indices(50, 40, 1, np.random.default_rng(3))
    assert len(idx1) == 40


def test_indices_zyklisch_ueber_rand():
    idx = p5.stationary_indices(5, 30, 1e12, np.random.default_rng(0))
    assert set(idx) == set(range(5))


def test_indices_fehler():
    with pytest.raises(ValueError):
        p5.stationary_indices(10, 10, 0.5, np.random.default_rng(0))
    with pytest.raises(ValueError):
        p5.stationary_indices(0, 10, 5, np.random.default_rng(0))


def test_maxdd_formel():
    # nav 1.1, 0.55, 0.66 -> Maximum 1.1, Tief 0.55 -> -50 %
    assert p5.max_drawdown(np.array([0.1, -0.5, 0.2])) == pytest.approx(-0.5)
    # erster Tag Verlust: nav startet bei 0.9 ohne Anfangswert 1 -> kein Drawdown
    assert p5.max_drawdown(np.array([-0.1, 0.0])) == pytest.approx(0.0)
    assert p5.max_drawdown(np.array([0.01, 0.01])) == pytest.approx(0.0)


def test_kennzahlen_perzentile_und_anteile():
    dd = -np.linspace(0.0, 0.5, 101)
    k = p5.kennzahlen(dd)
    assert k["p50"] == pytest.approx(25.0)
    assert k["p95"] == pytest.approx(47.5)
    assert k["anteil_unter_minus20"] == pytest.approx(np.mean(dd < -0.2))
    assert k["anteil_unter_minus30"] == pytest.approx(np.mean(dd < -0.3))
    assert np.mean(np.array([-0.2]) < -0.2) == 0  # strikt


def _df(n=300, bis="2022-12-30", seed=0):
    rng = np.random.default_rng(seed)
    d = pd.bdate_range(end=bis, periods=n)
    data = {"date": d}
    for v in p5.VARIANTEN:
        for s in p5.SERIEN:
            data[f"{v}_{s}"] = rng.normal(0.0003, 0.01, n)
    return pd.DataFrame(data)


def test_holdout_abbruch(tmp_path):
    df = _df(bis="2023-01-03")
    f = tmp_path / "x.csv"
    df.to_csv(f, index=False)
    with pytest.raises(SystemExit):
        p5.lade(f)


def test_lade_ok_und_bereinigung(tmp_path):
    df = _df()
    df.loc[[3, 7], "C_base1x"] = np.nan
    df.loc[[7, 9], "C_bh"] = np.nan
    f = tmp_path / "x.csv"
    df.to_csv(f, index=False)
    d = p5.lade(f)
    b, h, n, e = p5.variante_serien(d, "C")
    assert (n, e) == (297, 3) and len(b) == len(h) == 297
    assert p5.variante_serien(d, "B")[3] == 0


def test_rendite_minus_eins_bricht_ab():
    df = _df()
    df.loc[5, "B_bh"] = -1.0
    with pytest.raises(SystemExit):
        p5.variante_serien(df, "B")


def test_spaltenschema_und_reproduzierbar():
    df = _df()
    r1 = p5.rechne(df, n_pfade=20, varianten=("B",), blocklaengen=(21,))
    r2 = p5.rechne(df, n_pfade=20, varianten=("B",), blocklaengen=(21,))
    assert list(r1.columns) == p5.SPALTEN
    assert len(r1) == 4  # 2 Horizonte x 2 Serien
    pd.testing.assert_frame_equal(r1, r2)
    assert set(r1.horizont_tage) == {300, 2520}
    assert (r1.seed == 50).all() and (r1.n_pfade == 20).all()
    assert (r1.p95 >= r1.p50).all() and (r1.p99 >= r1.p95).all()


def test_seed_aendert_ergebnis_und_gepaart():
    base = np.random.default_rng(1).normal(0, 0.01, 200)
    a, _ = p5.bootstrap_maxdd(base, base, 21, 200, 10, 50)
    b, _ = p5.bootstrap_maxdd(base, base, 21, 200, 10, 51)
    assert not np.allclose(a, b)
    x, y = p5.bootstrap_maxdd(base, base, 21, 200, 10, 50)
    assert np.array_equal(x, y)  # gleicher Indexvektor bei gleicher Reihe
