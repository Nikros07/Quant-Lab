"""H-NS Runde 2: H-NS20 (Dollar-Zyklus EEM/SPY), H-NS17 (TIP/IEF Growth/Value), H-NS38 (Pre-Holiday, SPY).

Regeln und Lesarten stehen VOR der Rechnung in docs/HYPOTHESEN.md (Block "H-NS Runde 2", 2026-12-10).
Daten hart bei 2022-12-31 abgeschnitten (Holdout zu). Engine/Tests wie scripts/check_hns_vortest.py (Eroeffnung t+1,
5 bp je Seite, Cash zum Fama-French-RF, keine Steuer). Ergebnis: results/H-NS_r2.csv; Versuche -> results/trials_ledger.csv.

Kontrolle fuer NS20/NS17: zirkulaere Verschiebung der Monats-Zustandsreihe (gleicher Anteil, gleiche Abschnittslaengen).
Kausalitaet: Signal am Monatsende t nur aus Daten bis t (siehe tests/test_hns_r2_causal.py).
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
from qlab import controls, stats, trials  # noqa: E402
from qlab.calendar import month_end_flags  # noqa: E402
from qlab.data import load_panel  # noqa: E402
from qlab.engine import run_backtest  # noqa: E402
from qlab.holdout import assert_before_holdout  # noqa: E402

IS_END = base.IS_END
SOURCE = "check_hns_r2"
base.SOURCE = SOURCE
OUT = ROOT / "results" / "H-NS_r2.csv"
N_CTRL = 100
# Ungeplante Schliessungen (vorab nicht bekannt): keine Pre-Holiday-Ereignisse
UNPLANNED = [pd.Timestamp(x) for x in ("1994-04-27", "2001-09-11", "2001-09-12", "2001-09-13", "2001-09-14", "2004-06-11",
                                       "2007-01-02", "2012-10-29", "2012-10-30", "2018-12-05")]


# ======================================================================================
# Signale (nur Monatsend-Daten bis t)
# ======================================================================================

def month_end_series(s: pd.Series, index: pd.DatetimeIndex) -> pd.Series:
    """Schluss am (kalenderbasierten) Monatsende des Handelskalenders `index`."""
    flags = month_end_flags(index).to_numpy()
    return s.reindex(index).ffill()[flags]


def state_ns20(dxy: pd.Series, index: pd.DatetimeIndex) -> pd.Series:
    """True = Dollar schwach: Monatsend-Schluss < Mittel der letzten 12 Monatsend-Schluesse (inkl. heute)."""
    me = month_end_series(dxy, index)
    m = me.rolling(12).mean()
    return (me < m).where(m.notna())


def state_ns17(tip: pd.Series, ief: pd.Series, index: pd.DatetimeIndex) -> pd.Series:
    """True = TIP/IEF 6M-Aenderung < 0 (-> Value)."""
    ratio = month_end_series(tip, index) / month_end_series(ief, index)
    chg = ratio / ratio.shift(6) - 1.0
    return (chg < 0).where(chg.notna())


def weights_from_state(state: pd.Series, on_true: dict, on_false: dict, cols: list[str]) -> pd.DataFrame:
    st = state.dropna()
    rows = [pd.Series({c: (on_true if bool(v) else on_false).get(c, 0.0) for c in cols}, name=d) for d, v in st.items()]
    return pd.DataFrame(rows)


def shifted_state(state: pd.Series, k: int) -> pd.Series:
    v = state.dropna()
    return pd.Series(np.roll(v.to_numpy(), k), index=v.index)


# ======================================================================================
# Hilfen
# ======================================================================================

def bt(panel, w, start):
    return run_backtest(panel, w, cost=base.COST, exec_mode="open", rf=base.rf_on(panel.close.index)).ret.loc[start:]


def run_switch(idea: base.Idea, hyp: str, strategy: str, variant: str, panel, state: pd.Series, on_true: dict, on_false: dict,
               benches_fn, label: str, dd_idea: bool = False):
    cols = list(panel.close.columns)
    used = sorted(set(on_true) | set(on_false))
    avail = panel.close[used].notna().all(axis=1)          # Signale erst, wenn alle gehandelten Titel Kurse haben
    state = state[state.index.map(lambda d: bool(avail.get(d, False)))]
    w = weights_from_state(state, on_true, on_false, cols)
    first = w.index[0]
    pos = panel.close.index.get_loc(first)
    start = panel.close.index[pos + 1]
    res = run_backtest(panel, w, cost=base.COST, exec_mode="open", rf=base.rf_on(panel.close.index))
    ret = res.ret.loc[start:]
    gross = res.weights.abs().sum(axis=1).loc[start:]
    base.trial(hyp, strategy, variant, ret)
    benches = benches_fn(panel, first, start)
    st = state.dropna()
    ctrl = []
    for k in np.linspace(3, len(st) - 3, N_CTRL).astype(int):
        cw = weights_from_state(shifted_state(state, int(k)), on_true, on_false, cols)
        ctrl.append(bt(panel, cw, start))
    rf = base.rf_on(ret.index)
    benches = dict(sorted(benches.items(), key=lambda kv: -base.sharpe_ann(kv[1].reindex(ret.index).dropna(), rf)))
    row = base.evaluate(idea, label, ret, gross, res.n_trades, benches, ctrl,
                        cond_extra={"anteil_zustand_true": float(st.astype(float).mean()), "n_monate": int(len(st))})
    row["ret"] = ret
    for nm, b in benches.items():
        idea.add_line(f"Vergleich {nm}", b.reindex(ret.index).dropna(), None, np.nan)
    return row


# ======================================================================================
# Ideen
# ======================================================================================

def idea_ns20() -> list[dict]:
    idea = base.Idea("H-NS20")
    out = []
    panel = load_panel(["SPY", "EEM", "DBC"], start="1990-01-01").truncate(IS_END)
    assert_before_holdout(panel.close, "NS20-Panel")
    dxy = base.load_df("DX-Y.NYB")["Close"]
    idx = panel.close.index
    state = state_ns20(dxy, idx)

    # Variante A: SPY/EEM (DBC wird nicht gehalten; Panel ohne DBC, damit der Start nicht an DBC haengt)
    pa = load_panel(["SPY", "EEM"], start="1990-01-01").truncate(IS_END)

    def bench_a(p, first, start):
        mix = bt(p, controls.fixed_mix(p, {"SPY": 0.5, "EEM": 0.5}), start)
        ma = base.ma12_own(p.close[["EEM"]])
        ma = ma[ma.index >= first]
        return {"mix_5050_eem_spy": mix, "ma12_eem": bt(p, ma, start)}

    st_a = state_ns20(dxy, pa.close.index)
    out.append(run_switch(idea, "H-NS20", "dollar_zyklus_eem_spy", "A_eem_spy", pa, st_a, {"EEM": 1.0}, {"SPY": 1.0}, bench_a,
                          "A: schwach=100% EEM, sonst 100% SPY"))

    def bench_b(p, first, start):
        mix = bt(p, controls.fixed_mix(p, {"SPY": 0.5, "EEM": 0.5}), start)
        ma = base.ma12_own(p.close[["EEM"]])
        ma = ma[ma.index >= first]
        return {"mix_5050_eem_spy": mix, "ma12_eem": bt(p, ma, start)}

    out.append(run_switch(idea, "H-NS20", "dollar_zyklus_eem_spy", "B_eem_dbc", panel, state, {"EEM": 0.5, "DBC": 0.5}, {"SPY": 1.0}, bench_b,
                          "B: schwach=50% EEM+50% DBC, sonst 100% SPY"))
    return idea.rows + out


def idea_ns17() -> list[dict]:
    idea = base.Idea("H-NS17")
    panel = load_panel(["IWD", "IWF"], start="1990-01-01").truncate(IS_END)
    assert_before_holdout(panel.close, "NS17-Panel")
    tip, ief = base.load_df("TIP")["Close"], base.load_df("IEF")["Close"]
    state = state_ns17(tip, ief, panel.close.index)

    def bench(p, first, start):
        return {"mix_5050_iwd_iwf": bt(p, controls.fixed_mix(p, {"IWD": 0.5, "IWF": 0.5}), start)}

    row = run_switch(idea, "H-NS17", "tip_ief_growth_value", "base", panel, state, {"IWD": 1.0}, {"IWF": 1.0}, bench,
                     "6M TIP/IEF<0 -> IWD, sonst IWF")
    return idea.rows + [row]


# ----- H-NS38 -----------------------------------------------------------------------

def preholiday_days(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Handelstage d, deren naechster Wochentag kein Handelstag ist (aus dem Kalender vorab bekannt), ohne ungeplante Schliessungen."""
    s = set(idx)
    out = []
    for i in range(len(idx) - 1):
        d = idx[i]
        nxt = d + pd.offsets.BDay(1)
        if nxt not in s and nxt < idx[-1] and nxt not in UNPLANNED:
            out.append(d)
    return pd.DatetimeIndex(out)


