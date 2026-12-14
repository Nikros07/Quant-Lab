"""H-WF1: einheitlicher Walk-forward-Prüflauf aller registrierten Strategien (Vorab-Festlegung:
results/PREREG_hwf1_wf_alle_2026-11-30.md).

Je Strategie: base + vorab festgelegte Varianten, Folds mit Embargo, Auswahl nur im Training, Messung nur im Test
(`qlab.walkforward`). Die aneinandergehängten Testrenditen (OOS-Reihe) werden gegen SPY bzw. den US-Gesamtmarkt auf
denselben Tagen gemessen: Sharpe-Vorsprung (Bootstrap) und Alpha (Newey-West), Holm über alle Strategien
(`qlab.multitest`), Ulcer/CDaR/Martin (`qlab.riskmetrics`), Bootstrap-MaxDD (`qlab.montecarlo`).

Aufruf (Projektwurzel):
    python scripts/check_hwf1_wf_all.py                  # alle, trägt H-WF1-Versuche ins Register ein
    python scripts/check_hwf1_wf_all.py --ids a,b --no-ledger --tag test
Der Holdout (ab 2023-01-01) wird nie geladen: jedes Panel wird vorher gekürzt, das Skript bricht sonst ab.
"""
from __future__ import annotations

import argparse
import sys
import time
import traceback
from pathlib import Path
from statistics import NormalDist
from typing import Mapping

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from qlab import metrics, montecarlo, multitest, riskmetrics, stats, trials  # noqa: E402
from qlab.walkforward import make_folds, walk_forward  # noqa: E402

IS_END = "2022-12-31"
HOLDOUT_START = pd.Timestamp("2023-01-01")
RESULTS = ROOT / "results"

# Vorab festgelegt (PREREG H-WF1) — nicht ändern
N_FOLDS = 5
TRAIN_RATIO = 0.5
EMBARGO = 21
ANCHORED = True
N_BOOT = 2000
BLOCK = 21
SEED = 23
ALPHA_HOLM = 0.05
Q_BH = 0.10
MC_HORIZON = 2520
MC_PATHS = 5000
SAFE_ULCER_RATIO = 0.5
SAFE_SHARPE_GAP = 0.10
SAFE_P95_MAXDD = 0.25
EDGE_DSR = 0.95


class HoldoutError(RuntimeError):
    pass


def guard_holdout(*series: pd.Series) -> None:
    for s in series:
        if len(s) and pd.Timestamp(s.index.max()) >= HOLDOUT_START:
            raise HoldoutError(f"Daten ab {HOLDOUT_START.date()} gefunden ({s.index.max()}) — Holdout bleibt zu")


def _risk(r: pd.Series) -> dict:
    uw = riskmetrics.drawdown_durations(r)
    return {"ulcer": riskmetrics.ulcer_index(r), "cdar5": riskmetrics.cdar(r, 0.05),
            "martin": riskmetrics.martin_ratio(r), "max_underwater_days": int(uw["days"].max()) if len(uw) else 0}


def monthly_alpha(ret: pd.Series, bench: pd.Series, rf: pd.Series) -> dict:
    """NACHTRAG (nicht Teil der Einstufung): Alpha-t auf Monatsrenditen.

    Grund: Einige French-Strategien buchen Monatsrenditen auf ein Tagesraster (Rendite nur am Monatsende). Gegen eine
    tägliche Benchmark ergibt das ein Beta nahe 0, dann misst der Tages-Alpha-Test fast nur die Rohrendite.
    Monatlich zusammengefasst passt das Raster wieder.
    """
    df = pd.concat([ret, bench, rf], axis=1, join="inner").dropna()
    m = (1.0 + df).groupby(df.index.to_period("M")).prod() - 1.0
    m.index = m.index.to_timestamp("M")
    at = stats.alpha_tstat(m.iloc[:, 0], m.iloc[:, 1], rf=m.iloc[:, 2])
    return {"t_alpha_monthly": at["t_nw"], "beta_monthly": at["beta"], "alpha_ann_monthly": at["alpha_ann"] / 252 * 12}


