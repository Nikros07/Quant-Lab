import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_hfr1 as fr  # noqa: E402


def _spread(vals):
    return pd.Series(vals, index=pd.period_range("2000-01", periods=len(vals), freq="M"), dtype=float)


def test_alarm_hand_calc_with_one_month_lag():
    # Spread steigt ab Monat 13 stetig; Alarm am Ende von Monat M benutzt s bis M-1
    vals = [1.0] * 12 + [1.0, 1.5, 2.0, 2.5, 3.0, 3.5]
    s = _spread(vals)
    a = fr.alarm_by_month(s)
    m = s.index
    # Ende Monat 15 (Index 14): s(13)=1.5 (Idx13), s(10)=1.0 -> steigt; Mittel 12 (Idx2..13)=(11*1+1.5)/12 <1.5 -> Alarm
    assert bool(a.loc[m[14]]) is True
    # Ende Monat 13 (Index 12): s(Idx11)=1.0 nicht ueber Mittel -> kein Alarm
    assert bool(a.loc[m[12]]) is False
    # Nicht definiert in den ersten Monaten
    assert a.iloc[:12].isna().all()


def test_alarm_ignores_future_values():
    rng = np.random.default_rng(0)
    s = _spread(np.abs(rng.normal(1.0, 0.3, 120)))
    full = fr.alarm_by_month(s)
    cut = s.index[70]
    s2 = s.copy()
    s2.loc[s2.index > cut] *= 10
    alt = fr.alarm_by_month(s2)
    ok = full.index[(full.index <= cut)]
    assert ((full.loc[ok].fillna(-1)) == (alt.loc[ok].fillna(-1))).all()
    # Wert des Monats M selbst geht nicht ein: aendere nur M -> Alarm in M unveraendert
    s3 = s.copy()
    s3.loc[s.index[50]] += 5
    assert bool(fr.alarm_by_month(s3).loc[s.index[50]]) == bool(full.loc[s.index[50]])


def test_state_for_index_uses_last_obs_per_month():
    idx = pd.bdate_range("2020-01-01", "2020-04-30")
    alarm = pd.Series([True, False, True, False], index=pd.period_range("2020-01", periods=4, freq="M"))
    st = fr.state_for_index(alarm, idx)
    assert list(st.index) == [pd.Timestamp("2020-01-31"), pd.Timestamp("2020-02-28"), pd.Timestamp("2020-03-31"), pd.Timestamp("2020-04-30")]
    assert list(st.astype(int)) == [1, 0, 1, 0]
