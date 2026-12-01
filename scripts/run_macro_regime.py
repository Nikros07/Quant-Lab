"""H-MA1..3: Makro-Regime-Allokation, genetische Optimierung nur im Trainingsfenster, Walk-forward, Prüfstand.

Aufruf:  python scripts/run_macro_regime.py            (Entwicklungszeit bis 2022-12-30, Holdout bleibt zu)
         python scripts/run_macro_regime.py --final    (öffnet den Holdout ab 2023; NUR wenn H-MA3 bestanden,
                                                        wird in results/holdout_log.json protokolliert)
Vorab-Festlegung: docs/HYPOTHESEN.md, Block H-MA (eingetragen vor diesem Skript).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from qlab.controls import equal_weight, fixed_mix, random_exposure_matched  # noqa: E402
from qlab.data import Panel, load_ticker, risk_free_daily  # noqa: E402
from qlab.engine import CostModel, TaxModel, run_backtest  # noqa: E402
from qlab.genetic_macro import key_of, optimise  # noqa: E402
from qlab.metrics import sharpe_daily, summarize  # noqa: E402
from qlab.montecarlo import analyse_returns  # noqa: E402
from qlab.stats import bootstrap_sharpe_diff, deflated_sharpe, pbo_cscv  # noqa: E402
from qlab.trials import record_trial  # noqa: E402
from qlab.walkforward import make_folds  # noqa: E402
from strategies import _macro_regime as mr  # noqa: E402

RES = ROOT / "results"
DEV_END = "2022-12-30"
TRADE_START = "2007-01-01"
SEED = 20261130
POP, GENS = 40, 15
MODELS = {
    "A_makro_trend": {},
    "B_nur_trend": {**{f"w_{f}": 0.0 for f in mr.MACRO}, "w_trend": 1.0},
    "C_nur_makro": {"w_trend": 0.0},
}


def load(final: bool) -> Panel:
    closes, opens = {}, {}
    for t in mr.ALL_TICKERS:
        df = load_ticker(t, start="2002-01-01")
        closes[t], opens[t] = df["Close"], df["Open"]
    idx = closes["SPY"].index
    idx = idx[idx >= "2002-08-01"]
    if not final:
        idx = idx[idx <= DEV_END]
    close = pd.DataFrame({t: s.reindex(idx) for t, s in closes.items()})
    open_ = pd.DataFrame({t: s.reindex(idx) for t, s in opens.items()})
    return Panel(open_, close)


def ga_for(model_fixed: dict, fitness_window, prep, fe, rf, seed: int, seeds=()):
    genes = [g for g in mr.GENES if g.name not in model_fixed]

    def full(g: dict) -> dict:
        return {**g, **model_fixed}

    def fit(g: dict) -> float:
        r = fe.returns(mr.target_weights(prep, full(g))).loc[fitness_window[0]:fitness_window[1]]
        return mr.sharpe_ann(r, rf)

    sd = [{k: v for k, v in s.items() if k not in model_fixed} for s in seeds]
    res = optimise(genes, fit, pop_size=POP, generations=GENS, seed=seed, seeds=sd)
    return res, genes, full


def stitch(prep, chosen: list[tuple], idx: pd.DatetimeIndex) -> pd.DataFrame:
    """Zielgewichte der je Fold gewählten Genome, jeweils nur für Entscheidungen, die in ihr Testfenster wirken.

    Fold i übernimmt Signale ab dem letzten Monatsende VOR seinem Teststart bis vor das entsprechende
    Monatsende des nächsten Folds. Die Auswahl des Genoms nutzte nur Renditen bis Trainingsende.
    """
    parts = []
    d = prep.dates
    for i, (fold, genome) in enumerate(chosen):
        tw = mr.target_weights(prep, genome)
        lo = d[d < fold.test_start].max()
        if i + 1 < len(chosen):
            hi = d[d < chosen[i + 1][0].test_start].max()
            parts.append(tw[(tw.index >= lo) & (tw.index < hi)])
        else:
            parts.append(tw[(tw.index >= lo) & (tw.index <= fold.test_end)])
    return pd.concat(parts)


def engine(panel: Panel, target: pd.DataFrame, start, end, rf, tax=True):
    p = Panel(panel.open[mr.TRADED], panel.close[mr.TRADED])
    return run_backtest(p, target.reindex(columns=mr.TRADED), cost=CostModel(default_bps=5.0), exec_mode="open",
                        rf=rf, start=start, end=end, tax=TaxModel() if tax else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--seed-offset", type=int, default=0)
    ap.add_argument("--quick", action="store_true", help="kleiner GA für Rauchtest")
    args = ap.parse_args()
    global POP, GENS, SEED
    SEED += 1000 * args.seed_offset
    if args.quick:
        POP, GENS = 10, 2
    t0 = time.time()
    panel = load(args.final)
    idx = panel.close.index
    rf = risk_free_daily(idx)
    prep = mr.prepare(panel)
    fe = mr.FastEval(panel.close, rf, bps=5.0)
    dev_idx = idx[(idx >= TRADE_START) & (idx <= DEV_END)]
    folds = make_folds(dev_idx, n_folds=4, train_ratio=0.5, anchored=True)
    for f in folds:
        print(f)

    all_keys: set = set()
    fold_rows, chosen_by_model, ga_sharpes = [], {}, []
    for mi, (mname, fixed) in enumerate(MODELS.items()):
        chosen = []
        for f in folds:
            seeds = [mr.FIXED_TREND] if mname != "C_nur_makro" else []
            res, genes, full = ga_for(fixed, (f.train_start, f.train_end), prep, fe, rf,
                                      seed=SEED + 100 * mi + f.index, seeds=seeds)
            all_keys |= {(mname,) + k for k in res.history}
            best = full(res.best)
            # Test-Rang der Wahl in der Endpopulation (verschiedene Genome)
            uniq = {}
            for g in res.population:
                uniq.setdefault(key_of(g, genes), full(g))
            te = {k: mr.sharpe_ann(fe.returns(mr.target_weights(prep, g)).loc[f.test_start:f.test_end], rf)
                  for k, g in uniq.items()}
            bk = key_of(res.best, genes)
            others = [v for k, v in te.items() if k != bk]
            rank = float(np.mean([te[bk] > v for v in others])) if others else np.nan
            fold_rows.append({"model": mname, "fold": f.index, "train": f"{f.train_start:%Y-%m}..{f.train_end:%Y-%m}",
                              "test": f"{f.test_start:%Y-%m}..{f.test_end:%Y-%m}", "train_sharpe": res.best_fitness,
                              "test_sharpe": te[bk], "test_rank_in_pop": rank, "n_evaluated": res.n_evaluated,
                              "genome": json.dumps(best)})
            chosen.append((f, best))
            print(f"{mname} fold {f.index}: train {res.best_fitness:.2f} test {te[bk]:.2f} rank {rank:.2f} "
                  f"({res.n_evaluated} Genome, {time.time() - t0:.0f}s)", flush=True)
        chosen_by_model[mname] = chosen

    # Volle Entwicklungszeit: GA für Modell A (Kandidat für Betrieb) + Streuung/PBO-Stichprobe
    resA, genesA, fullA = ga_for({}, (dev_idx[0], dev_idx[-1]), prep, fe, rf, seed=SEED + 999, seeds=[mr.FIXED_TREND])
    all_keys |= {("A_full",) + k for k in resA.history}
    hist_keys = list(resA.history)
    rng = np.random.default_rng(SEED)
    sample = [hist_keys[i] for i in rng.choice(len(hist_keys), size=min(50, len(hist_keys)), replace=False)]
    mat = {}
    for k in sample:
        g = dict(zip([g.name for g in genesA], k))
        mat[str(k)] = fe.returns(mr.target_weights(prep, g)).loc[dev_idx[0]:dev_idx[-1]]
    mat = pd.DataFrame(mat)
    pbo = pbo_cscv(mat, n_slices=16)
    sr_daily = mat.apply(lambda c: sharpe_daily(c - rf.reindex(c.index).fillna(0.0)))
    var_sr = float(np.var(sr_daily, ddof=1))
    n_trials = len(all_keys) + 1  # + fester Trendfilter

    # OOS über Engine (Eröffnung, 5 bp, Steuer)
    oos_start = folds[0].test_start
    oos_end = folds[-1].test_end
    eng_start = prep.dates[prep.dates < oos_start].max()
    out, rets, targets = {}, {}, {}
    for mname, chosen in chosen_by_model.items():
        tgt = stitch(prep, chosen, idx)
        targets[mname] = tgt
        for tax in (False, True):
            r = engine(panel, tgt, eng_start, oos_end, rf, tax=tax)
            rr = r.ret_after_liquidation_tax() if tax else r.ret
            rets[(mname, tax)] = rr.loc[oos_start:]
            out[(mname, tax)] = (r, rr.loc[oos_start:])
    tp = Panel(panel.open[mr.TRADED], panel.close[mr.TRADED])
    ctrl_targets = {
        "fester_trendfilter": mr.target_weights(prep, mr.FIXED_TREND),
        "SPY_buy_hold": pd.DataFrame({"SPY": [1.0]}, index=[eng_start]),
        "60_40_SPY_IEF": fixed_mix(tp, {"SPY": 0.6, "IEF": 0.4}),
        "gleichgewicht_8": equal_weight(tp, mr.TRADED),
    }
    for cname, tgt in ctrl_targets.items():
        for tax in (False, True):
            r = engine(panel, tgt, eng_start, oos_end, rf, tax=tax)
            rr = r.ret_after_liquidation_tax() if tax else r.ret
            rets[(cname, tax)] = rr.loc[oos_start:]
            out[(cname, tax)] = (r, rr.loc[oos_start:])

    rows = []
    spy = rets[("SPY_buy_hold", True)]
    for (name, tax), (r, rr) in out.items():
        s = summarize(rr, rf=rf, turnover=r.turnover.loc[oos_start:], bench=spy, exposure=r.gross_exposure)
        rows.append({"strategie": name, "steuer": tax, **{k: s.get(k) for k in
                     ("cagr", "vol", "sharpe", "max_dd", "calmar", "worst_year", "turnover_per_year", "avg_gross", "beta")}})
    table = pd.DataFrame(rows)

    # Zufallskontrollen: gleiche Investitionsquote/Wechsel wie A, zufällige Termine
    tA = targets["A_makro_trend"].reindex(idx[(idx >= eng_start) & (idx <= oos_end)])
    rnd_sh = []
    for s in range(100):
        rt = random_exposure_matched(tA, seed=s)
        r = engine(panel, rt, eng_start, oos_end, rf, tax=True)
        rnd_sh.append(sharpe_daily((r.ret_after_liquidation_tax().loc[oos_start:] - rf.loc[oos_start:oos_end])) * np.sqrt(252))
    rnd_sh = np.array(rnd_sh)

    A, B = rets[("A_makro_trend", True)], rets[("B_nur_trend", True)]
    C, FIX = rets[("C_nur_makro", True)], rets[("fester_trendfilter", True)]
    shA = mr.sharpe_ann(A, rf)
    stats = {
        "laufzeit_s": round(time.time() - t0, 1),
        "oos": f"{oos_start:%Y-%m-%d}..{oos_end:%Y-%m-%d}",
        "n_trials_genome": n_trials, "var_sr_daily": var_sr,
        "dsr_A": deflated_sharpe(A, n_trials, var_sr, rf=rf),
        "pbo_A_dev": pbo,
        "boot_A_vs_B": bootstrap_sharpe_diff(A, B, rf, seed=1),
        "boot_A_vs_SPY": bootstrap_sharpe_diff(A, spy, rf, seed=2),
        "boot_A_vs_fix": bootstrap_sharpe_diff(A, FIX, rf, seed=3),
        "boot_C_vs_B": bootstrap_sharpe_diff(C, B, rf, seed=4),
        "random_sharpe_p50": float(np.median(rnd_sh)), "random_sharpe_p95": float(np.percentile(rnd_sh, 95)),
        "p_random": float(np.mean(rnd_sh >= shA)),
        "mc_A": analyse_returns(A, horizon=2520, n_paths=2000, seed=0, allow_holdout=args.final),
        "mc_SPY": analyse_returns(spy, horizon=2520, n_paths=2000, seed=0, allow_holdout=args.final),
        "full_dev_A_best": fullA(resA.best), "full_dev_A_train_sharpe": resA.best_fitness,
    }
    fr = pd.DataFrame(fold_rows)
    ranks_ok = fr[fr.model == "A_makro_trend"]["test_rank_in_pop"].gt(0.5).sum()
    shB, shFIX = mr.sharpe_ann(B, rf), mr.sharpe_ann(FIX, rf)
    shSPY = mr.sharpe_ann(spy, rf)
    ddA = float(((1 + A).cumprod() / (1 + A).cumprod().cummax() - 1).min())
    ddS = float(((1 + spy).cumprod() / (1 + spy).cumprod().cummax() - 1).min())
    verdict = {
        "H-MA1": bool(shA > shB and stats["boot_A_vs_B"]["p_value"] < 0.05),
        "H-MA2": bool(shA > shFIX and ranks_ok >= 3),
        "H-MA3_edge": bool(stats["dsr_A"]["dsr"] >= 0.95 and (pbo.get("pbo", 1) or 1) < 0.3 and shA > shSPY),
        "H-MA3_sicher": bool(abs(ddA) <= 0.6 * abs(ddS) and shA >= shSPY - 0.1 and stats["mc_A"]["maxdd_p95"] < 0.25),
    }
    stats["verdict"] = verdict
    stats["sharpe_nach_steuer"] = {"A": shA, "B": shB, "C": mr.sharpe_ann(C, rf), "fix": shFIX, "SPY": shSPY}
    stats["maxdd_nach_steuer"] = {"A": ddA, "SPY": ddS}
    stats["ranks_ok_A"] = int(ranks_ok)

    tag = "final" if args.final else "dev"
    if args.seed_offset:
        tag += f"_s{args.seed_offset}"
    if args.quick:
        tag += "_quick"
    fr.to_csv(RES / f"H-MA_folds_{tag}.csv", index=False)
    table.to_csv(RES / f"H-MA_oos_{tag}.csv", index=False)
    pd.DataFrame({k[0] + ("_steuer" if k[1] else ""): v for k, v in rets.items()}).to_csv(RES / f"H-MA_oos_returns_{tag}.csv")
    (RES / f"H-MA_stats_{tag}.json").write_text(json.dumps(stats, indent=2, default=str), encoding="utf-8")
    if not args.quick:
        for _, row in fr.iterrows():
            record_trial("H-MA", row["model"], f"fold{row['fold']}_ga_best_s{args.seed_offset}", float(row["test_sharpe"]) / np.sqrt(252),
                         int(len(dev_idx)), "scripts/run_macro_regime.py")
        record_trial("H-MA", "fester_trendfilter", f"L10_k5", shFIX / np.sqrt(252), len(FIX), "scripts/run_macro_regime.py")
    if args.final:
        log = RES / "holdout_log.json"
        entries = json.loads(log.read_text(encoding="utf-8"))
        entries.append({"opened_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "ids": "H-MA_macro_regime", "exec": "open"})
        log.write_text(json.dumps(entries, indent=2), encoding="utf-8")
    print(table.round(3).to_string())
    print(json.dumps({k: stats[k] for k in ("verdict", "sharpe_nach_steuer", "maxdd_nach_steuer", "n_trials_genome",
                                             "p_random", "ranks_ok_A")}, indent=1, default=str))
    print("DSR", stats["dsr_A"], "PBO", pbo)
    print("boot A-B", stats["boot_A_vs_B"], "\nboot A-SPY", stats["boot_A_vs_SPY"])
    print("mc_A p95", stats["mc_A"]["maxdd_p95"], "mc_SPY p95", stats["mc_SPY"]["maxdd_p95"])
    print(f"fertig in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