def evaluate(variants: Mapping[str, pd.Series], bench: pd.Series, rf: pd.Series, *, n_boot: int = N_BOOT,
             mc_paths: int = MC_PATHS) -> dict:
    """Walk-forward + Kennzahlen für EINE Strategie. Rein deterministisch (feste Seeds).

    variants: Name -> Tagesrenditen (kausal, ab erstem Signal), 'base' muss dabei sein.
    bench, rf: Tagesrenditen auf (mindestens) dem Index von 'base'.
    """
    if "base" not in variants:
        raise ValueError("Variante 'base' fehlt")
    base = variants["base"].dropna()
    idx = base.index
    vv = {k: v.reindex(idx) for k, v in variants.items()}
    guard_holdout(base, *vv.values())
    folds = make_folds(idx, n_folds=N_FOLDS, train_ratio=TRAIN_RATIO, anchored=ANCHORED, embargo=EMBARGO)
    wf = walk_forward(vv, folds)
    oos = wf["oos_returns"].dropna()
    guard_holdout(oos)
    b = bench.reindex(oos.index).fillna(0.0)
    rf_o = rf.reindex(oos.index).fillna(0.0)
    s = metrics.summarize(oos, rf_o)
    sb = metrics.summarize(b, rf_o)
    boot = stats.bootstrap_sharpe_diff(oos, b, rf=rf_o, n_boot=n_boot, mean_block=BLOCK, seed=SEED)
    at = stats.alpha_tstat(oos, b, rf=rf_o)
    t = at["t_nw"]
    p_alpha = float(1.0 - NormalDist().cdf(t)) if np.isfinite(t) else float("nan")
    mc = montecarlo.analyse_returns(oos, horizon=MC_HORIZON, n_paths=mc_paths, mean_block=BLOCK, seed=SEED)
    r_s, r_b = _risk(oos), _risk(b)
    ft = wf["folds"].copy()
    ft["train_start"] = [f.train_start for f in folds][:len(ft)]
    ft["test_start"] = [f.test_start for f in folds][:len(ft)]
    ft["test_end"] = [f.test_end for f in folds][:len(ft)]
    row = {
        "n_variants": len(variants), "oos_start": oos.index.min(), "oos_end": oos.index.max(), "oos_days": len(oos),
        "oos_years": s.get("years"), "cagr": s.get("cagr"), "vol": s.get("vol"), "sharpe": s.get("sharpe"),
        "max_dd": s.get("max_dd"), "calmar": s.get("calmar"), "worst_year": s.get("worst_year"),
        **{k: v for k, v in r_s.items()},
        "bench_cagr": sb.get("cagr"), "bench_sharpe": sb.get("sharpe"), "bench_max_dd": sb.get("max_dd"),
        **{f"bench_{k}": v for k, v in r_b.items()},
        "sharpe_diff": boot["sharpe_diff"], "p_sharpe": boot["p_value"],
        "alpha_ann": at["alpha_ann"], "beta": at["beta"], "t_alpha_nw": t, "p_alpha": p_alpha,
        "mc_maxdd_p50": mc["maxdd_p50"], "mc_maxdd_p95": mc["maxdd_p95"], "mc_prob_dd_over_20": mc["prob_dd_over_20"],
        "median_test_rank": wf["median_test_rank"], "decay": wf["decay"],
        "selected": "|".join(str(x) for x in wf["folds"]["selected"]),
        "sr_daily": metrics.sharpe_daily(oos, rf_o),
        **monthly_alpha(oos, b, rf_o),
    }
    return {"row": row, "folds": ft, "oos": oos}


