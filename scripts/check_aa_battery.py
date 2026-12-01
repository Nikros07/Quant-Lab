"""Anti-Algorithmus-Batterie H-AA1–H-AA7 (Vorab-Festlegung: results/PREREG_aa_anti_algo_2026-11-30.md).

Aufruf (Projektwurzel):  .venv/bin/python scripts/check_aa_battery.py [--seeds 200] [--only AA1,AA6] [--no-ledger]

Holdout: Alle Panels werden bei END (2022-12-30) abgeschnitten; `guard` bricht ab, sobald ein Datum ab
2023-01-01 in eine Auswertung gelangt. results/holdout_log.json wird nicht berührt.

Kriterien je Hauptvariante (alle fünf): K1 Alpha-t (Newey-West) >= 2; K2 p_random <= 0,05; K3 Alpha > 0 in
>= 2 von 3 Teilzeiträumen; K4 Deflated Sharpe >= 0,95 bei 164 Versuchen; K5 nach Steuer besser als Buy&Hold
(Überlagerungen) bzw. Nach-Steuer-Überrendite über Cash > 0 (Ereignis-/Long-Short-Regeln).
"""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from qlab import antialgo as aa  # noqa: E402
from qlab import controls, metrics, stats, trials  # noqa: E402
from qlab.data import Panel, load_panel, load_ticker, risk_free_daily  # noqa: E402
from qlab.engine import CostModel, TaxModel, run_backtest  # noqa: E402

END = "2022-12-30"
HOLDOUT = pd.Timestamp("2023-01-01")
RESULTS = ROOT / "results"
N_TRIALS_TOTAL = 164
BPS = 10.0
AA6_BPS_MAIN = 2.0
AA6_BPS_SENS = (1.0, 5.0, 10.0)
BASKET17 = ["^GSPC", "^IXIC", "^DJI", "^N225", "^FTSE", "^GDAXI", "^FCHI", "^HSI", "^AXJO", "^GSPTSE", "^KS11",
            "^STOXX50E", "EEM", "EFA", "TLT", "GC=F", "BTC-USD"]
ETF25 = ["SPY", "QQQ", "DIA", "IWM", "MDY", "EFA", "EEM", "EWJ", "EWG", "EWU", "EWA", "EWC", "EWH", "TLT", "IEF",
         "GLD", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
NIGHT4 = ["SPY", "QQQ", "DIA", "IWM"]
MAIN = {"AA1-LS", "AA2-M", "AA3-L", "AA4-L", "AA5-LS", "AA6-N", "AA7-S"}
KIND = {"AA1-LS": "ls", "AA1-LC": "overlay", "AA2-M": "overlay", "AA2-Q": "overlay", "AA3-L": "event",
        "AA3-LS": "ls", "AA4-L": "event", "AA4-LS": "ls", "AA5-LS": "ls", "AA5-LC": "overlay",
        "AA6-N": "overlay", "AA6-D": "overlay", "AA6-M": "overlay", "AA7-S": "overlay", "AA7-M": "overlay"}


def guard(*objs):
    for o in objs:
        idx = o.index if hasattr(o, "index") else o
        if len(idx) and pd.Timestamp(idx.max()) >= HOLDOUT:
            raise RuntimeError(f"Holdout-Schutz: Datum {pd.Timestamp(idx.max()).date()} >= 2023-01-01 in der Auswertung")


def sharpe_ann(ret: pd.Series, rf: pd.Series) -> float:
    r = ret.dropna()
    if len(r) < 30:
        return float("nan")
    ex = r - rf.reindex(r.index).fillna(0.0)
    sd = float(ex.std(ddof=1))
    return float(ex.mean()) / sd * float(np.sqrt(metrics.periods_per_year(r.index))) if sd > 0 else float("nan")


# --------------------------------------------------------------------------------------
# Daten
# --------------------------------------------------------------------------------------

def spy_panel() -> Panel:
    p = load_panel(["SPY"], start="1993-01-01").truncate(END)
    guard(p.close)
    return p


def close_panel(tickers: list[str], start="1960-01-01") -> Panel:
    """Nur Schlusskurse (Open := Close), für Indizes mit unzuverlässiger Eröffnung; exec close_next."""
    p = load_panel(tickers, start=start).truncate(END)
    c = p.close
    guard(c)
    return Panel(c.copy(), c.copy())


def ohlc(tickers: list[str]) -> dict[str, pd.DataFrame]:
    out = {}
    for t in tickers:
        d = load_ticker(t, start="1990-01-01").loc[:END]
        guard(d)
        out[t] = d
    return out


# --------------------------------------------------------------------------------------
# Kontrollen (je Seed in einem Prozess)
# --------------------------------------------------------------------------------------

def _ctrl_rem(args):
    panel, wd, seed, exec_mode, rf, first = args
    b = run_backtest(panel, controls.random_exposure_matched(wd, seed), cost=CostModel(default_bps=BPS),
                     exec_mode=exec_mode, rf=rf)
    return sharpe_ann(b.ret.loc[first:], b.rf.loc[first:])


def _ctrl_events(args):
    panel, events, valid, hold, weight, seed, exec_mode, rf, first, base = args
    ev = aa.random_events_like(events, valid, seed)
    st = aa.event_hold_state(ev, hold) * weight
    if base is not None:
        st = base(st)
    b = run_backtest(panel, aa.changes_only(st), cost=CostModel(default_bps=BPS), exec_mode=exec_mode, rf=rf)
    return sharpe_ann(b.ret.loc[first:], b.rf.loc[first:])


def pool_map(fn, args, workers):
    if workers <= 1:
        return [fn(a) for a in args]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(fn, args, chunksize=4))


