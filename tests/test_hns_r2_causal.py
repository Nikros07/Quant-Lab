"""Kausalitaets- und Handrechnungstests fuer scripts/check_hns_r2.py (H-NS Runde 2)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_hns_r2 as r2  # noqa: E402


def _idx():
    return pd.bdate_range("2004-01-01", "2012-12-31")


def _series(seed, n):
    rng = np.random.default_rng(seed)
    return pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, n))), index=_idx())


def test_ns20_state_ignores_future():
    idx = _idx()
    dxy = _series(1, len(idx))
    cut = idx[900]
    full = r2.state_ns20(dxy, idx)
    short = r2.state_ns20(dxy.loc[:cut], idx[idx <= cut])
    both = full.dropna().index.intersection(short.dropna().index)
    assert len(both) > 20
    assert (full.loc[both] == short.loc[both]).all()
    # Zukunft veraendern aendert nichts bis cut
    dxy2 = dxy.copy()
    dxy2.loc[dxy2.index > cut] *= 3
    full2 = r2.state_ns20(dxy2, idx)
    early = both[both <= cut]
    assert (full.loc[early] == full2.loc[early]).all()


def test_ns17_state_ignores_future():
    idx = _idx()
    tip, ief = _series(2, len(idx)), _series(3, len(idx))
    cut = idx[1200]
    full = r2.state_ns17(tip, ief, idx)
    t2, i2 = tip.copy(), ief.copy()
    t2.loc[t2.index > cut] *= 0.5
    i2.loc[i2.index > cut] *= 2.0
    alt = r2.state_ns17(t2, i2, idx)
    early = full.dropna().index[full.dropna().index <= cut]
    assert len(early) > 20
    assert (full.loc[early] == alt.loc[early]).all()


def test_ns20_hand_value():
    # 12 Monatsend-Werte: 1..12; 13. Monat Wert 1 -> unter dem Mittel -> schwach (True); Wert 20 -> False
    idx = pd.bdate_range("2020-01-01", "2021-03-31")
    me = r2.month_end_series(pd.Series(0.0, index=idx), idx).index[:13]
    s = pd.Series(np.nan, index=idx)
    for i, d in enumerate(me[:12]):
        s.loc[d] = i + 1
    s.loc[me[12]] = 1.0
    s = s.ffill().bfill()
    st = r2.state_ns20(s, idx)
    assert bool(st.loc[me[12]]) is True
    s.loc[me[12]] = 20.0
    assert bool(r2.state_ns20(s.ffill(), idx).loc[me[12]]) is False


def test_preholiday_days_known_cases():
    idx = pd.bdate_range("2001-08-01", "2005-12-31")
    hol = [pd.Timestamp(x) for x in ("2001-09-03", "2001-09-11", "2001-09-12", "2001-09-13", "2001-09-14", "2001-11-22", "2001-12-25",
                                     "2002-01-01", "2002-01-21", "2003-12-25", "2004-06-11")]
    idx = idx.difference(pd.DatetimeIndex(hol))
    days = r2.preholiday_days(idx)
    assert pd.Timestamp("2001-08-31") in days            # vor Labor Day
    assert pd.Timestamp("2001-11-21") in days            # vor Thanksgiving
    assert pd.Timestamp("2001-12-24") in days
    assert pd.Timestamp("2001-09-10") not in days        # ungeplante Schliessung 9/11
    assert pd.Timestamp("2004-06-10") not in days        # Reagan-Trauertag, nicht vorab bekannt
    assert pd.Timestamp("2001-08-30") not in days        # normaler Tag


def test_event_returns_hand_calc():
    idx = pd.DatetimeIndex(["2024-05-23", "2024-05-24", "2024-05-28"])
    df = pd.DataFrame({"Open": [100.0, 100.0, 102.0], "Close": [101.0, 102.0, 105.0]}, index=idx)
    ev = r2.event_returns(df, pd.DatetimeIndex(["2024-05-24"]), cost=0.0005)
    assert abs(ev["gross"].iloc[0] - (105.0 / 100.0 - 1)) < 1e-12
    assert abs(ev["net"].iloc[0] - (0.05 - 0.001)) < 1e-12
    assert ev["p"].iloc[0] == pd.Timestamp("2024-05-28")


def test_shifted_state_keeps_share_and_runs():
    s = pd.Series([True, True, False, True, False, False, False, True], index=pd.date_range("2020-01-31", periods=8, freq="ME"))
    t = r2.shifted_state(s, 3)
    assert t.astype(int).sum() == s.astype(int).sum()
    assert (t.index == s.index).all()