def add_corrections(df: pd.DataFrame) -> pd.DataFrame:
    """Holm (maßgeblich) und BH (Screening) je Testfamilie über alle Zeilen mit gültigem Ergebnis."""
    df = df.copy()
    for fam in ("p_sharpe", "p_alpha"):
        pv = {k: float(v) for k, v in df[fam].items()}
        h = multitest.holm(pv, ALPHA_HOLM)
        bh = multitest.benjamini_hochberg(pv, Q_BH)
        adj = multitest.adjusted_pvalues_holm(pv)
        df[f"{fam}_holm"] = pd.Series(adj)
        df[f"{fam}_holm_sig"] = pd.Series(h)
        df[f"{fam}_bh_sig"] = pd.Series(bh)
    return df


def classify(r: Mapping) -> str:
    """Einstufung nach der Vorab-Festlegung (Edge-Kandidat / Sicherer Halter / kein Vorteil)."""
    def ok(x):
        return x is not None and np.isfinite(x)
    if (bool(r.get("p_sharpe_holm_sig")) and bool(r.get("p_alpha_holm_sig")) and ok(r.get("sharpe"))
            and ok(r.get("bench_sharpe")) and r["sharpe"] > r["bench_sharpe"] and ok(r.get("dsr"))
            and r["dsr"] >= EDGE_DSR):
        return "Edge-Kandidat"
    if (ok(r.get("ulcer")) and ok(r.get("bench_ulcer")) and r["ulcer"] <= SAFE_ULCER_RATIO * r["bench_ulcer"]
            and ok(r.get("sharpe")) and ok(r.get("bench_sharpe")) and r["sharpe"] >= r["bench_sharpe"] - SAFE_SHARPE_GAP
            and ok(r.get("cagr")) and r["cagr"] > 0 and ok(r.get("mc_maxdd_p95")) and r["mc_maxdd_p95"] < SAFE_P95_MAXDD):
        return "Sicherer Halter"
    return "kein Vorteil"


def strategy_variants(mod, end: str = IS_END):
    """Lädt das Panel wie run_all.py, kürzt auf `end`, rechnet alle Varianten (exec open). Rückgabe: dict, rf, causal_msg."""
    from qlab.data import load_panel, risk_free_daily
    from qlab.engine import CostModel, check_causality, run_backtest

    spec = mod.SPEC
    variants = {"base": spec.get("params", {})}
    for vn, vp in (spec.get("variants") or {}).items():
        variants[vn] = {**spec.get("params", {}), **vp}
    panel = mod.load() if hasattr(mod, "load") else load_panel(spec["tickers"], start=spec.get("start", "1993-01-01"))
    panel = panel.truncate(end)
    cost = CostModel(per_ticker_bps=dict(spec.get("cost_bps") or {}), default_bps=5.0)
    rf = risk_free_daily(panel.close.index)
    problems = check_causality(lambda p, _m=mod, _pp=variants["base"]: _m.weights(p, **_pp), panel)
    out, first = {}, None
    for vn, vp in variants.items():
        w = mod.weights(panel, **vp)
        res = run_backtest(panel, w, cost=cost, exec_mode="open", rf=rf)
        f = w.dropna(how="all").index.min()
        if vn == "base":
            first = f
        out[vn] = res.ret
        if vn == "base":
            rf = res.rf
    out = {k: v.loc[first:] for k, v in out.items()}
    return out, rf.loc[first:], "; ".join(problems[:2])


def fmt_pct(x, d=1):
    return "–" if x is None or not np.isfinite(x) else f"{100 * x:.{d}f} %".replace(".", ",")


def fmt_num(x, d=2):
    return "–" if x is None or not np.isfinite(x) else f"{x:.{d}f}".replace(".", ",")