# --------------------------------------------------------------------------------------
# Bewertung
# --------------------------------------------------------------------------------------

def evaluate(name: str, ret: pd.Series, rf: pd.Series, bench: pd.Series, rand_sr: list[float],
             ret_tax: pd.Series, bench_tax: pd.Series, extra: dict) -> dict:
    guard(ret, bench, ret_tax, bench_tax)
    ret = ret.dropna()
    bench = bench.reindex(ret.index).dropna()
    s = metrics.summarize(ret, rf=rf)
    sb = metrics.summarize(bench, rf=rf)
    sr = sharpe_ann(ret, rf)
    at = stats.alpha_tstat(ret, bench, rf)
    thirds = np.array_split(np.arange(len(ret)), 3)
    sub_alpha = [stats.alpha_tstat(ret.iloc[ix], bench.reindex(ret.index).iloc[ix], rf)["alpha_ann"] for ix in thirds]
    rs = np.array([x for x in rand_sr if np.isfinite(x)])
    p_rand = float(np.mean(rs >= sr - 1e-12)) if len(rs) else float("nan")
    sr_tax = sharpe_ann(ret_tax, rf)
    srb_tax = sharpe_ann(bench_tax.reindex(ret_tax.index).dropna(), rf)
    ex_tax = (ret_tax - rf.reindex(ret_tax.index).fillna(0.0)).mean() * metrics.periods_per_year(ret_tax.index)
    yrs = metrics.periods_per_year(ret_tax.index)
    cagr_tax = float((1 + ret_tax).prod() ** (yrs / len(ret_tax)) - 1)
    cagr_btax = float((1 + bench_tax.reindex(ret_tax.index).dropna()).prod() ** (yrs / len(ret_tax)) - 1)
    row = {
        "variante": "H-" + name, "hyp": "H-" + name.split("-")[0], "haupt": name in MAIN, "art": KIND[name],
        "start": ret.index[0].date().isoformat(), "ende": ret.index[-1].date().isoformat(),
        "cagr": s["cagr"], "vol": s["vol"], "sharpe": sr, "max_dd": s["max_dd"],
        "cagr_bench": sb["cagr"], "sharpe_bench": sharpe_ann(bench, rf), "max_dd_bench": sb["max_dd"],
        "alpha_ann": at["alpha_ann"], "beta": at["beta"], "alpha_t_nw": at["t_nw"],
        "alpha_t1": sub_alpha[0], "alpha_t2": sub_alpha[1], "alpha_t3": sub_alpha[2],
        "p_random": p_rand, "n_random": int(len(rs)),
        "cagr_tax": cagr_tax, "sharpe_tax": sr_tax, "cagr_bench_tax": cagr_btax, "sharpe_bench_tax": srb_tax,
        "excess_tax_ann": float(ex_tax),
        "sharpe_daily": metrics.sharpe_daily(ret, rf.reindex(ret.index).fillna(0.0)), "n_obs": int(len(ret)),
    }
    row.update(extra)
    return row