def event_returns(df: pd.DataFrame, days: pd.DatetimeIndex, cost: float) -> pd.DataFrame:
    """Je Tag d: Eroeffnung d -> Schluss des naechsten Handelstags p, brutto und netto (2 x cost)."""
    idx = df.index
    pos = idx.get_indexer(days)
    ok = pos + 1 < len(idx)
    pos = pos[ok]
    o = df["Open"].to_numpy()
    c = df["Close"].to_numpy()
    gross = c[pos + 1] / o[pos] - 1.0
    ev = pd.DataFrame({"d": idx[pos], "p": idx[pos + 1], "gross": gross, "net": gross - 2 * cost})
    return ev


def daily_series_from_events(df: pd.DataFrame, ev: pd.DataFrame, cost: float, rf: pd.Series) -> pd.Series:
    r = rf.reindex(df.index).fillna(0.0).copy()
    o, c = df["Open"], df["Close"]
    for d, p in zip(ev["d"], ev["p"]):
        r.loc[d] = c.loc[d] / o.loc[d] - 1.0 - cost
        r.loc[p] = c.loc[p] / c.loc[d] - 1.0 - cost
    return r


def idea_ns38() -> list[dict]:
    idea = base.Idea("H-NS38")
    df = base.load_df("SPY")
    cost = 5e-4
    days = preholiday_days(df.index)
    ev = event_returns(df, days, cost)
    rf = base.rf_on(df.index)
    strat = daily_series_from_events(df, ev, cost, rf)
    bh = (df["Close"].pct_change()).dropna()
    s_ev = base.sharpe_ann(strat.loc[ev["d"].min():], rf)
    trials.record_trial("H-NS38", "preholiday_spy", "base", float((strat - rf).mean() / (strat - rf).std(ddof=1)), len(strat), SOURCE)
    # Placebo: je Ereignis zufaelliger Handelstag gleichen Wochentags im selben Jahr, kein Pre-Holiday-Tag
    rng = np.random.default_rng(0)
    pre = set(days)
    cand = {}
    for d in df.index[:-1]:
        if d not in pre:
            cand.setdefault((d.year, d.day_of_week), []).append(d)
    pl_means, pl_cov = [], []
    for _ in range(N_CTRL):
        picks = []
        for d in ev["d"]:
            pool = cand.get((d.year, d.day_of_week), [])
            if pool:
                picks.append(pool[rng.integers(len(pool))])
        pe = event_returns(df, pd.DatetimeIndex(picks), cost)
        pl_means.append(float(pe["net"].mean()))
    pl_means = np.array(pl_means)
    m_ev = float(ev["net"].mean())
    # Bootstrap der Differenz Ereignis-Mittel minus Placebo-Mittel (Ereignisse ziehen, Placebo-Mittel fest = Median)
    boot = np.array([rng.choice(ev["net"].to_numpy(), size=len(ev), replace=True).mean() for _ in range(5000)]) - float(np.median(pl_means))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    half = ev["d"] <= ev["d"].min() + (ev["d"].max() - ev["d"].min()) / 2
    unconditional = event_returns(df, pd.DatetimeIndex([d for d in df.index[:-1]]), cost)["net"].mean()
    by_wd = ev.assign(wd=ev["d"].dt.day_of_week).groupby("wd")["net"].agg(["mean", "count"])
    row = {
        "idee": "H-NS38", "zeile": "SPY Pre-Holiday (Eroeffnung d bis Schluss p)", "start": str(ev["d"].min().date()),
        "end": str(ev["p"].max().date()), "n_events": len(ev), "mean_net": m_ev, "mean_gross": float(ev["gross"].mean()),
        "hit_rate": float((ev["net"] > 0).mean()), "mean_net_h1": float(ev.loc[half, "net"].mean()),
        "mean_net_h2": float(ev.loc[~half, "net"].mean()), "mean_all_2day_net": float(unconditional),
        "placebo_mean_med": float(np.median(pl_means)), "placebo_mean_p95": float(np.percentile(pl_means, 95)),
        "frac_placebo_beaten": float((pl_means < m_ev).mean()), "diff_ci_lo": float(lo), "diff_ci_hi": float(hi),
        "sharpe_daily_series": s_ev, "wd_means": by_wd["mean"].round(5).to_dict(), "wd_counts": by_wd["count"].to_dict(),
    }
    c_a = m_ev >= 0.001
    c_b = row["frac_placebo_beaten"] >= 0.95
    c_c = lo > 0
    c_d = bool(row["mean_net_h1"] > 0 and row["mean_net_h2"] > 0)
    row.update({"c_ev_ge_0_1pct": c_a, "c_placebo_95": c_b, "c_ci_excludes0": c_c, "c_both_halves_pos": c_d})
    row["urteil"] = "beobachten" if (c_a and c_b and c_c) else "verworfen"
    return [row]


