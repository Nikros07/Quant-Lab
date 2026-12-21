"""Muenzwurf-Vergleichskonto: Zufalls-Einstiege mit den gleichen Stop/Ziel/Zeit-Regeln. Der Guide selbst bleibt unveraendert."""
import numpy as np
import pandas as pd
import pytest

from igpaper.engine import Params, coin_unit, run
from helpers import make_day


def _long_history(days=40, seed=5):
    rng = np.random.default_rng(seed)
    frames, price = [], 100.0
    for d in pd.bdate_range("2026-11-02", periods=days):
        path = price + np.cumsum(rng.normal(0, 0.12, 144))
        price = path[-1]
        frames.append(make_day(str(d.date()), path))
    return pd.concat(frames)


@pytest.fixture(scope="module")
def df():
    return _long_history()


def test_coin_unit_gleichverteilt_und_deterministisch():
    xs = np.array([coin_unit(7, 1_700_000_000 + 900 * i, 1) for i in range(20000)])
    assert xs.min() >= 0 and xs.max() < 1
    assert abs(xs.mean() - 0.5) < 0.01 and abs((xs < 0.04).mean() - 0.04) < 0.005
    assert coin_unit(7, 123, 1) == coin_unit(7, 123, 1)
    assert coin_unit(7, 123, 1) != coin_unit(8, 123, 1)


def test_guide_unveraendert_wenn_coin_aus(df):
    a, _ = run(df, Params(pv=100.0))
    b, _ = run(df, Params(pv=100.0, coin_prob=0.0, coin_seed=99))
    assert [(t["sig_time"], t["dir"], t["entry"], t["exit"]) for t in a] == \
           [(t["sig_time"], t["dir"], t["entry"], t["exit"]) for t in b]


def test_coin_handelt_zufaellig_aber_nach_den_regeln(df):
    p = Params(pv=100.0, coin_prob=0.04, coin_seed=1)
    tr, _ = run(df, p)
    assert len(tr) > 20
    assert all(t["kind"] == "Muenzwurf" for t in tr)
    dirs = [t["dir"] for t in tr]
    assert 0.25 < np.mean(np.array(dirs) == 1) < 0.75      # beide Richtungen
    for t in tr:
        if t["why"] in ("Stopp", "Ziel", "Zeit", "Schluss"):
            assert t["dist"] == pytest.approx(1.5 * t["atr"])
            assert t["tp"] == pytest.approx(t["entry"] + t["dir"] * 2.0 * t["dist"])
    # Tageslimit max_sig = 3 je Handelstag
    per_day = pd.Series([t["sig_time"].date() for t in tr if t["why"] != "Ausgefallen"]).value_counts()
    assert per_day.max() <= 3
    # Einstieg nie vor Ende der Opening Range (08:30 London = UTC im Winter) und nicht in den letzten 180 min der Session
    for t in tr:
        h = t["sig_time"].hour * 60 + t["sig_time"].minute
        assert 8 * 60 + 30 <= h <= 8 * 60 + 510 - 180


def test_coin_kausal_praefix_aendert_vergangenheit_nicht(df):
    p = Params(pv=100.0, coin_prob=0.04, coin_seed=3)
    full, _ = run(df, p)
    cut = df.index[len(df) * 2 // 3]
    part, _ = run(df[df.index < cut], p)
    done = [t for t in part if t["why"] in ("Stopp", "Ziel", "Zeit", "Schluss")
            and t["exit_time"] is not None and t["exit_time"] < cut - pd.Timedelta(minutes=30)]
    assert len(done) > 3
    key = lambda t: (t["sig_time"], t["dir"], t["entry"], t["exit"], t["why"])  # noqa: E731
    fk = {key(t) for t in full}
    assert all(key(t) in fk for t in done)


def test_zwei_seeds_geben_verschiedene_trades(df):
    a, _ = run(df, Params(pv=100.0, coin_prob=0.04, coin_seed=1))
    b, _ = run(df, Params(pv=100.0, coin_prob=0.04, coin_seed=2))
    assert [t["sig_time"] for t in a] != [t["sig_time"] for t in b]
