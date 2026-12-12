"""H-NF1 (Zinskurven-Alarm, lange Historie) und H-NF2 (Faktor-Momentum). Regeln VOR der Rechnung in docs/HYPOTHESEN.md,
Block "H-NF" (2026-12-12). Daten bis 2022-12-31, Holdout zu. Ergebnis: results/H-NF.csv; Versuche -> results/trials_ledger.csv.

Alles auf Tagesbasis (Ken French taeglich), Signal am Monatsende, Wirkung ab der Rendite des uebernaechsten Handelstags (konservativ).
Kennzahlen/Tests wiederverwendet aus scripts/check_hns_vortest.py (Bootstrap, Zufallskontrollen, Deflated Sharpe, Haelften).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_hns_vortest as base  # noqa: E402
from qlab import stats, trials  # noqa: E402
from qlab.calendar import month_end_flags  # noqa: E402
from qlab.data import french, load_ticker  # noqa: E402
from qlab.holdout import assert_before_holdout  # noqa: E402

IS_END = base.IS_END
SOURCE = "check_hnf"
base.SOURCE = SOURCE
OUT = ROOT / "results" / "H-NF.csv"
N_CTRL = 100
START = pd.Timestamp("1963-07-01")
DELAY = 2   # Wirkung ab Rendite des uebernaechsten Handelstags nach dem Signaltag


# ======================================================================================
# Daten
# ======================================================================================

def load_french_daily() -> tuple[pd.DataFrame, pd.Series]:
    ff5 = french("F-F_Research_Data_5_Factors_2x3_daily")
    mom = french("F-F_Momentum_Factor_daily")
    mom.columns = ["Mom"]
    f = ff5.join(mom, how="inner")
    rf = f.pop("RF")
    f = f.loc[START:IS_END]
    rf = rf.loc[START:IS_END]
    assert_before_holdout(f, "French-Faktoren")
    return f, rf


# ======================================================================================
# H-NF1: Zinskurven-Alarm
# ======================================================================================

def alarm_states(spread_me: pd.Series, n_neg: int = 3, n_pos: int = 3, pos_thr: float = 0.5) -> pd.Series:
    """Zustand je Monatsende (True = Alarm). Beginn: Abstand < 0 an n_neg Monatsenden in Folge; Ende: > pos_thr an n_pos in Folge."""
    alarm, neg, pos, out = False, 0, 0, {}
    for d, s in spread_me.items():
        neg = neg + 1 if s < 0 else 0
        pos = pos + 1 if s > pos_thr else 0
        if not alarm and neg >= n_neg:
            alarm = True
        elif alarm and pos >= n_pos:
            alarm = False
        out[d] = alarm
    return pd.Series(out, dtype=bool)


def spread_month_end(index: pd.DatetimeIndex) -> pd.Series:
    tnx = load_ticker("^TNX", start="1960-01-01")["Close"]
    irx = load_ticker("^IRX", start="1960-01-01")["Close"]
    sp = (tnx.reindex(index, method="ffill") - irx.reindex(index, method="ffill"))
    flags = month_end_flags(index).to_numpy()
    return sp[flags].dropna()


def weights_from_alarm(state: pd.Series, index: pd.DatetimeIndex, w_alarm: float = 0.5) -> pd.Series:
    """Aktiengewicht je Handelstag: Signal am Monatsende d wirkt ab Tag d+DELAY (ffill)."""
    w = pd.Series(np.nan, index=index)
    w.loc[state.index] = np.where(state.to_numpy(bool), w_alarm, 1.0)
    return w.ffill().shift(DELAY)


def mix_return(w: pd.Series, eq: pd.Series, alt: pd.Series, cost_bp: float = 5.0) -> pd.Series:
    """Rendite eines Aktien/Alternativ-Gemischs: w Aktien, 1-w Alternative; Kosten auf die Gewichtsaenderung."""
    d = pd.concat([w.rename("w"), eq.rename("eq"), alt.rename("alt")], axis=1).dropna()
    gross = d["w"] * d["eq"] + (1 - d["w"]) * d["alt"]
    turn = d["w"].diff().abs().fillna(0.0)
    return (gross - turn * cost_bp / 1e4).rename("ret")


def idea_nf1() -> list[dict]:
    idea = base.Idea("H-NF1", dd_idea=True)
    f, rf = load_french_daily()
    eq = (f["Mkt-RF"] + rf).rename("eq")
    sp = spread_month_end(eq.index)
    state = alarm_states(sp.loc[:IS_END])
    w = weights_from_alarm(state, eq.index)
    ret = mix_return(w, eq, rf)
    start = ret.index[0]
    bh = eq.loc[start:]
    half = mix_return(pd.Series(0.5, index=eq.index), eq, rf).loc[start:]
    trial_s = base.trial("H-NF1", "zinskurve_alarm", "lang_1963", ret)
    ctrl, ctrl_dd = [], []
    vals = state.to_numpy(bool)
    for k in np.linspace(3, len(vals) - 3, N_CTRL).astype(int):
        cs = pd.Series(np.roll(vals, int(k)), index=state.index)
        cr = mix_return(weights_from_alarm(cs, eq.index), eq, rf).loc[start:]
        ctrl.append(cr)
        ctrl_dd.append(base.maxdd(cr))
    gross = w.reindex(ret.index)
    row = base.evaluate(idea, "lang 1963-2022: Alarm 50% Aktien/50% Cash", ret, gross, int((w.diff().abs() > 0).sum()),
                        {"bh_aktien": bh}, ctrl)
    dd_s = base.maxdd(ret)
    row["frac_ctrl_dd_shallower"] = float((np.array(ctrl_dd) < dd_s).mean())
    row["alarm_anteil_monate"] = float(state.mean())
    row["n_alarm_episoden"] = int(((state.astype(int).diff().fillna(state.astype(int)) == 1)).sum())
    row["sharpe_half"], row["cagr_half"], row["maxdd_half"] = base.sharpe_ann(half, rf), base.cagr(half), base.maxdd(half)
    row["alpha_t_vs_bh"] = stats.alpha_tstat(ret, bh, rf.reindex(ret.index))["t_nw"]
    row["ret"] = ret
    idea.add_line("Aktien Buy&Hold", bh, None, np.nan)
    idea.add_line("50/50 Aktien/Cash dauerhaft", half, None, np.nan)
    # Nebenzeile: wortgetreu H-NS15 mit SPY/IEF (ab 2002), nur beschreibend
    spy = base.load_df("SPY")["Close"].pct_change().dropna()
    ief = base.load_df("IEF")["Close"].pct_change().dropna()
    idx = spy.index.intersection(ief.index)
    sp2 = spread_month_end(idx)
    st2 = alarm_states(sp2.loc[:IS_END])
    w2 = weights_from_alarm(st2, idx)
    r2 = mix_return(w2, spy.reindex(idx), ief.reindex(idx))
    base.trial("H-NF1", "zinskurve_alarm", "spy_ief_2002", r2)
    b2 = spy.reindex(r2.index)
    idea.add_line("Nebenzeile SPY/IEF ab 2002 (wie H-NS15)", r2, None, np.nan,
                  sharpe_bh=base.sharpe_ann(b2, base.rf_on(b2.index)), cagr_bh=base.cagr(b2), maxdd_bh=base.maxdd(b2),
                  n_alarm_monate=int(st2.sum()))
    return idea.rows + [row]


# ======================================================================================
# H-NF2: Faktor-Momentum
# ======================================================================================

def factor_weights(f: pd.DataFrame, signs: bool = True, lb: int = 252, target: float = 0.10, cap: float = 3.0,
                   shift_sign: dict | None = None) -> pd.DataFrame:
    """Gewichte je Faktor (vor der Division durch die Faktorzahl) an Monatsenden, dann ffill und um DELAY Tage verzoegert.
    signs=False -> immer long (Vergleich a). shift_sign: {Spalte: k} verschiebt die Vorzeichenreihe zirkulaer (Kontrolle)."""
    roll_sum = f.rolling(lb).sum()
    vol = f.rolling(lb).std() * np.sqrt(252)
    flags = month_end_flags(f.index).to_numpy()
    s = np.where(roll_sum > 0, 1.0, -1.0) if signs else np.ones(f.shape)
    s = pd.DataFrame(s, index=f.index, columns=f.columns).where(roll_sum.notna())
    me = s[flags].dropna()
    if shift_sign:
        for c, k in shift_sign.items():
            me[c] = np.roll(me[c].to_numpy(), int(k))
    w_me = (me * (target / vol.loc[me.index])).clip(-cap, cap)
    w = pd.DataFrame(np.nan, index=f.index, columns=f.columns)
    w.loc[w_me.index] = w_me
    return w.ffill().shift(DELAY)


def factor_return(f: pd.DataFrame, rf: pd.Series, w: pd.DataFrame, cost_bp: float = 10.0) -> pd.Series:
    n = f.shape[1]
    ww = (w / n).dropna()
    gross = (ww * f.reindex(ww.index)).sum(axis=1)
    turn = ww.diff().abs().sum(axis=1).fillna(0.0)
    return (rf.reindex(ww.index) + gross - turn * cost_bp / 1e4).rename("ret")


def idea_nf2() -> list[dict]:
    idea = base.Idea("H-NF2")
    f, rf = load_french_daily()
    w = factor_weights(f, signs=True)
    ret = factor_return(f, rf, w)
    start = ret.index[0]
    ew = factor_return(f, rf, factor_weights(f, signs=False)).loc[start:]
    mkt = (f["Mkt-RF"] + rf).loc[start:]
    base.trial("H-NF2", "faktor_momentum_ts", "12m_vol10", ret)
    rng = np.random.default_rng(0)
    ctrl = []
    n_signal_months = int(((month_end_flags(f.index)) & f.rolling(252).sum().notna().all(axis=1).to_numpy()).sum())
    for i in range(N_CTRL):
        shifts = {c: int(rng.integers(6, n_signal_months - 6)) for c in f.columns}
        ctrl.append(factor_return(f, rf, factor_weights(f, signs=True, shift_sign=shifts)).loc[start:])
    gross = w.abs().sum(axis=1).reindex(ret.index) / f.shape[1]
    row = base.evaluate(idea, "Zeitreihen-Faktormomentum 12M, Vol-Ziel 10 %", ret, gross, np.nan, {"ew_long": ew}, ctrl)
    row["sharpe_mkt"], row["cagr_mkt"], row["maxdd_mkt"] = base.sharpe_ann(mkt, rf.reindex(mkt.index)), base.cagr(mkt), base.maxdd(mkt)
    row["alpha_t_vs_ew"] = stats.alpha_tstat(ret, ew, rf.reindex(ret.index))["t_nw"]
    # Kosten-Empfindlichkeit (nur beschreibend, keine Auswahl)
    for cb in (0.0, 30.0):
        r = factor_return(f, rf, w, cost_bp=cb)
        row[f"sharpe_cost{int(cb)}bp"] = base.sharpe_ann(r, rf.reindex(r.index))
    # Vorzeichen-Statistik je Faktor
    sg = np.where(f.rolling(252).sum() > 0, 1, -1)
    for i, c in enumerate(f.columns):
        row[f"anteil_long_{c}"] = float((sg[:, i][252:] > 0).mean())
    row["ret"] = ret
    idea.add_line("Vergleich a: Faktoren immer long (Vol-Ziel)", ew, None, np.nan)
    idea.add_line("US-Markt Buy&Hold", mkt, None, np.nan)
    return idea.rows + [row]


# ======================================================================================

def main() -> None:
    # French-RF fuer den ganzen Zeitraum ab 1963 (base.rf_on kennt nur ab 1989)
    _, rf = load_french_daily()
    base._RF_ALL = rf
    rows = idea_nf1() + idea_nf2()
    base.finalize([r for r in rows if "ret" in r])
    for r in rows:
        if r.get("idee") == "H-NF1" and r.get("urteil") is not None:
            c2 = bool(r["c2"] or r["frac_ctrl_dd_shallower"] >= 0.90)
            r["c2_alt"] = c2
            full = r["c1"] and c2 and r["c3"] and r["c4"] and r["c5"]
            obs = r["c1"] and r["c3"]
            r["urteil"] = "bestanden" if full else "beobachten" if obs else "verworfen"
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False)
    cols = ["idee", "zeile", "start", "cagr", "sharpe", "maxdd", "p_boot", "frac_ctrl_beaten", "dsr", "c1", "c2", "c3", "c4", "c5", "urteil"]
    with pd.option_context("display.width", 250, "display.max_columns", 60, "display.float_format", "{:.3f}".format):
        print(df[df["urteil"].notna()][cols].to_string(index=False))
        print(df[df["urteil"].isna()][["idee", "zeile", "start", "cagr", "sharpe", "maxdd"]].to_string(index=False))
        extra = [c for c in df.columns if c.startswith(("frac_ctrl_dd", "alarm", "n_alarm", "sharpe_half", "cagr_half", "maxdd_half", "alpha_t",
                                                       "sharpe_mkt", "cagr_mkt", "sharpe_cost", "anteil_long", "sharpe_ew_long", "cagr_ew_long",
                                                       "maxdd_ew_long", "sharpe_bh", "cagr_bh", "maxdd_bh", "sharpe_h", "sharpe_b_h", "c2_alt"))]
        print(df[df["urteil"].notna()][["idee"] + extra].T.to_string())
    print("Register:", trials.n_trials(), "Versuche")


if __name__ == "__main__":
    main()