# --------------------------------------------------------------------------------------
# Läufe je Hypothese. Jede Funktion gibt (Zeilen, {Variante: Tagesrenditen}) zurück.
# --------------------------------------------------------------------------------------

def bt(panel, tgt, exec_mode="open", tax=False, rf=None):
    return run_backtest(panel, tgt, cost=CostModel(default_bps=BPS), exec_mode=exec_mode, rf=rf,
                        tax=TaxModel() if tax else None)


def single_asset_variant(name, panel, tgt, rf, seeds, workers, exec_mode="open", extra=None, rand_args=None):
    """Ein-Markt-Regel (Spalte SPY): Backtest, Buy&Hold, Zufalls-Timing, Steuer."""
    first = tgt.index[0]
    r = bt(panel, tgt, exec_mode, rf=rf)
    rt = bt(panel, tgt, exec_mode, tax=True, rf=rf)
    bh_t = controls.buy_and_hold(panel, "SPY")
    b = bt(panel, bh_t, exec_mode, rf=rf)
    btx = bt(panel, bh_t, exec_mode, tax=True, rf=rf)
    if rand_args is None:
        wd = tgt.reindex(panel.close.index)
        sub = panel.slice(first)
        rand = pool_map(_ctrl_rem, [(sub, wd, s, exec_mode, rf, first) for s in range(1, seeds + 1)], workers)
    else:
        rand = pool_map(_ctrl_events, rand_args, workers)
    ex = {"trades": r.n_trades, "exposure": float(r.gross_exposure.loc[first:].mean()),
          "cost_pa": float(r.cost.loc[first:].sum() / max(len(r.cost.loc[first:]) / 252, 1e-9))}
    ex.update(extra or {})
    row = evaluate(name, r.ret.loc[first:], rf, b.ret.loc[first:], rand,
                   rt.ret_after_liquidation_tax().loc[first:], btx.ret_after_liquidation_tax().loc[first:], ex)
    return row, r.ret.loc[first:]


def run_aa1(seeds, workers):
    p = spy_panel()
    rf = risk_free_daily(p.close.index)
    bond = load_ticker("VUSTX", start="1986-01-01")["Close"].loc[:END]
    guard(bond)
    rows, rets = [], {}
    for mode, name in (("ls", "AA1-LS"), ("lc", "AA1-LC")):
        tgt = aa.aa1_targets(p.close["SPY"], bond, mode)
        tgt = tgt.loc["1993-03-01":]
        row, ret = single_asset_variant(name, p, tgt, rf, seeds, workers)
        if mode == "ls":                                   # zusätzliche, nicht registrierte Permutations-Kontrolle
            st = tgt["SPY"].reindex(p.close.index).ffill().fillna(0.0)
            sig_days = st.index[(st != 0) & (st.shift(1).fillna(0) == 0)]
            dirs = st.loc[sig_days].to_numpy()
            perm = []
            for s in range(1, seeds + 1):
                d2 = np.random.default_rng(s).permutation(dirs)
                st2 = st.copy()
                m = pd.Series(np.nan, index=st.index)
                m.loc[sig_days] = d2
                m = m.ffill()
                st2 = st2.where(st2 == 0, m)
                rb = bt(p, aa.changes_only(st2.to_frame("SPY")).loc[tgt.index[0]:], rf=rf)
                perm.append(sharpe_ann(rb.ret.loc[tgt.index[0]:], rf))
            perm = np.array(perm)
            row["p_perm_info"] = float(np.mean(perm >= row["sharpe"] - 1e-12))
            row["windows"] = int(len(sig_days))
            row["short_share"] = float((dirs < 0).mean())
        rows.append(row)
        rets[name] = ret
    return rows, rets


