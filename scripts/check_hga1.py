"""H-GA1: genetische Optimierung der Intraday-Guide-Familie auf 1h, Walk-forward, Kontrollen (Vorab-Eintrag: docs/HYPOTHESEN.md Block H-GA).

Stufen (wiederaufnehmbar, Cache je Genom auf der Platte):
  python scripts/check_hga1.py --stage ga       # 4 Folds x 5 Seeds GA (Training)
  python scripts/check_hga1.py --stage rs       # K4 gleich großes Zufalls-Suchen
  python scripts/check_hga1.py --stage k3       # K3 200 Zufalls-Genome
  python scripts/check_hga1.py --stage report   # Auswertung, SUMMARY, Register
Der Holdout (ab 2026-08-21) wird nie gelesen.
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from qlab import igga  # noqa: E402
from qlab.genetic import run_ga  # noqa: E402

BARS = ROOT / "results" / "ga" / "bars_1h"
OUT = ROOT / "results" / "ga"
CACHE_DIR = Path("/tmp/ga/cache")
N_SEEDS = 5
POP, GENS = 40, 20
_G: dict = {}


def _init():
    cfg = igga.load_config()
    bars = igga.load_bars(BARS)
    _G["cache"] = igga.GenomeCache(CACHE_DIR, bars, cfg)


def _ga_task(args):
    f, seed = args
    out = OUT / f"ga_f{f}_s{seed}.json"
    if out.exists():
        return json.loads(out.read_text())
    ts, te = igga.folds()[f][:2]
    fit = igga.make_fitness(_G["cache"], ts, te)
    res = run_ga(igga.GRID, fit, pop=POP, gens=GENS, seed=1000 * f + seed)
    d = {"fold": f, "seed": seed, "best": list(res.best), "fitness": res.best_fitness, "n_unique": len(res.history),
         "generations": res.generations}
    out.write_text(json.dumps(d))
    return d


def _rs_task(args):
    f, rep, n = args
    out = OUT / f"rs_f{f}_r{rep}.json"
    if out.exists():
        return json.loads(out.read_text())
    ts, te = igga.folds()[f][:2]
    fit = igga.make_fitness(_G["cache"], ts, te)
    rng = np.random.default_rng(777_000 + 100 * f + rep)
    best, bf = None, -math.inf
    for _ in range(n):
        k = igga.random_genome(rng)
        v = fit(igga.genome_from_key(k))
        if v > bf or best is None:
            best, bf = k, v
    d = {"fold": f, "rep": rep, "n": n, "best": list(best), "fitness": bf}
    out.write_text(json.dumps(d))
    return d


def _k3_task(i):
    rng = np.random.default_rng(555_000 + i)
    k = igga.random_genome(rng)
    _G["cache"].get(k)
    return list(k)


def stage_ga():
    tasks = [(f, s) for f in range(4) for s in range(N_SEEDS)]
    with mp.Pool(4, initializer=_init) as pool:
        for d in pool.imap_unordered(_ga_task, tasks):
            print("GA", d["fold"], d["seed"], round(d["fitness"], 4), d["n_unique"], flush=True)


def stage_rs():
    tasks = []
    for f in range(4):
        ns = [json.loads((OUT / f"ga_f{f}_s{s}.json").read_text())["n_unique"] for s in range(N_SEEDS)]
        n = int(round(np.mean(ns)))
        tasks += [(f, r, n) for r in range(N_SEEDS)]
    with mp.Pool(4, initializer=_init) as pool:
        for d in pool.imap_unordered(_rs_task, tasks):
            print("RS", d["fold"], d["rep"], round(d["fitness"], 4), flush=True)


def stage_k3():
    with mp.Pool(4, initializer=_init) as pool:
        keys = pool.map(_k3_task, range(200))
    (OUT / "k3_keys.json").write_text(json.dumps(keys))
    print("K3 fertig", len(keys))


# ----------------------------------------------------------------------------------------------------------------------
def pooled_test(cache, keys_per_fold, spread_mult=1.0):
    """Gepoolte Testfenster-Trades für ein Genom je Fold; gibt (Trades, R, je Fold R-Listen)."""
    parts, rs, per = [], [], []
    for f, k in enumerate(keys_per_fold):
        _, _, ts, te = igga.folds()[f]
        tr = igga.window(cache.get(tuple(k)), ts, te)
        r = igga.net_r(tr, spread_mult=spread_mult)
        parts.append(tr), rs.append(r), per.append(r)
    return pd.concat(parts), pd.concat(rs), per


def const_keys(g):
    return [igga.genome_key(g)] * 4


def stage_report():
    from qlab.stats import deflated_sharpe, pbo_cscv
    from qlab.trials import load_trials, n_trials, record_trial
    cache = igga.GenomeCache(CACHE_DIR, igga.load_bars(BARS), igga.load_config())
    F = igga.folds()
    days = pd.bdate_range(F[0][2].tz_localize(None).normalize(), (F[-1][3] - pd.Timedelta(days=1)).tz_localize(None).normalize())
    test_days = pd.DatetimeIndex([d for d in days if any(F[f][2].tz_localize(None) <= d < F[f][3].tz_localize(None) for f in range(4))])

    ga = {(f, s): json.loads((OUT / f"ga_f{f}_s{s}.json").read_text()) for f in range(4) for s in range(N_SEEDS)}
    rs = {(f, r): json.loads((OUT / f"rs_f{f}_r{r}.json").read_text()) for f in range(4) for r in range(N_SEEDS)}
    k3 = json.loads((OUT / "k3_keys.json").read_text())

    # Auswahl je Fold: bestes Training-Fitness über die 5 Seeds
    sel = []
    for f in range(4):
        best = max((ga[(f, s)] for s in range(N_SEEDS)), key=lambda d: d["fitness"])
        sel.append(best)
    sel_keys = [tuple(d["best"]) for d in sel]
    tr_ga, r_ga, per_ga = pooled_test(cache, sel_keys)
    r_ga2 = igga.net_r(tr_ga, spread_mult=2.0)
    st = igga.stats_r(r_ga)
    fold_rows = []
    for f in range(4):
        s = igga.stats_r(per_ga[f])
        trn = igga.window(cache.get(sel_keys[f]), *F[f][:2])
        fold_rows.append((f + 1, igga.genome_from_key(sel_keys[f]), sel[f]["fitness"], len(trn), s))

    # Seed-weise (Fairness gegenüber K4)
    ga_seed_means = []
    for s in range(N_SEEDS):
        _, r, _ = pooled_test(cache, [tuple(ga[(f, s)]["best"]) for f in range(4)])
        ga_seed_means.append(float(r.mean()))
    rs_means = []
    for rp in range(N_SEEDS):
        _, r, _ = pooled_test(cache, [tuple(rs[(f, rp)]["best"]) for f in range(4)])
        rs_means.append(float(r.mean()))
    # K1, K2
    k_rows = {}
    for name, g in (("K1 Guide A (1h)", igga.GENOME_A), ("K2 Full-B-nah (1h)", igga.GENOME_B)):
        tr, r, per = pooled_test(cache, const_keys(g))
        k_rows[name] = (igga.stats_r(r), [igga.stats_r(p)["mean"] for p in per])
    # K3
    k3_means = []
    for k in k3:
        _, r, _ = pooled_test(cache, [tuple(k)] * 4)
        k3_means.append(float(r.mean()) if len(r) else float("nan"))
    k3_means = np.array(k3_means)
    pct = float((k3_means[np.isfinite(k3_means)] < st["mean"]).mean() * 100)

    # DSR: n_trials = Register + alle bewerteten Genome; Streuung = Tages-Sharpe über alle Genome (Zeit vor Holdout)
    all_files = list(CACHE_DIR.glob("*.pkl"))
    n_gen = len(all_files)
    import pickle
    full_days = pd.bdate_range("2025-01-06", "2026-08-20")
    srs = []
    for fp in all_files:
        tr = pickle.load(open(fp, "rb"))
        tr = igga.window(tr, F[0][0], igga.HOLDOUT_START)
        if len(tr) < 30:
            continue
        d = igga.daily_r(tr, igga.net_r(tr), full_days)
        sd = d.std(ddof=1)
        if sd > 0:
            srs.append(d.mean() / sd)
    var_sr = float(np.var(srs, ddof=1)) if len(srs) > 2 else 0.0005
    n_tr = n_trials() + n_gen
    d_test = igga.daily_r(tr_ga, r_ga, test_days)
    dsr = deflated_sharpe(d_test, n_tr, var_sr)

    # K5 PBO über die 64 besten Genome (Training-Fitness über die ganze Vor-Holdout-Zeit, aus den GA-Historien: Endgenome aller Läufe + Zufallsgenome)
    pool_keys = {tuple(d["best"]) for d in ga.values()} | {tuple(d["best"]) for d in rs.values()}
    ranked = sorted(pool_keys, key=lambda k: -igga.fitness_from(igga.window(cache.get(k), F[0][0], igga.HOLDOUT_START), 1))
    top = ranked[:64]
    mat = {}
    for k in top:
        tr = igga.window(cache.get(k), F[0][0], igga.HOLDOUT_START)
        mat[str(k)] = igga.daily_r(tr, igga.net_r(tr), full_days)
    pbo = pbo_cscv(pd.DataFrame(mat), n_slices=16) if len(top) >= 3 else {"pbo": float("nan")}

    # Kriterien
    folds_pos = sum(1 for _, _, _, _, s in fold_rows if s["mean"] > 0)
    c1 = st["mean"] >= 0.10 and st["t"] >= 2
    c2 = folds_pos >= 3
    c3 = pct >= 95 and st["mean"] > float(np.median(rs_means))
    c4 = float(r_ga2.mean()) > 0
    c5 = dsr["dsr"] >= 0.90
    c6 = pbo["pbo"] <= 0.30
    if all([c1, c2, c3, c4, c5, c6]):
        verdict = "BESTANDEN (Holdout darf einmal geöffnet werden, nur mit Evelins Freigabe)"
    elif c1 and c2 and c3:
        verdict = "BEOBACHTEN"
    else:
        verdict = "VERWORFEN"

    L = []
    L.append("# H-GA1 Ergebnis (genetische Optimierung Guide-Familie, 1h, Walk-forward)\n")
    L.append(f"Daten: Yahoo 1h, 3 Symbole, bis 2026-12-21 (Holdout ab 2026-08-21 nicht gelesen). Genome bewertet: {n_gen}. "
             f"n_trials für DSR = Register {n_trials()} + Genome = {n_tr}, Streuung Tages-Sharpe über Genome {var_sr:.5f}.\n")
    L.append("## Auswahl je Fold (bestes Training-Fitness über 5 Seeds) und Testfenster\n")
    L.append("| Fold | Genom | Fitness Training | Trades Training | Trades Test | Mittel-R Test | t |")
    L.append("|---|---|---|---|---|---|---|")
    for f, g, fit, ntr, s in fold_rows:
        L.append(f"| F{f} | {json.dumps(g)} | {fit:+.3f} | {ntr} | {s['n']} | {s['mean']:+.3f} | {s['t']:.2f} |")
    L.append(f"\n**GA gepoolt Test:** n = {st['n']}, Mittel-R {st['mean']:+.3f}, t {st['t']:.2f}, Trefferquote {st.get('hit', float('nan')):.0%}; "
             f"bei doppeltem Spread {float(r_ga2.mean()):+.3f}; DSR {dsr['dsr']:.3f} (Tages-Sharpe ann. {dsr['sr_annual']:.2f}, Schwelle {dsr['sr0_annual']:.2f}).\n")
    L.append("## Kontrollen (gleiche Testfenster, gepoolt)\n")
    L.append("| Kontrolle | Trades | Mittel-R | t | Mittel-R je Fold |")
    L.append("|---|---|---|---|---|")
    for name, (s, pf) in k_rows.items():
        L.append(f"| {name} | {s['n']} | {s['mean']:+.3f} | {s['t']:.2f} | {', '.join(f'{x:+.3f}' for x in pf)} |")
    L.append(f"| K3 200 Zufalls-Genome (Median / 5 % / 95 %) | | {np.nanmedian(k3_means):+.3f} / {np.nanpercentile(k3_means, 5):+.3f} / {np.nanpercentile(k3_means, 95):+.3f} | | GA-Perzentil {pct:.0f} |")
    L.append(f"| K4 Zufalls-Suchen gleiche Zahl Genome, 5 Wiederholungen | | Median {np.median(rs_means):+.3f} (alle: {', '.join(f'{x:+.3f}' for x in rs_means)}) | | |")
    L.append(f"| GA je Seed einzeln (fairer Vergleich zu K4) | | Median {np.median(ga_seed_means):+.3f} (alle: {', '.join(f'{x:+.3f}' for x in ga_seed_means)}) | | |")
    L.append(f"| K5 PBO (CSCV, {len(top)} Genome) | | {pbo['pbo']:.2f} | | |\n")
    L.append("## Kriterien\n")
    L.append(f"(1) Mittel-R ≥ +0,10 und t ≥ 2: {'ja' if c1 else 'nein'} ({st['mean']:+.3f}, t {st['t']:.2f}); (2) ≥ 3 von 4 Folds > 0: {'ja' if c2 else 'nein'} ({folds_pos}/4); "
             f"(3) ≥ 95. Perzentil der Zufalls-Genome UND über K4-Median: {'ja' if c3 else 'nein'} (Perzentil {pct:.0f}, K4 {np.median(rs_means):+.3f}); (4) doppelter Spread > 0: {'ja' if c4 else 'nein'}; "
             f"(5) DSR ≥ 0,90: {'ja' if c5 else 'nein'} ({dsr['dsr']:.3f}); (6) PBO ≤ 0,30: {'ja' if c6 else 'nein'} ({pbo['pbo']:.2f}).\n")
    L.append(f"**Urteil: {verdict}**\n")
    (OUT / "SUMMARY_hga1.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))

    # Register: 4 Fold-Auswahlen, K1, K2, Sammelzeile
    for f in range(4):
        trn = igga.window(cache.get(sel_keys[f]), *F[f][:2])
        d = igga.daily_r(trn, igga.net_r(trn), pd.bdate_range(F[f][0].tz_localize(None), F[f][1].tz_localize(None) - pd.Timedelta(days=1)))
        record_trial("H-GA1", "ig_ga_1h", f"fold{f + 1}_auswahl", float(d.mean() / d.std(ddof=1)), len(d), "check_hga1 2026-12-21")
    for name, g in (("K1_A", igga.GENOME_A), ("K2_B", igga.GENOME_B)):
        tr, r, _ = pooled_test(cache, const_keys(g))
        d = igga.daily_r(tr, r, test_days)
        record_trial("H-GA1", "ig_ga_1h", name, float(d.mean() / d.std(ddof=1)), len(d), "check_hga1 2026-12-21")
    record_trial("H-GA1", "ig_ga_1h", f"suchraum_{n_gen}_genome", float(np.mean(srs)) if srs else 0.0, len(full_days), "check_hga1 2026-12-21")
    (OUT / "hga1_result.json").write_text(json.dumps({"verdict": verdict, "pooled": st, "dsr": dsr["dsr"], "pbo": pbo["pbo"],
        "pct_k3": pct, "k4_median": float(np.median(rs_means)), "n_genomes": n_gen, "selected": [igga.genome_from_key(k) for k in sel_keys]}, indent=1, default=float))


def _cand_task(seed):
    out = OUT / f"cand_s{seed}.json"
    if out.exists():
        return json.loads(out.read_text())
    ts, te = igga.folds()[0][0], igga.HOLDOUT_START
    fit = igga.make_fitness(_G["cache"], ts, te, min_trades=150)
    res = run_ga(igga.GRID, fit, pop=POP, gens=GENS, seed=424_242 + seed)
    top = sorted(res.history.items(), key=lambda kv: -kv[1])[:30]
    d = {"seed": seed, "top": [[list(k), v] for k, v in top]}
    out.write_text(json.dumps(d))
    return d


def stage_cand():
    """H-GA2 (a): GA auf der ganzen Zeit vor dem Holdout, Plateau-Auswahl (Mittel der Nachbarn im Raster)."""
    with mp.Pool(4, initializer=_init) as pool:
        res = pool.map(_cand_task, range(N_SEEDS))
        pool_top = {}
        for d in res:
            for k, v in d["top"]:
                pool_top[tuple(k)] = v
        cand = sorted(pool_top, key=lambda k: -pool_top[k])[:25]
        nbs = sorted({n for k in cand for n in igga.neighbors(k)})
        list(pool.imap_unordered(_k3_task_key, nbs, chunksize=8))
    cache = igga.GenomeCache(CACHE_DIR, igga.load_bars(BARS), igga.load_config())
    fit = igga.make_fitness(cache, igga.folds()[0][0], igga.HOLDOUT_START, min_trades=150)
    rows = []
    for k in cand:
        nb = [fit(igga.genome_from_key(n)) for n in igga.neighbors(k)]
        nb = [x if np.isfinite(x) else -0.2 for x in nb]
        rows.append({"key": list(k), "fitness": pool_top[k], "plateau": float(np.mean([pool_top[k]] + nb)),
                     "genome": igga.genome_from_key(k)})
    rows.sort(key=lambda r: -r["plateau"])
    (OUT / "candidates_ga.json").write_text(json.dumps(rows, indent=1))
    for r in rows[:12]:
        print(round(r["plateau"], 4), round(r["fitness"], 4), list(r["genome"].values()))


def _k3_task_key(k):
    _G["cache"].get(tuple(k))
    return 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["ga", "rs", "k3", "report", "all", "cand"])
    a = ap.parse_args()
    t0 = time.time()
    if a.stage in ("ga", "all"):
        stage_ga()
    if a.stage in ("rs", "all"):
        stage_rs()
    if a.stage in ("k3", "all"):
        stage_k3()
    if a.stage in ("report", "all"):
        stage_report()
    if a.stage == "cand":
        stage_cand()
    print("Dauer", round(time.time() - t0), "s")
