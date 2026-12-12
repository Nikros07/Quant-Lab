"""H-FR1: Kreditspread-Alarm (Moody's Baa - Aaa, FRED) als Aktien-Risikopuffer 1927-09 bis 2022-12.
Regel und Kriterien VOR der Rechnung in docs/HYPOTHESEN.md (H-FR1, 2026-12-12). Holdout zu. Ergebnis: results/H-FR1.csv.
Wiederverwendet: Alarm-Gewichte, Mischrendite und Tests aus check_hnf.py / check_hns_vortest.py.
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_hns_vortest as base  # noqa: E402
import check_hnf as h  # noqa: E402
from qlab import stats, trials  # noqa: E402
from qlab.data import CACHE, french  # noqa: E402
from qlab.holdout import assert_before_holdout  # noqa: E402

IS_END = base.IS_END
SOURCE = "check_hfr1"
base.SOURCE = SOURCE
OUT = ROOT / "results" / "H-FR1.csv"
N_CTRL = 100
START = pd.Timestamp("1927-09-01")


def fred_monthly(series_id: str, max_age_days: float = 30.0) -> pd.Series:
    path = CACHE / f"fred_{series_id}.csv"
    import time
    if not (path.exists() and (time.time() - path.stat().st_mtime) / 86400 < max_age_days):
        r = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}", timeout=60)
        r.raise_for_status()
        path.write_text(r.text, encoding="utf-8")
    d = pd.read_csv(io.StringIO(path.read_text(encoding="utf-8")))
    d.columns = ["date", "v"]
    s = pd.to_numeric(d["v"], errors="coerce")
    s.index = pd.PeriodIndex(pd.to_datetime(d["date"]), freq="M")
    return s.dropna()


def alarm_by_month(spread: pd.Series) -> pd.Series:
    """Alarm am Ende von Monat M (Index = Periode M): s(M-1) - s(M-4) > 0 UND s(M-1) > Mittel s(M-12..M-1).
    Der Wert von Monat M gilt erst am Ende von M+1 als bekannt (nur s bis M-1 wird benutzt)."""
    s = spread.asfreq("M")
    known = s.shift(1)                                    # s(M-1) am Monatsende M
    rise = known - s.shift(4)
    mean12 = s.shift(1).rolling(12).mean()
    a = (rise > 0) & (known > mean12)
    return a.where(known.notna() & s.shift(4).notna() & mean12.notna())


def month_end_obs(index: pd.DatetimeIndex) -> pd.Series:
    """Letzter Beobachtungstag je Kalendermonat (Index = Periode)."""
    s = pd.Series(index, index=index)
    return s.groupby(index.to_period("M")).max()


def state_for_index(alarm: pd.Series, index: pd.DatetimeIndex) -> pd.Series:
    me = month_end_obs(index)
    a = alarm.reindex(me.index).dropna().astype(bool)
    return pd.Series(a.to_numpy(), index=pd.DatetimeIndex(me.loc[a.index].to_numpy()))


def main() -> None:
    ff = french("F-F_Research_Data_Factors_daily")
    rf_all = ff["RF"].loc[:IS_END]
    base._RF_ALL = rf_all
    eq_all = (ff["Mkt-RF"] + ff["RF"]).loc[:IS_END]
    assert_before_holdout(eq_all, "French-Markt")
    spread = fred_monthly("BAA") - fred_monthly("AAA")
    alarm = alarm_by_month(spread)
    state = state_for_index(alarm, eq_all.index)
    w = h.weights_from_alarm(state, eq_all.index)
    ret = h.mix_return(w, eq_all, rf_all).loc[START:]
    bh = eq_all.loc[ret.index[0]:]
    half = h.mix_return(pd.Series(0.5, index=eq_all.index), eq_all, rf_all).loc[ret.index[0]:]
    idea = base.Idea("H-FR1", dd_idea=True)
    base.trial("H-FR1", "kreditspread_alarm", "baa_aaa_1927", ret)
    vals = state.to_numpy(bool)
    st_sig = state.loc[state.index >= START]
    ctrl, ctrl_dd = [], []
    for k in np.linspace(3, len(vals) - 3, N_CTRL).astype(int):
        cs = pd.Series(np.roll(vals, int(k)), index=state.index)
        cr = h.mix_return(h.weights_from_alarm(cs, eq_all.index), eq_all, rf_all).loc[ret.index[0]:]
        ctrl.append(cr)
        ctrl_dd.append(base.maxdd(cr))
    row = base.evaluate(idea, "Alarm 50% Aktien/50% Cash", ret, w.reindex(ret.index), int((w.diff().abs() > 0).sum()),
                        {"bh_aktien": bh}, ctrl)
    row["frac_ctrl_dd_shallower"] = float((np.array(ctrl_dd) < base.maxdd(ret)).mean())
    row["alarm_anteil_monate"] = float(st_sig.mean())
    row["n_alarm_episoden"] = int((st_sig.astype(int).diff().fillna(st_sig.astype(int)) == 1).sum())
    row["sharpe_half"], row["cagr_half"], row["maxdd_half"] = base.sharpe_ann(half, rf_all.reindex(half.index)), base.cagr(half), base.maxdd(half)
    row["alpha_t_vs_bh"] = stats.alpha_tstat(ret, bh, rf_all.reindex(ret.index))["t_nw"]
    # beschreibend: ab 1963 (gleicher Zeitraum wie H-NF1)
    r63, b63 = ret.loc["1963-07-01":], bh.loc["1963-07-01":]
    row["sharpe_ab1963"], row["sharpe_bh_ab1963"] = base.sharpe_ann(r63, rf_all.reindex(r63.index)), base.sharpe_ann(b63, rf_all.reindex(b63.index))
    row["maxdd_ab1963"], row["maxdd_bh_ab1963"] = base.maxdd(r63), base.maxdd(b63)
    row["ret"] = ret
    idea.add_line("Aktien Buy&Hold", bh, None, np.nan)
    idea.add_line("50/50 dauerhaft", half, None, np.nan)
    rows = idea.rows + [row]
    base.finalize([r for r in rows if "ret" in r])
    for r in rows:
        if r.get("urteil") is not None:
            r["c2_alt"] = bool(r["c2"] or r["frac_ctrl_dd_shallower"] >= 0.90)
            full = r["c1"] and r["c2_alt"] and r["c3"] and r["c4"] and r["c5"]
            obs = r["c1"] and r["c3"]
            r["urteil"] = "bestanden" if full else "beobachten" if obs else "verworfen"
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False)
    cols = ["idee", "zeile", "start", "cagr", "sharpe", "maxdd", "p_boot", "frac_ctrl_beaten", "dsr", "c1", "c2", "c3", "c4", "c5", "urteil"]
    with pd.option_context("display.width", 250, "display.max_columns", 60, "display.float_format", "{:.3f}".format):
        print(df[cols].to_string(index=False))
        print(df[df["urteil"].notna()].T.to_string())
    print("Register:", trials.n_trials(), "Versuche")


if __name__ == "__main__":
    main()