def run_aa2(seeds, workers):
    p = spy_panel()
    rf = risk_free_daily(p.close.index)
    rows, rets = [], {}
    for q, name in ((False, "AA2-M"), (True, "AA2-Q")):
        tgt = aa.aa2_targets(p.close.index, quarterly=q)
        tgt = tgt.loc["1993-03-01":]
        row, ret = single_asset_variant(name, p, tgt, rf, seeds, workers)
        rows.append(row)
        rets[name] = ret
    return rows, rets


def multi_event_variant(name, panel, events, valid, hold, weight, rf, seeds, workers, exec_mode, tickers):
    st = aa.event_hold_state(events, hold) * weight
    tgt = aa.changes_only(st)
    first_ev = events.fillna(0).abs().sum(axis=1)
    first = first_ev[first_ev > 0].index[0]
    tgt = tgt.loc[first:]
    r = bt(panel, tgt, exec_mode, rf=rf)
    rt = bt(panel, tgt, exec_mode, tax=True, rf=rf)
    ew = controls.equal_weight(panel, tickers)
    b = bt(panel, ew, exec_mode, rf=rf)
    btx = bt(panel, ew, exec_mode, tax=True, rf=rf)
    sub = panel.slice(first)
    ev_sub, val_sub = events.loc[first:], valid.loc[first:]
    rand = pool_map(_ctrl_events, [(sub, ev_sub, val_sub, hold, weight, s, exec_mode, rf, first, None)
                                   for s in range(1, seeds + 1)], workers)
    n_ev = int((events.fillna(0) != 0).sum().sum())
    ex = {"trades": r.n_trades, "events": n_ev, "exposure": float(r.gross_exposure.loc[first:].mean()),
          "cost_pa": float(r.cost.loc[first:].sum() / max(len(r.cost.loc[first:]) / 252, 1e-9))}
    row = evaluate(name, r.ret.loc[first:], rf, b.ret.loc[first:], rand,
                   rt.ret_after_liquidation_tax().loc[first:], btx.ret_after_liquidation_tax().loc[first:], ex)
    return row, r.ret.loc[first:]


def run_aa3(seeds, workers):
    p = close_panel(BASKET17)
    p = p.slice("1990-01-01")
    rf = risk_free_daily(p.close.index)
    rows, rets = [], {}
    for both, name in ((False, "AA3-L"), (True, "AA3-LS")):
        ev, val = aa.aa3_events(p.close, both=both)
        ev = ev.loc["1991-02-01":]
        val = val.loc["1991-02-01":]
        row, ret = multi_event_variant(name, p.slice("1991-02-01"), ev, val, 10, 1.0 / 17, rf, seeds, workers,
                                       "close_next", BASKET17)
        rows.append(row)
        rets[name] = ret
    return rows, rets


def run_aa4(seeds, workers):
    data = ohlc(ETF25)
    p = load_panel(ETF25, start="1990-01-01").truncate(END)
    guard(p.close)
    rf = risk_free_daily(p.close.index)
    rows, rets = [], {}
    for both, name in ((False, "AA4-L"), (True, "AA4-LS")):
        ev, val = {}, {}
        for t in ETF25:
            d = data[t]
            e, ok = aa.aa4_events_one(d["High"], d["Low"], d["Close"], both=both)
            ev[t], val[t] = e, ok
        ev = pd.DataFrame(ev).reindex(p.close.index)
        val = pd.DataFrame(val).reindex(p.close.index).fillna(False).astype(bool)
        row, ret = multi_event_variant(name, p, ev, val, 5, 1.0 / 25, rf, seeds, workers, "open", ETF25)
        rows.append(row)
        rets[name] = ret
    return rows, rets


def _aa5_lc_base(st):
    return 1.0 + st.clip(upper=0.0)


