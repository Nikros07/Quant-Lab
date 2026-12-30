"""H-GA4: breite genetische Optimierung der Guide-Logik (16 Gene, drei Symbole) auf MT5-5-min-Historie + H-GA4b (USDJPY-Check).

Vorab-Kriterien: docs/HYPOTHESEN.md, Block H-GA4 / H-GA4b (2026-12-30). Aufruf:
    python scripts/check_hga4.py --data <mt5-export> --out results/ga4 --ga3-cache <hga3-out>/cache [--procs 5]
Stufen (alle wiederaufnehmbar, Zwischenstand als JSON/Pickle im Ausgabeordner): usdjpy, ga, k1, k3, rs, fin, report.
Holdout (Einstiege ab 2024-12-22) ist im Code gesperrt (igopt.HoldoutError). --smoke nur fuer Tests auf Fake-Daten.
Nur lesend auf Daten, keine Orders, kein Broker-Code.
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from qlab import igbt, igopt  # noqa: E402
from qlab.genetic import run_ga  # noqa: E402

SYMS = ("XAUUSD", "EURUSD", "USDJPY")
POST_START = pd.Timestamp("2024-12-22", tz="UTC")
POST_END = pd.Timestamp("2100-01-01", tz="UTC")
POST_MID = pd.Timestamp("2025-12-26", tz="UTC")
FULL_FOLD = ("2019-01-07", "2024-12-22", "2024-12-22", "2024-12-22")   # Abschluss-Suche: Fitness ueber alles vor dem Holdout
_D: dict = {}


# ----------------------------------------------------------------------------------------------------------------------
# Arbeiter
# ----------------------------------------------------------------------------------------------------------------------
def _init(data_dir, out_dir, folds_spec, smoke):
    if smoke:
        igopt.HOLDOUT_START = pd.Timestamp("2100-01-01", tz="UTC")
    cfg = igbt.load_config()
    bars = {s: igbt.load_mt5_csv(Path(data_dir) / f"{s}_M5.csv", zero_volume=(s != "XAUUSD")) for s in SYMS}
    _D["ev"] = igopt.Evaluator(bars, Path(out_dir) / "cache", cfg)
    _D["folds"] = igopt.folds(folds_spec)
    _D["full"] = igopt.folds([FULL_FOLD])[0] if not smoke else _D["folds"][-1]
    _D["out"] = Path(out_dir)


def _save(path: Path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, default=float))
    tmp.replace(path)


def _hist(h: dict) -> list:
    return [[list(k), float(v)] for k, v in h.items()]


def _job(job):
    kind = job[0]
    out: Path = _D["out"]
    ev: igopt.Evaluator = _D["ev"]
    if kind == "ga":
        _, fi, seed, pop, gens = job
        f = out / "ga" / f"f{fi}_s{seed}.json"
        if f.exists():
            return job, "cache"
        r = run_ga(igopt.GRID, igopt.train_fitness_fn(ev, _D["folds"][fi]), pop=pop, gens=gens, seed=seed)
        _save(f, {"best": list(r.best), "best_fitness": r.best_fitness, "history": _hist(r.history)})
        return job, len(r.history)
    if kind == "fin":
        _, seed, pop, gens = job
        f = out / "fin" / f"s{seed}.json"
        if f.exists():
            return job, "cache"
        r = run_ga(igopt.GRID, igopt.train_fitness_fn(ev, _D["full"]), pop=pop, gens=gens, seed=100 + seed)
        _save(f, {"best": list(r.best), "best_fitness": r.best_fitness, "history": _hist(r.history)})
        return job, len(r.history)
    if kind == "rs":
        _, fi, rep, n = job
        f = out / "rs" / f"f{fi}_r{rep}.json"
        if f.exists():
            return job, "cache"
        rng = np.random.default_rng(10_000 + 100 * fi + rep)
        fn = igopt.train_fitness_fn(ev, _D["folds"][fi])
        hist = {}
        while len(hist) < n:
            k = igopt.random_key(rng)
            if k not in hist:
                hist[k] = fn(igopt.genome(k))
        best = max(hist, key=lambda k: hist[k])
        _save(f, {"best": list(best), "best_fitness": hist[best], "history": _hist(hist)})
        return job, len(hist)
    if kind == "k1":
        _, fi = job
        f = out / "k1" / f"f{fi}.json"
        if f.exists():
            return job, "cache"
        fo = _D["folds"][fi]
        ev.trades(igopt.key(igopt.GUIDE), fo[0], fo[3])
        _save(f, {"ok": True})
        return job, "ok"
    if kind == "k3":
        _, i, k = job
        f = out / "k3" / f"g{i:03d}.json"
        if f.exists():
            return job, "cache"
        fo = _D["folds"]
        ev.trades(tuple(k), fo[0][0], fo[-1][3])
        _save(f, {"key": list(k)})
        return job, "ok"
    if kind == "plat":
        _, k = job
        k = tuple(k)
        f = out / "plat" / ("_".join(map(str, k)) + ".json")
        if f.exists():
            return job, "cache"
        fn = igopt.train_fitness_fn(ev, _D["full"])
        vals = []
        for gi, name in enumerate(igopt.GRID):
            for j in range(len(igopt.GRID[name])):
                if j != k[gi]:
                    nk = k[:gi] + (j,) + k[gi + 1:]
                    vals.append(fn(igopt.genome(nk)))
        fin = [v for v in vals if math.isfinite(v)]
        _save(f, {"key": list(k), "neighbors": len(vals), "valid": len(fin), "plateau": float(np.mean(fin)) if fin else float("-inf")})
        return job, len(vals)
    raise ValueError(kind)


def run_jobs(jobs, a, folds_spec, label, t0):
    if not jobs:
        return
    with mp.Pool(a.procs, initializer=_init, initargs=(a.data, a.out, folds_spec, a.smoke)) as pool:
        for i, (j, r) in enumerate(pool.imap_unordered(_job, jobs), 1):
            print(f"[{label}] {i}/{len(jobs)} {j[0]} {j[1:3]} -> {r}, {time.time() - t0:.0f}s", flush=True)


# ----------------------------------------------------------------------------------------------------------------------
# Auswertung
# ----------------------------------------------------------------------------------------------------------------------
def gross_r(tr: pd.DataFrame) -> pd.Series:
    """Brutto-R ohne Spread und Gebuehr: Bewegung / Stop-Abstand."""
    return pd.Series(((tr["exit"] - tr["entry"]) * tr["dir"] / tr["dist"]).to_numpy(float), index=tr.index)


def win(d: pd.DataFrame, a, b) -> pd.DataFrame:
    return d[(d["entry_time"] >= a) & (d["entry_time"] < b)] if len(d) else d


def pct_above(x: float, others) -> float:
    o = [v for v in others if math.isfinite(v)]
    return float(np.mean([x > v for v in o]) * 100) if o else float("nan")


def stage_usdjpy(a) -> list[str]:
    c = Path(a.ga3_cache)
    full = pickle.load(open(c / "Cloud-Full__USDJPY.pkl", "rb"))
    post = win(full, POST_START, POST_END)
    L = ["## H-GA4b: USDJPY-Check (Cloud-Full nur USDJPY, Nachperiode ab 2024-12-22)\n"]
    if len(post) == 0:
        return L + ["Keine Trades in der Nachperiode.\n"]
    g, t = gross_r(post), post["entry_time"]
    coins = []
    for k in range(a.coin_seeds):
        d = win(pickle.load(open(c / f"coin{k:03d}__USDJPY.pkl", "rb")), POST_START, POST_END)
        coins.append(float(gross_r(d).mean()) if len(d) else float("nan"))
    p = igbt.week_bootstrap_p(g, t)
    h1, h2 = g[t < POST_MID].mean(), g[t >= POST_MID].mean()
    pc = pct_above(float(g.mean()), coins)
    crit = {"n>=150": len(g) >= 150, "brutto>=+0,05": g.mean() >= 0.05, "p<=0,05": math.isfinite(p) and p <= 0.05,
            ">=95. Perz. Muenzwurf": pc >= 95, "beide Haelften brutto>0": h1 > 0 and h2 > 0}
    net, net_half = igbt.net_r(post), igbt.net_r(post, spread_mult=0.5)
    L.append(f"- Trades {len(g)}, Brutto-R {g.mean():+.3f}, p {p:.4f}, Muenzwurf (brutto, {len(coins)} Seeds): Median {np.nanmedian(coins):+.3f}, "
             f"Position {pc:.0f}. Perzentil; Haelften {h1:+.3f} / {h2:+.3f}.")
    L.append(f"- Netto-R (Papierkosten) {net.mean():+.3f}, bei halbem Spread {net_half.mean():+.3f}.")
    L.append("- Kriterien: " + ", ".join(f"{k} {'ja' if v else 'nein'}" for k, v in crit.items()))
    L.append(f"- **Urteil H-GA4b: {'brutto bestanden (Netto-Vorteil braucht > +0,11 R brutto)' if all(crit.values()) else 'verworfen / kein Vorteil belegt'}**\n")
    return L


def oos_trades(ev: igopt.Evaluator, k: tuple, fo) -> pd.DataFrame:
    return win(ev.trades(k, fo[0], fo[3]), fo[2], fo[3])


def load_hist(path: Path) -> dict:
    j = json.loads(path.read_text())
    return {tuple(k): v for k, v in j["history"]}


def best_over(files: list[Path]) -> tuple[tuple, float]:
    best, bf = None, -math.inf
    for f in files:
        j = json.loads(f.read_text())
        if j["best_fitness"] > bf or best is None:
            best, bf = tuple(j["best"]), j["best_fitness"]
    return best, bf


def stage_report(a, folds_spec) -> list[str]:
    out = Path(a.out)
    if a.smoke:
        igopt.HOLDOUT_START = pd.Timestamp("2100-01-01", tz="UTC")
    cfg = igbt.load_config()
    bars = {s: igbt.load_mt5_csv(Path(a.data) / f"{s}_M5.csv", zero_volume=(s != "XAUUSD")) for s in SYMS}
    ev = igopt.Evaluator(bars, out / "cache", cfg)
    folds = igopt.folds(folds_spec)
    nf = len(folds)
    L = ["# H-GA4 Ergebnis: breite GA ueber Zahlen + Logik-Schalter, MT5-5-min, drei Symbole\n"]

    # Auswahl je Fold (GA und K4) und gepoolte Test-Trades
    ga_sel, k4_sel, hist_sizes = {}, {r: {} for r in range(a.rs_reps)}, {"ga": 0, "k4": 0, "k3": 0, "fin": 0}
    for fi in range(nf):
        files = sorted((out / "ga").glob(f"f{fi}_s*.json"))
        ga_sel[fi] = best_over(files)
        hist_sizes["ga"] += len({k for f in files for k in load_hist(f)})
        for r in range(a.rs_reps):
            f = out / "rs" / f"f{fi}_r{r}.json"
            k4_sel[r][fi] = best_over([f])
            hist_sizes["k4"] += len(load_hist(f))
    pooled = pd.concat([oos_trades(ev, ga_sel[fi][0], folds[fi]) for fi in range(nf)], ignore_index=True).sort_values("entry_time", kind="stable")
    s = igbt.summarize(pooled)
    fold_means = [float(igbt.net_r(oos_trades(ev, ga_sel[fi][0], folds[fi])).mean()) for fi in range(nf)]
    fold_n = [len(oos_trades(ev, ga_sel[fi][0], folds[fi])) for fi in range(nf)]

    # Kontrollen
    wins = [(fo[2], fo[3]) for fo in folds]

    def pooled_mean(tr):
        parts = [win(tr, x, y) for x, y in wins]
        d = pd.concat(parts, ignore_index=True)
        return float(igbt.net_r(d).mean()) if len(d) else float("nan")

    c = Path(a.ga3_cache)
    coin = []
    for k in range(a.coin_seeds):
        d = pd.concat([pickle.load(open(c / f"coin{k:03d}__{sy}.pkl", "rb")) for sy in SYMS], ignore_index=True)
        coin.append(pooled_mean(d))
    k1 = pd.concat([oos_trades(ev, igopt.key(igopt.GUIDE), fo) for fo in folds], ignore_index=True)
    k1_mean = float(igbt.net_r(k1).mean()) if len(k1) else float("nan")
    k3_means, k3_sr = [], []
    for f in sorted((out / "k3").glob("g*.json")):
        k = tuple(json.loads(f.read_text())["key"])
        tr = ev.trades(k, folds[0][0], folds[-1][3])
        d = pd.concat([win(tr, x, y) for x, y in wins], ignore_index=True)
        if len(d) >= 30:
            r = igbt.net_r(d)
            k3_means.append(float(r.mean()))
            k3_sr.append(float(r.mean() / r.std(ddof=1)))
        hist_sizes["k3"] += 1
    k4_means = []
    for r in range(a.rs_reps):
        d = pd.concat([oos_trades(ev, k4_sel[r][fi][0], folds[fi]) for fi in range(nf)], ignore_index=True)
        k4_means.append(float(igbt.net_r(d).mean()) if len(d) else float("nan"))
    hist_sizes["fin"] = len({k for f in (out / "fin").glob("s*.json") for k in load_hist(f)}) if (out / "fin").exists() else 0

    # Kriterien
    n_trials = 296 + sum(hist_sizes.values())
    dsr = None
    if len(pooled) > 30 and len(k3_sr) > 3:
        from qlab.stats import deflated_sharpe
        dsr = deflated_sharpe(igbt.net_r(pooled).reset_index(drop=True), n_trials, float(np.var(k3_sr, ddof=1)))["dsr"]
    per_sym = {sy: float(igbt.net_r(g).mean()) for sy, g in pooled.groupby("sym")}
    pc_coin, pc_k3 = pct_above(s["mean"], coin), pct_above(s["mean"], k3_means)
    crit = {
        "1_n_R_p": s["n"] >= 300 and s["mean"] >= 0.05 and math.isfinite(s["p"]) and s["p"] <= 0.01,
        "2_folds": sum(1 for m in fold_means if m > 0) >= 2,
        "3_kontrollen": pc_coin >= 95 and pc_k3 >= 90 and s["mean"] > float(np.nanmedian(k4_means)),
        "4_doppelter_spread": s["mean_2x"] > 0,
        "5_symbole": bool(per_sym) and min(per_sym.values()) >= -0.05 and sum(1 for v in per_sym.values() if v > 0) >= 2,
        "6_dsr": dsr is not None and dsr >= 0.90,
    }
    label = "BESTANDEN (Holdout darf einmal geoeffnet werden)" if all(crit.values()) else \
        ("beobachten" if all(crit[k] for k in ("1_n_R_p", "2_folds", "3_kontrollen")) else "verworfen")

    L.append(f"Daten: MT5 M5 2019-2024; Testfenster {', '.join(f'{x:%Y-%m-%d}..{y:%Y-%m-%d}' for x, y in wins)}; Holdout ab 2024-12-22 gesperrt. "
             f"Kosten wie Papierkonto. Genome gesamt bewertet: GA {hist_sizes['ga']}, K4 {hist_sizes['k4']}, K3 {hist_sizes['k3']}, Abschluss {hist_sizes['fin']}; "
             f"n_trials fuer DSR {n_trials}.\n")
    L.append(f"**Urteil: {label}**\n")
    L.append(f"- GA-Auswahl, gepoolte Testfenster: {s['n']} Trades, Mittel-R {s['mean']:+.3f}, p {s['p']:.4f}, bei doppeltem Spread {s['mean_2x']:+.3f}, "
             f"DSR {('%.3f' % dsr) if dsr is not None else 'n/a'}.")
    L.append("- Je Fold: " + "; ".join(f"F{i + 1} {m:+.3f} (n {n}, Train-Fitness {ga_sel[i][1]:+.3f})" for i, (m, n) in enumerate(zip(fold_means, fold_n))) + ".")
    L.append("- Je Symbol: " + ", ".join(f"{k} {v:+.3f}" for k, v in per_sym.items()) + ".")
    L.append(f"- K1 Guide-Standard auf denselben Fenstern: {k1_mean:+.3f} ({len(k1)} Trades).")
    L.append(f"- K2 Muenzwurf ({len(coin)} Seeds): Median {np.nanmedian(coin):+.3f}, 95 % {np.nanpercentile(coin, 95):+.3f}; GA besser als {pc_coin:.0f} %.")
    L.append(f"- K3 Zufalls-Genome ({len(k3_means)}): Median {np.nanmedian(k3_means) if k3_means else float('nan'):+.3f}, bestes {max(k3_means) if k3_means else float('nan'):+.3f}; GA besser als {pc_k3:.0f} %.")
    L.append(f"- K4 Zufalls-Suche gleicher Groesse ({a.rs_reps} Wdh.): " + ", ".join(f"{m:+.3f}" for m in k4_means) + f"; Median {np.nanmedian(k4_means):+.3f}.")
    L.append("\n| Kriterium | erfuellt |\n|---|---|")
    names = {"1_n_R_p": "1 n>=300, R>=+0,05, p<=0,01", "2_folds": "2 >=2 von 3 Testjahren > 0", "3_kontrollen": "3 Muenzwurf>=95., K3>=90., > K4-Median",
             "4_doppelter_spread": "4 doppelter Spread > 0", "5_symbole": "5 kein Symbol < -0,05, >=2 von 3 > 0", "6_dsr": "6 DSR >= 0,90"}
    for k, v in crit.items():
        L.append(f"| {names[k]} | {'ja' if v else 'nein'} |")

    # Abschluss-Suche (nur Kandidat)
    fin_files = sorted((out / "fin").glob("s*.json")) if (out / "fin").exists() else []
    if fin_files:
        pool: dict = {}
        for f in fin_files:
            pool.update(load_hist(f))
        top = sorted(pool, key=lambda k: pool[k], reverse=True)[:a.plateau_top]
        rows = []
        for k in top:
            pf = out / "plat" / ("_".join(map(str, k)) + ".json")
            plat = json.loads(pf.read_text())["plateau"] if pf.exists() else float("nan")
            rows.append((k, pool[k], plat))
        ok = [r for r in rows if math.isfinite(r[2])]
        L.append("\n## Abschluss-Suche (ganze Zeit vor dem Holdout; im Training gewaehlt, KEIN Beleg)\n")
        L.append("| Rang | Train-Fitness | Plateau (Mittel Nachbarn) | Genom |\n|---|---|---|---|")
        for i, (k, fit, plat) in enumerate(sorted(rows, key=lambda r: -(r[2] if math.isfinite(r[2]) else -9)), 1):
            L.append(f"| {i} | {fit:+.3f} | {plat:+.3f} | `{json.dumps(igopt.genome(k))}` |")
        if ok:
            cand = max(ok, key=lambda r: r[2])
            tr = ev.trades(cand[0], igopt.DATA_START, igopt.HOLDOUT_START)
            tr = win(tr, igopt.DATA_START, igopt.HOLDOUT_START)
            L.append(f"\nKandidat (bestes Plateau): Mittel-R im Training {float(igbt.net_r(tr).mean()):+.3f} ({len(tr)} Trades, in-sample), "
                     f"Genom `{json.dumps(igopt.genome(cand[0]))}`. Nur fuer einen Vorwaerts-Test; Holdout bleibt zu, solange {label.split(' ')[0]} nicht 'BESTANDEN' ist.")
    (out / "SUMMARY_hga4.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "hga4_result.json").write_text(json.dumps({"label": label, "crit": crit, "summary": s, "fold_means": fold_means, "n_trials": n_trials,
                                                      "ga_selection": {str(i): igopt.genome(ga_sel[i][0]) for i in ga_sel}}, indent=1, default=float))
    if not a.smoke:
        try:
            from qlab.trials import record_trial
            for i in range(nf):
                tr = oos_trades(ev, ga_sel[i][0], folds[i])
                if len(tr) > 5:
                    r = igbt.net_r(tr)
                    record_trial("H-GA4", "ig_ga_5m", f"GA_fold{i + 1}", float(r.mean() / r.std(ddof=1)), int(len(r)), "check_hga4 2026-12-30")
            if len(k1) > 5:
                r = igbt.net_r(k1)
                record_trial("H-GA4", "ig_ga_5m", "K1_Guide", float(r.mean() / r.std(ddof=1)), int(len(r)), "check_hga4 2026-12-30")
            record_trial("H-GA4", "ig_ga_5m", f"suchraum_{sum(hist_sizes.values())}_genome", float(np.nanmean(k3_sr)) if k3_sr else 0.0, max(sum(hist_sizes.values()), 1), "check_hga4 2026-12-30")
        except Exception as e:  # noqa: BLE001
            print("Register nicht geschrieben:", e)
    return L


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default=str(ROOT / "results" / "ga4"))
    ap.add_argument("--ga3-cache", required=True)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--pop", type=int, default=20)
    ap.add_argument("--gens", type=int, default=10)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--rs-reps", type=int, default=3)
    ap.add_argument("--k3", type=int, default=60)
    ap.add_argument("--coin-seeds", type=int, default=100)
    ap.add_argument("--plateau-top", type=int, default=5)
    ap.add_argument("--stages", default="usdjpy,ga,k1,k3,rs,fin,report")
    ap.add_argument("--smoke", action="store_true", help="nur Tests: Holdout-Sperre aus, Folds frei (--folds-json)")
    ap.add_argument("--folds-json", default=None)
    a = ap.parse_args()
    if a.folds_json and not a.smoke:
        print("--folds-json nur zusammen mit --smoke")
        return 2
    folds_spec = json.loads(a.folds_json) if a.folds_json else igopt.FOLDS
    out = Path(a.out)
    for d in ("ga", "rs", "k1", "k3", "fin", "plat", "cache"):
        (out / d).mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    stages = a.stages.split(",")
    nf = len(folds_spec)
    L: list[str] = []
    if "usdjpy" in stages:
        L = stage_usdjpy(a)
        (out / "SUMMARY_hga4b.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        print("\n".join(L), flush=True)
    if "ga" in stages:
        run_jobs([("ga", fi, s, a.pop, a.gens) for fi in range(nf) for s in range(a.seeds)], a, folds_spec, "ga", t0)
    if "k1" in stages:
        run_jobs([("k1", fi) for fi in range(nf)], a, folds_spec, "k1", t0)
    if "k3" in stages:
        rng = np.random.default_rng(777)
        keys, seen = [], set()
        while len(keys) < a.k3:
            k = igopt.random_key(rng)
            if k not in seen:
                seen.add(k)
                keys.append(k)
        run_jobs([("k3", i, list(k)) for i, k in enumerate(keys)], a, folds_spec, "k3", t0)
    if "rs" in stages:                         # K4: gleiche Genom-Zahl wie die GA-Seeds des Folds zusammen
        jobs = []
        for fi in range(nf):
            files = sorted((out / "ga").glob(f"f{fi}_s*.json"))
            n = len({k for f in files for k in load_hist(f)})
            jobs += [("rs", fi, r, n) for r in range(a.rs_reps)]
        run_jobs(jobs, a, folds_spec, "rs", t0)
    if "fin" in stages:
        run_jobs([("fin", s, a.pop, a.gens) for s in range(a.seeds)], a, folds_spec, "fin", t0)
        pool: dict = {}
        for f in (out / "fin").glob("s*.json"):
            pool.update(load_hist(f))
        top = sorted(pool, key=lambda k: pool[k], reverse=True)[:a.plateau_top]
        run_jobs([("plat", list(k)) for k in top], a, folds_spec, "plat", t0)
    if "report" in stages:
        L += stage_report(a, folds_spec)
        (out / "SUMMARY_hga4.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        print("\n".join(L))
    print(f"Dauer {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