def write_summary(df: pd.DataFrame, missing: list[str], causal_bad: list[str], n_trials: int, path: Path) -> None:
    md = [f"# H-WF1 — Walk-forward aller Strategien (bis {IS_END}, Holdout zu)", ""]
    md.append(f"Vorab-Festlegung: `results/PREREG_hwf1_wf_alle_2026-11-30.md`. {N_FOLDS} Folds, Training wachsend ab "
              f"{int(TRAIN_RATIO * 100)} %, Embargo {EMBARGO} Handelstage, Ausführung zur Eröffnung, Kosten wie SPEC. "
              f"Steuer nicht enthalten. Holm α = {ALPHA_HOLM} je Testfamilie über {len(df)} Strategien, "
              f"BH q = {Q_BH} nur Screening. Versuche im Register (für DSR): {n_trials}.")
    md.append("")
    cnt = df["verdict"].value_counts()
    md.append("**Einstufung:** " + ", ".join(f"{k}: {v}" for k, v in cnt.items()) +
              f". Holm-signifikant F1 (Sharpe-Vorsprung): {int(df['p_sharpe_holm_sig'].sum())}, "
              f"F2 (Alpha): {int(df['p_alpha_holm_sig'].sum())}. BH-Screening F1: {int(df['p_sharpe_bh_sig'].sum())}, "
              f"F2: {int(df['p_alpha_bh_sig'].sum())}.")
    md.append("")
    md.append("## Rangliste nach OOS-Sharpe")
    md.append("")
    md.append("| # | Strategie | Var. | OOS ab | Jahre | CAGR | Sharpe | Bench-Sharpe | MaxDD | Ulcer | Ulcer Bench | CDaR 5 % "
              "| p95 MaxDD (10 J.) | p Sharpe (Holm) | p Alpha (Holm) | DSR | WF-Rang | Rang Martin | Einstufung |")
    md.append("|" + "---|" * 19)
    for i, (k, x) in enumerate(df.iterrows(), start=1):
        md.append("| {i} | {k} | {nv} | {st} | {yr} | {c} | {s} | {bs} | {dd} | {u} | {ub} | {cd} | {mc} | {ps} | {pa} | {dsr} "
                  "| {wr} | {rm} | {v} |".format(
                      i=i, k=k, nv=int(x["n_variants"]), st=str(x["oos_start"])[:7], yr=fmt_num(x["oos_years"], 1),
                      c=fmt_pct(x["cagr"]), s=fmt_num(x["sharpe"]), bs=fmt_num(x["bench_sharpe"]), dd=fmt_pct(x["max_dd"]),
                      u=fmt_pct(x["ulcer"]), ub=fmt_pct(x["bench_ulcer"]), cd=fmt_pct(x["cdar5"]), mc=fmt_pct(x["mc_maxdd_p95"]),
                      ps=fmt_num(x["p_sharpe_holm"], 3), pa=fmt_num(x["p_alpha_holm"], 3), dsr=fmt_num(x["dsr"], 2),
                      wr=fmt_num(x["median_test_rank"], 2) if x["n_variants"] > 1 else "–", rm=int(x["rank_martin"]),
                      v=x["verdict"]))
    md.append("")
    md.append("Spalten: Bench = SPY bzw. US-Gesamtmarkt (French) auf denselben Testtagen. Ulcer/CDaR als Verlusthöhe. "
              "p-Werte einseitig, Holm-korrigiert. WF-Rang = Median-Testrang der im Training gewählten Variante "
              "(1 = beste im Test, 0 = schlechteste, 0,5 = Auswahl bringt nichts).")
    md += ["", "## Nachtrag (nach dem Lauf, nicht Teil der Einstufung): Alpha auf Monatsrenditen", "",
           "Einige French-Strategien buchen Monatsrenditen auf ein Tagesraster. Gegen die tägliche Benchmark ist das "
           "Tages-Beta dann fast 0 und der Alpha-Test misst nur die Rohrendite. Kontrolle mit Monatsrenditen "
           "(Newey-West), für alle Strategien mit Tages-Alpha-t ≥ 2:", "",
           "| Strategie | Tages-Beta | Tages-Alpha-t | Monats-Beta | Monats-Alpha-t | Monats-Alpha p. a. |", "|---|---|---|---|---|---|"]
    for k, x in df[df["t_alpha_nw"] >= 2].sort_values("t_alpha_nw", ascending=False).iterrows():
        md.append(f"| {k} | {fmt_num(x['beta'])} | {fmt_num(x['t_alpha_nw'])} | {fmt_num(x['beta_monthly'])} | "
                  f"{fmt_num(x['t_alpha_monthly'])} | {fmt_pct(x['alpha_ann_monthly'])} |")
    if causal_bad:
        md += ["", "## Kausalitätstest verletzt (nicht in Tests und Rangliste)", ""] + [f"- {c}" for c in causal_bad]
    if missing:
        md += ["", "## Nicht gerechnet", ""] + [f"- {m}" for m in missing]
    path.write_text("\n".join(md) + "\n", encoding="utf-8")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="")
    ap.add_argument("--no-ledger", action="store_true")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    from run_all import build_benchmarks
    from strategies._registry import discover

    t0 = time.time()
    mods = discover()
    ids = [i for i in args.ids.split(",") if i] or sorted(mods)
    benches, _, _ = build_benchmarks(IS_END, "open")
    spy, mkt = benches["SPY"].ret, benches["MKT"].ret
    guard_holdout(spy, mkt)
    rows, fold_rows, missing, causal_bad = {}, [], [], []
    oos_store, rf_store = {}, {}
    for sid in ids:
        try:
            vv, rf, cmsg = strategy_variants(mods[sid])
            first = vv["base"].dropna().index.min()
            bench, bn = (spy, "SPY") if first >= pd.Timestamp("1993-03-01") else (mkt, "MKT")
            # Benchmark-Wahl wie run_all nach Strategiebeginn; OOS beginnt später, Wahl bleibt
            ev = evaluate(vv, bench, rf)
            row = {"id": sid, "family": mods[sid].SPEC.get("family", ""), "bench": bn, "causal_msg": cmsg, **ev["row"]}
            if cmsg:
                causal_bad.append(f"{sid}: {cmsg}")
                print(f"  !! {sid}: Kausalität verletzt -> {cmsg}")
                continue
            rows[sid] = row
            oos_store[sid], rf_store[sid] = ev["oos"], rf
            ft = ev["folds"].copy()
            ft.insert(0, "id", sid)
            fold_rows.append(ft)
            print(f"  ok  {sid}: OOS-Sharpe {row['sharpe']:.2f} vs {bn} {row['bench_sharpe']:.2f}, "
                  f"Ulcer {row['ulcer']:.3f} vs {row['bench_ulcer']:.3f}")
        except HoldoutError:
            raise
        except Exception as exc:
            missing.append(f"{sid}: {type(exc).__name__}: {str(exc)[:160]}")
            print(f"  FEHLER {sid}: {exc}")
            traceback.print_exc(limit=1)
    if not rows:
        print("keine Ergebnisse")
        return
    df = pd.DataFrame.from_dict(rows, orient="index")
    if not args.no_ledger:
        for sid, r in rows.items():
            if np.isfinite(r["sr_daily"]):
                trials.record_trial("H-WF1", sid, "wf_oos", float(r["sr_daily"]), int(r["oos_days"]), "wf_all")
    n_tr, var_tr = trials.n_trials(), trials.sharpe_variance()
    df = add_corrections(df)
    df["dsr"] = [stats.deflated_sharpe(oos_store[k], n_tr, var_tr, rf=rf_store[k])["dsr"] for k in df.index]
    df["verdict"] = [classify(r) for _, r in df.iterrows()]
    df["rank_martin"] = df["martin"].rank(ascending=False, method="min").fillna(len(df)).astype(int)
    df["rank_ulcer"] = df["ulcer"].rank(ascending=True, method="min").fillna(len(df)).astype(int)
    df = df.sort_values("sharpe", ascending=False)
    tag = f"_{args.tag}" if args.tag else ""
    df.to_csv(RESULTS / f"HWF1_wf_all{tag}.csv", index_label="key")
    if fold_rows:
        pd.concat(fold_rows).to_csv(RESULTS / f"HWF1_wf_folds{tag}.csv", index=False)
    write_summary(df, missing, causal_bad, n_tr, RESULTS / f"SUMMARY_hwf1_wf_all{tag}.md")
    print(f"\nfertig in {(time.time() - t0) / 60:.1f} min; Einstufung: {df['verdict'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