def run_aa5(seeds, workers):
    p = spy_panel()
    rf = risk_free_daily(p.close.index)
    rows, rets = [], {}
    c = p.close["SPY"]
    # LS (Haupt)
    e = aa.aa5_events(c).to_frame("SPY")
    val = e.notna()
    st = aa.event_hold_state(e, 2)
    tgt = aa.changes_only(st)
    first = e.index[(e["SPY"].fillna(0) != 0).to_numpy()][0]
    tgt = tgt.loc[first:]
    row, ret = single_asset_variant("AA5-LS", p, tgt, rf, seeds, workers,
                                    extra={"events": int((e["SPY"].fillna(0) != 0).sum())})
    # zusätzliche, nicht registrierte Kontrolle: zufällige Ereignistage gleicher Zahl und Richtung
    info = pool_map(_ctrl_events, [(p.slice(first), e.loc[first:], val.loc[first:], 2, 1.0, s, "open", rf, first, None)
                                   for s in range(1, seeds + 1)], workers)
    info = np.array([x for x in info if np.isfinite(x)])
    row["p_events_info"] = float(np.mean(info >= row["sharpe"] - 1e-12))
    rows.append(row)
    rets["AA5-LS"] = ret
    # LC (Neben)
    e2 = aa.aa5_events(c, lc=True).to_frame("SPY")
    st2 = _aa5_lc_base(aa.event_hold_state(e2, 2))
    tgt2 = aa.changes_only(st2).loc[first:]
    row2, ret2 = single_asset_variant("AA5-LC", p, tgt2, rf, seeds, workers,
                                      extra={"events": int((e2["SPY"].fillna(0) != 0).sum())})
    rows.append(row2)
    rets["AA5-LC"] = ret2
    return rows, rets


def run_aa6(seeds, workers):
    rows, rets, sens = [], {}, []
    d = load_ticker("SPY", start="1993-01-01").loc[:END]
    guard(d)
    bad_years = aa.stale_open_years(d["Open"], d["Close"])
    rf_all = risk_free_daily(d.index)

    def keep(x):
        return x[~x.index.year.isin(bad_years)]

    # Buy&Hold SPY (Engine, 10 bp, wie überall) als Benchmark
    p = spy_panel()
    bh = bt(p, controls.buy_and_hold(p, "SPY"), rf=rf_all)
    bhx = bt(p, controls.buy_and_hold(p, "SPY"), tax=True, rf=rf_all)
    bench = keep(bh.ret.iloc[1:])
    bench_tax = keep(bhx.ret_after_liquidation_tax().iloc[1:])
    for name, col in (("AA6-N", "night"), ("AA6-D", "day")):
        oi = aa.overnight_intraday(d["Open"], d["Close"], AA6_BPS_MAIN)
        ret = keep(oi[col])
        both = keep(oi)
        rng_sr = []
        for s in range(1, seeds + 1):
            pick = np.random.default_rng(s).random(len(both)) < 0.5
            rr = pd.Series(np.where(pick, both["night"], both["day"]), index=both.index)
            rng_sr.append(sharpe_ann(rr, rf_all))
        row = evaluate(name, ret, rf_all, bench, rng_sr, aa.annual_tax(ret), bench_tax,
                       {"trades": int(2 * len(ret)), "exposure": float("nan"), "cost_pa": 2 * AA6_BPS_MAIN / 1e4 * 252,
                        "stale_years": ",".join(map(str, bad_years)) or "-"})
        rows.append(row)
        rets[name] = ret
        for bps in (0.0,) + AA6_BPS_SENS:
            r2 = keep(aa.overnight_intraday(d["Open"], d["Close"], bps)[col])
            s2 = metrics.summarize(r2, rf=rf_all)
            sens.append({"variante": name, "bps": bps, "cagr": s2["cagr"], "sharpe": sharpe_ann(r2, rf_all),
                         "max_dd": s2["max_dd"], "alpha_t_nw": stats.alpha_tstat(r2, bench, rf_all)["t_nw"],
                         "cagr_tax": float((1 + aa.annual_tax(r2)).prod() ** (252 / len(r2)) - 1)})
    # AA6-M: gleichgewichtet über SPY, QQQ, DIA, IWM
    nights, closes = {}, {}
    for t in NIGHT4:
        x = load_ticker(t, start="1993-01-01").loc[:END]
        guard(x)
        nights[t] = aa.overnight_intraday(x["Open"], x["Close"], AA6_BPS_MAIN)
        closes[t] = x["Close"].pct_change()
    nm = keep(pd.DataFrame({t: v["night"] for t, v in nights.items()}).mean(axis=1).dropna())
    dm = keep(pd.DataFrame({t: v["day"] for t, v in nights.items()}).mean(axis=1).dropna())
    bm = keep(pd.DataFrame(closes).mean(axis=1).dropna()) - BPS / 1e4 * 0   # B&H ohne laufende Kosten
    bm = bm.reindex(nm.index)
    rng_sr = []
    for s in range(1, seeds + 1):
        pick = np.random.default_rng(s).random(len(nm)) < 0.5
        rng_sr.append(sharpe_ann(pd.Series(np.where(pick, nm, dm.reindex(nm.index)), index=nm.index), rf_all))
    bm_tax = aa.annual_tax(bm, tf=0.30)    # Näherung: jährliche Besteuerung (für B&H ungünstig, siehe Bericht)
    row = evaluate("AA6-M", nm, rf_all, bm, rng_sr, aa.annual_tax(nm), bench_tax.reindex(nm.index).fillna(0.0),
                   {"trades": int(2 * len(nm) * 4), "exposure": float("nan"), "cost_pa": 2 * AA6_BPS_MAIN / 1e4 * 252,
                    "stale_years": ",".join(map(str, bad_years)) or "-"})
    row["note"] = "K5-Vergleich gegen SPY-B&H nach Steuer"
    rows.append(row)
    rets["AA6-M"] = nm
    pd.DataFrame(sens).to_csv(RESULTS / "AA6_kosten_sensitivitaet.csv", index=False)
    return rows, rets


