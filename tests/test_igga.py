"""Tests für qlab/igga.py (H-GA1): Kostenrechnung, Holdout-Sperre, Raster, Kausalität der 1h-Trades."""
import math

import numpy as np
import pandas as pd
import pytest

from qlab import igga
from qlab.genetic import run_ga


def _bars(days=70, seed=3, start="2025-01-01"):
    rng = np.random.default_rng(seed)
    idx = pd.date_range(start, periods=days * 24, freq="1h", tz="UTC")
    idx = idx[idx.day_of_week < 5]
    c = 100 + np.cumsum(rng.normal(0.01, 0.25, len(idx)))
    o = np.concatenate([[c[0]], c[:-1]])
    h = np.maximum(o, c) + rng.random(len(idx)) * 0.1
    l = np.minimum(o, c) - rng.random(len(idx)) * 0.1
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": 100.0}, index=idx)


CFG = {"symbols": {"XAUUSD": {"pv": 100, "spread": 0.35}}}


def test_net_r_handrechnung():
    # Long, Stop-Abstand 10, Spread 1, pv 1, Gebühr 5: Lots = 50/((10+1)*1+5) = 3.125
    tr = pd.DataFrame({"dir": [1], "entry": [100.0], "exit": [120.0], "dist": [10.0], "pv": [1.0], "spread": [1.0]})
    lots = 50 / (11 + 5)
    pnl = lots * ((20 - 1) * 1 - 5)
    assert igga.net_r(tr).iloc[0] == pytest.approx(pnl / 50)
    # Stopp getroffen (-dist): Verlust = Risiko minus ein bisschen mehr? exakt: lots*(-10-1-5)
    tr2 = tr.assign(exit=90.0)
    assert igga.net_r(tr2).iloc[0] == pytest.approx(-1.0)  # Stop-Verlust inkl. Spread und Gebühr = genau das Risiko
    # doppelter Spread kostet mehr
    assert igga.net_r(tr, spread_mult=2.0).iloc[0] < igga.net_r(tr).iloc[0]


def test_short_vorzeichen():
    tr = pd.DataFrame({"dir": [-1], "entry": [100.0], "exit": [90.0], "dist": [10.0], "pv": [1.0], "spread": [0.0]})
    assert igga.net_r(tr, comm_lot=0.0).iloc[0] == pytest.approx(1.0)


def test_holdout_gesperrt():
    tr = pd.DataFrame({"entry_time": pd.to_datetime(["2026-09-01"], utc=True)})
    with pytest.raises(igga.HoldoutError):
        igga.window(tr, pd.Timestamp("2026-01-01", tz="UTC"), pd.Timestamp("2026-10-01", tz="UTC"))
    assert len(igga.window(tr, pd.Timestamp("2026-01-01", tz="UTC"), pd.Timestamp("2026-10-01", tz="UTC"),
                           allow_holdout=True)) == 1


def test_folds_enden_vor_holdout_und_testfenster_ueberlappen_training_nicht():
    for trs, tre, tes, tee in igga.folds():
        assert tre <= tes and tee <= igga.HOLDOUT_START


def test_raster_schluessel_rundreise_und_nachbarn():
    k = igga.genome_key(igga.GENOME_A)
    assert igga.genome_from_key(k) == igga.GENOME_A
    nb = igga.neighbors(k)
    assert all(sum(a != b for a, b in zip(k, n)) == 1 for n in nb)
    assert len(set(nb)) == len(nb)


def test_fitness_zu_wenige_trades_ungueltig():
    tr = pd.DataFrame({"dir": [1] * 10, "entry": [100.0] * 10, "exit": [101.0] * 10, "dist": [1.0] * 10,
                       "pv": [1.0] * 10, "spread": [0.0] * 10})
    assert igga.fitness_from(tr, min_trades=120) == -math.inf


def test_kausalitaet_praefix_aendert_vergangene_trades_nicht():
    full = _bars(days=90)
    cut = full.index[len(full) // 2]
    short = full[full.index < cut]
    cfg = CFG
    a = igga.trades_raw({"XAUUSD": full}, igga.GENOME_A, cfg)
    b = igga.trades_raw({"XAUUSD": short}, igga.GENOME_A, cfg)
    # Alles, was in der kurzen Reihe vollständig abgeschlossen ist (Ausstieg vor dem Schnitt - 1 Stunde), steht gleich in der langen
    bb = b[b["exit_time"] < cut - pd.Timedelta(hours=1)].reset_index(drop=True)
    aa = a[a["exit_time"] < cut - pd.Timedelta(hours=1)].reset_index(drop=True)
    assert len(bb) > 0
    pd.testing.assert_frame_equal(aa[["entry_time", "dir", "entry", "exit", "dist"]],
                                  bb[["entry_time", "dir", "entry", "exit", "dist"]])


def test_cache_und_ga_laufen(tmp_path):
    bars = {"XAUUSD": _bars(days=120)}
    cache = igga.GenomeCache(tmp_path, bars, CFG)
    key = igga.genome_key(igga.GENOME_A)
    t1 = cache.get(key)
    cache2 = igga.GenomeCache(tmp_path, bars, CFG)
    pd.testing.assert_frame_equal(t1, cache2.get(key))  # von der Platte gelesen
    fit = igga.make_fitness(cache, pd.Timestamp("2025-01-06", tz="UTC"), pd.Timestamp("2025-04-01", tz="UTC"), min_trades=1)
    small = {k: v[:2] for k, v in igga.GRID.items()}
    res = run_ga(small, fit, pop=6, gens=2, seed=1)
    assert len(res.history) >= 6
    assert cache.n_genomes() >= 6
