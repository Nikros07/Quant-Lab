import math

import numpy as np
import pandas as pd
import pytest

from igpaper.engine import Params, aggregate, run, size_info
from helpers import breakout_day, make_day, trend_history


def params(**kw):
    return Params(pv=100.0, comm_lot=5.0, **kw)


@pytest.fixture(scope="module")
def hist():
    return trend_history()


def test_size_info_matches_pine_formula():
    # Risiko 50, Stop 10,65, Geldwert 100/Lot, Gebuehr 5 -> 50 / (10,65*100 + 5) = 0,0467 -> 0,04 Lot
    q, why = size_info(10.65, 50.0, params())
    assert (q, why) == (0.04, "ok")
    assert size_info(10.65, 0.0, params()) == (0.0, "Budget leer")
    assert size_info(5000.0, 50.0, params())[1] == "Stop zu weit"
    assert size_info(1.0, 50.0, Params(pv=0.0)) == (0.0, "Geldwert fehlt")


def test_flat_market_means_no_trade():
    flat = pd.concat([make_day(str(d.date()), np.full(144, 100.0)) for d in pd.bdate_range("2026-11-23", periods=6)])
    trades, last = run(flat, params())
    assert trades == []


def test_breakout_long_entry_next_open_stop_and_target(hist):
    df = pd.concat([hist, breakout_day(hist)])
    trades, last = run(df, params())
    day = [t for t in trades if t["sig_time"] >= pd.Timestamp("2026-12-02", tz="UTC")]
    assert day, "Ausbruch am letzten Tag muss ein Signal geben"
    t = day[0]
    assert t["dir"] == 1 and t["kind"] == "Ausbruch"
    bars = aggregate(df, 15)
    # Einstieg = Eroeffnung der Kerze nach dem Signal
    assert t["entry_time"] == t["sig_time"]
    assert t["entry"] == pytest.approx(bars.loc[t["entry_time"], "open"])
    assert t["dist"] == pytest.approx(1.5 * t["atr"])
    assert t["sl"] == pytest.approx(t["entry"] - t["dist"])
    assert t["tp"] == pytest.approx(t["entry"] + 2.0 * t["dist"])
    assert t["why"] in ("Ziel", "Zeit", "Stopp", "offen")
    # Nach dem Signal erst nach Opening Range (08:30) und mit mindestens 180 min bis Schluss
    assert t["sig_time"] >= pd.Timestamp("2026-12-02 08:30", tz="UTC")
    assert t["sig_time"] <= pd.Timestamp("2026-12-02 13:30", tz="UTC")


def test_one_signal_per_situation_and_daily_limits(hist):
    df = pd.concat([hist, breakout_day(hist)])
    trades, _ = run(df, params())
    day = [t for t in trades if t["sig_time"] >= pd.Timestamp("2026-12-02", tz="UTC") and t["why"] != "Ausgefallen"]
    assert len(day) <= 3  # max_sig
    # nie zwei Trades gleichzeitig
    spans = sorted((t["entry_time"], t["exit_time"] or pd.Timestamp.max.tz_localize("UTC")) for t in day)
    for a, b in zip(spans, spans[1:]):
        assert a[1] <= b[0]


def test_prefix_does_not_change_past(hist):
    """Kausalitaet: mit weniger Daten (Praefix) bleiben fruehere Signale und Einstiege identisch."""
    df = pd.concat([hist, breakout_day(hist)])
    full, _ = run(df, params())
    cut = pd.Timestamp("2026-12-02 12:00", tz="UTC")
    part, _ = run(df[df.index < cut], params())
    key = lambda t: (t["sig_time"], t["dir"], t["kind"], round(t["entry"], 6) if t["entry"] == t["entry"] else None)
    done_full = {key(t) for t in full if t["sig_time"] < cut - pd.Timedelta(minutes=15)}
    done_part = {key(t) for t in part if t["sig_time"] < cut - pd.Timedelta(minutes=15)}
    assert done_full == done_part and done_full


def test_incomplete_candle_is_never_used(hist):
    df = pd.concat([hist, breakout_day(hist)])
    cut = pd.Timestamp("2026-12-02 09:20", tz="UTC")     # mitten in der Kerze 09:15-09:30
    _, last = run(df[df.index < cut], params())
    assert last["bar_close"] <= cut


def test_no_signal_outside_session_hours(hist):
    df = pd.concat([hist, breakout_day(hist)])
    trades, _ = run(df, params())
    for t in trades:
        h = t["sig_time"].hour + t["sig_time"].minute / 60
        assert 8.5 <= h <= 16.5


def test_lite_and_full_agree_on_signal_time(hist):
    df = pd.concat([hist, breakout_day(hist)])
    full, _ = run(df, params().for_variant("full"))
    lite, _ = run(df, params().for_variant("lite"))
    assert [(t["sig_time"], t["dir"]) for t in full[:1]] == [(t["sig_time"], t["dir"]) for t in lite[:1]]


def test_variant_names_checked():
    with pytest.raises(ValueError):
        Params().for_variant("pro")