def run_aa7(seeds, workers):
    rows, rets = [], {}
    p = spy_panel()
    rf = risk_free_daily(p.close.index)
    win = aa.new_moon_window(p.close.index)
    tgt = aa.changes_only(win.astype(float).to_frame("SPY")).loc["1993-03-01":]
    row, ret = single_asset_variant("AA7-S", p, tgt, rf, seeds, workers)
    rows.append(row)
    rets["AA7-S"] = ret
    # Multi: 17 Korb-Märkte, gleichgewichtet über verfügbare Märkte, close_next
    pm = close_panel(BASKET17).slice("1991-02-01")
    rfm = risk_free_daily(pm.close.index)
    me = aa.new_moon_window(pm.close.index)
    avail = pm.close.notna()
    w_on = avail.div(avail.sum(axis=1).where(avail.sum(axis=1) > 0), axis=0).fillna(0.0)
    # Gewichte nur an Monatsenden neu festlegen wäre eine andere Regel; hier: Zustand je Tag, nur Wechsel
    st = w_on.mul(me.astype(float), axis=0)
    st = st.round(6)
    tgt_m = aa.changes_only(st)
    first = tgt_m.index[0]
    r = bt(pm, tgt_m, "close_next", rf=rfm)
    rt = bt(pm, tgt_m, "close_next", tax=True, rf=rfm)
    ew = controls.equal_weight(pm, BASKET17)
    b = bt(pm, ew, "close_next", rf=rfm)
    btx = bt(pm, ew, "close_next", tax=True, rf=rfm)
    wd = tgt_m.reindex(pm.close.index)
    rand = pool_map(_ctrl_rem, [(pm.slice(first), wd, s, "close_next", rfm, first) for s in range(1, seeds + 1)],
                    workers)
    row = evaluate("AA7-M", r.ret.loc[first:], rfm, b.ret.loc[first:], rand,
                   rt.ret_after_liquidation_tax().loc[first:], btx.ret_after_liquidation_tax().loc[first:],
                   {"trades": r.n_trades, "exposure": float(r.gross_exposure.loc[first:].mean()),
                    "cost_pa": float(r.cost.loc[first:].sum() / max(len(r.cost.loc[first:]) / 252, 1e-9))})
    rows.append(row)
    rets["AA7-M"] = r.ret.loc[first:]
    return rows, rets


