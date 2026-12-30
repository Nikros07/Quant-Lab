"""H-GA3: 5-min-Backtest der Cloud-Papierkonten (Hauptlinie, Full-B, V01-V13) auf MT5-Historie 2019-2024, 100 Muenzwurf-Seeds als Zufallskontrolle.

Vorab-Kriterien: docs/HYPOTHESEN.md, Block H-GA3 (2026-12-30). Aufruf (Daten aus dem MT5-Export, drei Dateien <SYMBOL>_M5.csv):
    python scripts/check_hga3.py --data C:\\...\\mt5-export --out results/ga3 [--seeds 100] [--procs 4]
Wiederaufnehmbar (Zwischenstand je Konto/Symbol in <out>/cache). Nur lesend auf den Daten, keine Orders, kein Broker-Code.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from qlab import igbt  # noqa: E402

SYMS = ("XAUUSD", "EURUSD", "USDJPY")
EVAL_END = pd.Timestamp("2024-12-22", tz="UTC")     # Auswertungszeitraum: Einstiege vor diesem Zeitpunkt
EVAL_START = pd.Timestamp("2019-01-07", tz="UTC")   # erste volle Woche (Indikator-Einschwingen)
_D: dict = {}


def _init(data_dir: str):
    _D["cfg"] = igbt.load_config()
    _D["bars"] = {s: igbt.load_mt5_csv(Path(data_dir) / f"{s}_M5.csv", zero_volume=(s != "XAUUSD")) for s in SYMS}


def _task(args):
    name, sym, variant, overrides, cache_dir = args
    f = Path(cache_dir) / f"{name}__{sym}.pkl"
    if f.exists():
        return name, sym, "cache"
    tr = igbt.account_trades(_D["bars"][sym], sym, variant, overrides, _D["cfg"])
    with open(f, "wb") as fh:
        pickle.dump(tr, fh)
    return name, sym, len(tr)


def accounts(cfg: dict, seeds: int) -> dict[str, tuple[str, dict]]:
    acc = {}
    for a in cfg["accounts"]:
        if a.get("gruppe") == "muenze":
            continue
        acc[a["name"]] = (a["variant"], dict(a.get("params") or {}))
    return acc


def load_trades(cache: Path, name: str) -> pd.DataFrame:
    parts = [pickle.load(open(cache / f"{name}__{s}.pkl", "rb")) for s in SYMS]
    d = pd.concat(parts, ignore_index=True)
    return d.sort_values("entry_time", kind="stable").reset_index(drop=True) if len(d) else d


def window(d: pd.DataFrame, a: pd.Timestamp, b: pd.Timestamp) -> pd.DataFrame:
    return d[(d["entry_time"] >= a) & (d["entry_time"] < b)] if len(d) else d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default=str(ROOT / "results" / "ga3"))
    ap.add_argument("--seeds", type=int, default=100)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--ignore-shift", action="store_true")
    ap.add_argument("--eval-start", default=None, help="nur fuer Tests; Standard laut Vorab-Eintrag")
    ap.add_argument("--eval-end", default=None, help="nur fuer Tests; Standard laut Vorab-Eintrag")
    a = ap.parse_args()
    global EVAL_START, EVAL_END
    if a.eval_start:
        EVAL_START = pd.Timestamp(a.eval_start, tz="UTC")
    if a.eval_end:
        EVAL_END = pd.Timestamp(a.eval_end, tz="UTC")
    out, cache = Path(a.out), Path(a.out) / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cfg = igbt.load_config()

    # 1) Ausrichtung der MT5-Zeit gegen Yahoo 1h (nur Zeitachse pruefen)
    align = {}
    for s in SYMS:
        m = igbt.load_mt5_csv(Path(a.data) / f"{s}_M5.csv", zero_volume=(s != "XAUUSD"))
        y = pd.read_csv(ROOT / "results" / "ga" / "bars_1h" / f"{s}_1h.csv", index_col=0, parse_dates=True)
        c = igbt.alignment_check(m, y)
        best = max(c, key=lambda k: c[k] if c[k] == c[k] else -1)
        align[s] = {"corr": c, "best_shift_h": best, "first": str(m.index[0]), "last": str(m.index[-1]), "rows": len(m)}
        print(f"{s}: {len(m)} Kerzen {m.index[0]} .. {m.index[-1]}, bestes Zeit-Shift {best} h, Korrelation {c[best]:.3f} (Shift 0: {c[0]:.3f})", flush=True)
        if best != 0 and not a.ignore_shift:
            print("ABBRUCH: Zeitachse passt nicht (Shift != 0). Server-Zeit pruefen.", flush=True)
            (out / "alignment.json").write_text(json.dumps(align, indent=1, default=str))
            return 2
    (out / "alignment.json").write_text(json.dumps(align, indent=1, default=str))

    # 2) alle Laeufe
    acc = accounts(cfg, a.seeds)
    jobs = [(n, s, v, o, str(cache)) for n, (v, o) in acc.items() for s in SYMS]
    jobs += [(f"coin{k:03d}", s, "full", {"coin_prob": 0.04, "coin_seed": k + 1}, str(cache)) for k in range(a.seeds) for s in SYMS]
    with mp.Pool(a.procs, initializer=_init, initargs=(a.data,)) as pool:
        for i, (n, s, r) in enumerate(pool.imap_unordered(_task, jobs), 1):
            if i % 20 == 0 or i == len(jobs):
                print(f"{i}/{len(jobs)} Laeufe, {time.time() - t0:.0f}s", flush=True)

    # 3) Auswertung
    coin = {f"coin{k:03d}": load_trades(cache, f"coin{k:03d}") for k in range(a.seeds)}
    coin_means = [float(igbt.net_r(window(d, EVAL_START, EVAL_END)).mean()) for d in coin.values()]
    rows, L = {}, []
    for n in acc:
        d = load_trades(cache, n)
        s = igbt.summarize(window(d, EVAL_START, EVAL_END))
        v = igbt.verdict(s, coin_means, n_accounts=len(acc))
        post = igbt.summarize(window(d, EVAL_END, pd.Timestamp("2100-01-01", tz="UTC")))
        per_sym = {sym: float(igbt.net_r(g).mean()) for sym, g in window(d, EVAL_START, EVAL_END).groupby("sym")}
        rows[n] = (s, v, post, per_sym)
    L.append("# H-GA3 Ergebnis: 5-min-Backtest der Cloud-Konten auf MT5-Historie\n")
    L.append(f"Daten: MT5 M5 (MetaQuotes-Demo), Auswertung Einstiege {EVAL_START:%Y-%m-%d} bis {EVAL_END:%Y-%m-%d}; Nachperiode nur beschreibend. "
             f"Kosten wie Papierkonto (Spread pauschal + 5 USD je Lot), R = Netto-PnL / 50 USD. Zeit-Ausrichtung gegen Yahoo 1h: "
             + ", ".join(f"{s} Shift {align[s]['best_shift_h']} h" for s in SYMS) + ".\n")
    L.append(f"Münzwurf ({a.seeds} Seeds, gleiche Stop/Ziel-Regeln): Mittel-R Median {np.median(coin_means):+.3f}, 5 % {np.percentile(coin_means, 5):+.3f}, "
             f"95 % {np.percentile(coin_means, 95):+.3f}, bester {max(coin_means):+.3f}.\n")
    L.append("| Konto | Trades | Mittel-R | p (Wochen-Bootstrap, einseitig) | % Münzwürfe geschlagen | 2x Spread | Jahre > 0 | Hälften | Urteil |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for n, (s, v, post, ps) in rows.items():
        if s.get("n", 0) == 0:
            L.append(f"| {n} | 0 | | | | | | | keine Trades |")
            continue
        yrs = sum(1 for x in s["years"].values() if x > 0)
        L.append(f"| {n} | {s['n']} | {s['mean']:+.3f} | {s['p']:.4f} | {v['pct_coin']:.0f} | {s['mean_2x']:+.3f} | {yrs}/{len(s['years'])} | "
                 f"{s['half1']:+.3f} / {s['half2']:+.3f} | **{v['label']}** |")
    L.append("\n## Kriterien je Konto (1 n>=300 und R>=+0,10; 2 p<=0,05/16; 3 >=95. Perzentil Münzwurf; 4 doppelter Spread>0; 5 >=4 von 6 Jahren>0; 6 beide Hälften>0)\n")
    L.append("| Konto | 1 | 2 | 3 | 4 | 5 | 6 |")
    L.append("|---|---|---|---|---|---|---|")
    for n, (s, v, post, ps) in rows.items():
        c = v.get("crit", {})
        L.append(f"| {n} | " + " | ".join("ja" if c.get(k) else "nein" for k in sorted(c)) + " |")
    L.append("\n## Beschreibend: Mittel-R je Symbol (Auswertungszeitraum) und Nachperiode ab 2024-12-22\n")
    L.append("| Konto | XAUUSD | EURUSD | USDJPY | Nachperiode Trades | Nachperiode Mittel-R |")
    L.append("|---|---|---|---|---|---|")
    for n, (s, v, post, ps) in rows.items():
        L.append(f"| {n} | " + " | ".join(f"{ps.get(x, float('nan')):+.3f}" for x in SYMS) +
                 f" | {post.get('n', 0)} | {post.get('mean', float('nan')):+.3f} |")
    L.append("\n## Mittel-R je Jahr (Auswertungszeitraum)\n")
    yrs_all = sorted({y for s, *_ in rows.values() for y in s.get("years", {})})
    L.append("| Konto | " + " | ".join(str(y) for y in yrs_all) + " |")
    L.append("|---|" + "---|" * len(yrs_all))
    for n, (s, *_r) in rows.items():
        L.append(f"| {n} | " + " | ".join(f"{s['years'].get(y, float('nan')):+.3f}" for y in yrs_all) + " |")
    (out / "SUMMARY_hga3.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "hga3_result.json").write_text(json.dumps({n: {"summary": s, "verdict": v} for n, (s, v, *_x) in rows.items()}, indent=1, default=float))
    print("\n".join(L))
    # Register
    try:
        from qlab.trials import record_trial
        for n, (s, v, post, ps) in rows.items():
            if s.get("n", 0) > 5:
                record_trial("H-GA3", "ig_5m_backtest", n, float(s["mean"] / s["sd"]) if s.get("sd") else 0.0, int(s["n"]), "check_hga3 2026-12-30")
    except Exception as e:  # noqa: BLE001
        print("Register nicht geschrieben:", e)
    print(f"Dauer {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
