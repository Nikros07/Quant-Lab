import numpy as np
import pandas as pd
import pytest

from qlab import igopt, igbt
from qlab.genetic import run_ga


def _bars(days=90, seed=4, start="2024-01-01", freq="5min"):
    rng = np.random.default_rng(seed)
    idx = pd.date_range(start, periods=days * 288, freq=freq, tz="UTC")
    idx = idx[idx.dayofweek < 5]
    c = 100 + np.cumsum(rng.normal(0.0, 0.06, len(idx)))
    o = np.concatenate([[c[0]], c[:-1]])
    h = np.maximum(o, c) + rng.random(len(idx)) * 0.03
    l = np.minimum(o, c) - rng.random(len(idx)) * 0.03
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": 100.0}, index=idx)


def test_guide_genom_ist_der_live_standard():
    from igpaper.engine import Params
    p = Params()
    o = igopt.overrides(igopt.GUIDE)
    for k in ("or_min", "atr_mult", "rr", "max_sig", "max_loss", "max_hold", "bo_fresh", "max_ext", "htf_len", "min_left", "atr_len"):
        assert o[k] == getattr(p, k), k
    assert o["tz"] == p.tz and o["sess_start_min"] == p.sess_start_min and o["sess_len"] == p.sess_len
    assert o["allow_bo"] and o["allow_pb"] and o["use_htf"] and o["use_dref"] and o["use_vwap"]


def test_schluessel_rundreise():
    g = dict(igopt.GUIDE, trigger="ausbruch", session="NewYork", use_vwap=False)
    assert igopt.genome(igopt.key(g)) == g


def test_holdout_gesperrt():
    ev = igopt.Evaluator({}, "/tmp/_igopt_t")
    with pytest.raises(igopt.HoldoutError):
        ev.trades(igopt.key(igopt.GUIDE), pd.Timestamp("2024-01-01", tz="UTC"), pd.Timestamp("2025-01-10", tz="UTC"))


def test_folds_test_nach_training_und_vor_holdout():
    for ts, te, vs, ve in igopt.folds():
        assert te <= vs and ve <= igopt.HOLDOUT_START and ts < te


def test_auswertung_sieht_das_testfenster_nicht(tmp_path):
    bars = {"XAUUSD": _bars(days=150)}
    # _bars liefert 1h; fuer den Test reichen sie als grobe Kerzen (Motor braucht >= 500 Kerzen)
    ev = igopt.Evaluator(bars, tmp_path)
    fold = (pd.Timestamp("2024-01-08", tz="UTC"), pd.Timestamp("2024-04-01", tz="UTC"),
            pd.Timestamp("2024-04-01", tz="UTC"), pd.Timestamp("2024-06-01", tz="UTC"))
    f = igopt.train_fitness_fn(ev, fold)
    a = f(igopt.GUIDE)
    assert np.isfinite(igopt.fitness(ev.trades(igopt.key(igopt.GUIDE), fold[0], fold[3]).pipe(lambda t: t[t['entry_time'] < fold[1]]), 1))
    # Testfenster verfaelschen: Kurse nach te zufaellig veraendern -> Trainingsfitness bleibt identisch
    bars2 = {"XAUUSD": bars["XAUUSD"].copy()}
    m = bars2["XAUUSD"].index >= pd.Timestamp("2024-04-01", tz="UTC")
    bars2["XAUUSD"].loc[m, ["open", "high", "low", "close"]] *= 1.7
    ev2 = igopt.Evaluator(bars2, tmp_path / "b")
    k = igopt.key(igopt.GUIDE)
    t1 = ev.trades(k, fold[0], fold[3]); t2 = ev2.trades(k, fold[0], fold[3])
    t1, t2 = t1[t1["entry_time"] < fold[1]].reset_index(drop=True), t2[t2["entry_time"] < fold[1]].reset_index(drop=True)
    assert len(t1) > 5
    pd.testing.assert_frame_equal(t1, t2)
    assert igopt.train_fitness_fn(ev2, fold)(igopt.GUIDE) == a


def test_ga_laeuft_klein(tmp_path):
    bars = {"XAUUSD": _bars(days=150)}
    ev = igopt.Evaluator(bars, tmp_path)
    fold = (pd.Timestamp("2024-01-08", tz="UTC"), pd.Timestamp("2024-04-01", tz="UTC"),
            pd.Timestamp("2024-04-01", tz="UTC"), pd.Timestamp("2024-06-01", tz="UTC"))
    f = igopt.train_fitness_fn(ev, fold)
    small = {k: v[:2] for k, v in igopt.GRID.items()}
    res = run_ga(small, lambda p: igopt.fitness(ev.trades(igopt.key(p), fold[0], fold[3]).pipe(lambda t: t[t["entry_time"] < fold[1]]), 1),
                 pop=6, gens=2, seed=1)
    assert len(res.history) >= 4