RUNNERS = {"AA1": run_aa1, "AA2": run_aa2, "AA3": run_aa3, "AA4": run_aa4, "AA5": run_aa5, "AA6": run_aa6,
           "AA7": run_aa7}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=200)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", default="")
    ap.add_argument("--no-ledger", action="store_true")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    which = [x.strip() for x in a.only.split(",") if x.strip()] or list(RUNNERS)
    rows, rets = [], {}
    for h in which:
        t0 = time.time()
        r, x = RUNNERS[h](a.seeds, a.workers)
        rows += r
        rets.update(x)
        print(f"[{h}] fertig in {time.time() - t0:.0f} s")
        pd.DataFrame(rows).to_csv(RESULTS / f"AA_battery_partial{a.tag}.csv", index=False)
    df = pd.DataFrame(rows)

    # Versuchs-Register: alle Varianten eintragen (auch gescheiterte), dann Varianz für die DSR
    if not a.no_ledger:
        for _, r in df.iterrows():
            trials.record_trial(r["hyp"], "anti_algo_battery", r["variante"], float(r["sharpe_daily"]),
                                int(r["n_obs"]), "check_aa_battery 2026-11-30")
    led = trials.load_trials()
    sr_all = list(led["sharpe"].astype(float))
    have = set(zip(led["hypothesis"], led["variant"]))
    sr_all += [float(r["sharpe_daily"]) for _, r in df.iterrows() if (r["hyp"], r["variante"]) not in have]
    var_sr = float(np.var(sr_all, ddof=1))

    dsr = []
    for name in df["variante"]:
        ret = rets[name[2:]].dropna()
        rf = risk_free_daily(ret.index)
        dsr.append(stats.deflated_sharpe(ret, N_TRIALS_TOTAL, var_sr, rf=rf)["dsr"])
    df["dsr"] = dsr
    df["var_sr_trials"] = var_sr

    k1 = df["alpha_t_nw"] >= 2.0
    k2 = df["p_random"] <= 0.05
    k3 = (df[["alpha_t1", "alpha_t2", "alpha_t3"]] > 0).sum(axis=1) >= 2
    k4 = df["dsr"] >= 0.95
    k5 = np.where(df["art"] == "overlay", df["sharpe_tax"] > df["sharpe_bench_tax"], df["excess_tax_ann"] > 0)
    df["haupt"] = df["variante"].str[2:].isin(MAIN)
    df["K1"], df["K2"], df["K3"], df["K4"], df["K5"] = k1, k2, k3, k4, k5
    allk = k1 & k2 & k3 & k4 & pd.Series(k5, index=df.index)
    df["urteil"] = np.where(allk, "bestanden", np.where(k1 & k2, "Hinweis", "widerlegt"))

    # PBO (beschreibend) über alle Varianten, Monatsrenditen auf gemeinsamem Zeitraum
    mon = pd.DataFrame({"H-" + k: (1 + v).resample("ME").prod() - 1 for k, v in rets.items()})
    mon = mon.dropna()
    pbo = stats.pbo_cscv(mon, n_slices=16) if len(mon.columns) >= 3 else {"pbo": float("nan")}
    df["pbo_all_aa"] = pbo.get("pbo", float("nan"))
    df["pbo_months"] = len(mon)

    out = RESULTS / f"AA_battery{a.tag}.csv"
    df.to_csv(out, index=False)
    pd.DataFrame({"H-" + k: v for k, v in rets.items()}).to_csv(RESULTS / f"AA_daily_returns{a.tag}.csv")
    cols = ["variante", "art", "cagr", "sharpe", "max_dd", "sharpe_bench", "alpha_ann", "alpha_t_nw", "p_random",
            "dsr", "sharpe_tax", "sharpe_bench_tax", "K1", "K2", "K3", "K4", "K5", "urteil"]
    with pd.option_context("display.width", 250, "display.max_columns", 40):
        print(df[cols].round(3).to_string(index=False))
    print(f"Varianz Tages-Sharpe über Versuche: {var_sr:.6g}; PBO (alle AA, {len(mon)} Monate): {pbo.get('pbo')}")


if __name__ == "__main__":
    main()