def main() -> None:
    rows: list[dict] = []
    rows += [("ns20", r) for r in idea_ns20()]
    print("NS20 fertig", flush=True)
    rows += [("ns17", r) for r in idea_ns17()]
    print("NS17 fertig", flush=True)
    rows += [("ns38", r) for r in idea_ns38()]
    print("NS38 fertig", flush=True)
    base.finalize([r for k, r in rows if k in ("ns20", "ns17")])
    df = pd.DataFrame([r for _, r in rows])
    df.to_csv(OUT, index=False)
    cols = ["idee", "zeile", "start", "cagr", "sharpe", "maxdd", "p_boot", "frac_ctrl_beaten", "dsr", "c1", "c2", "c3", "c4", "c5", "urteil"]
    with pd.option_context("display.width", 250, "display.max_columns", 40, "display.float_format", "{:.3f}".format):
        print(df[df["urteil"].notna() & df["idee"].isin(["H-NS20", "H-NS17"])][cols].to_string(index=False))
        print(df[df["idee"] == "H-NS38"].T.to_string())
        print(df[df["urteil"].isna()][["idee", "zeile", "start", "cagr", "sharpe", "maxdd"]].to_string(index=False))
    print("Register:", trials.n_trials(), "Versuche")


if __name__ == "__main__":
    main()
