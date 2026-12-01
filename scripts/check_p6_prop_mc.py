"""P6: Prop-Tauglichkeit der Intraday-EAs (IG v5/v6) - FTMO 2-Step und Topstep 50K.

Vorab festgelegt in docs/HYPOTHESEN.md (P6, Commit 2268124). Beschreibend, keine Auswahl.
Aufruf: python scripts/check_p6_prop_mc.py [--paths 20000] [--csv QL_<tag>.csv]
Schreibt results/p6_prop_mc.csv und results/SUMMARY_p6_prop_mc.md.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from qlab import prop as P  # noqa: E402

EDGES = [-0.054, 0.0, 0.064, 0.10]
FTMO_RISK_PCT = [0.25, 0.5, 1.0, 2.0]
TOP_RISK = [125.0, 250.0, 500.0, 1000.0]
SLOTS, P_SIG = 3, 0.35
SEED = 1


def selftest(paths: int) -> float:
    rules = P.PhaseRules("fair", 100.0, 10.0, 10.0, "static", False, None, True, 0, 10_000, None)
    m = P.run_mc([rules], P.Sizing(1.0), lambda rng: [1.0 if rng.random() < 0.5 else -1.0], paths=paths, seed=SEED)
    return m.passed


PHASES = {
    "FTMO 2-Step": lambda: P.ftmo_2step(100_000.0),
    "FTMO funded 120 T": lambda: P.ftmo_funded(100_000.0),
    "Topstep 50K Combine": lambda: P.topstep_50k(),
    "Topstep XFA 120 T": lambda: P.topstep_xfa_50k(),
}


def _job(j):
    firma, edge, cap, rlabel, risk, own, mae, paths = j
    src = P.ea_day_source(edge, slots=SLOTS, p_signal=P_SIG)
    sz = P.Sizing(risk, ea_cap=cap, own_day_stop=own if cap else None, min_risk=10.0)
    m = P.run_mc(PHASES[firma](), sz, src, paths=paths, seed=SEED, mae_r=mae)
    return dict(firma=firma, edge=edge, risiko=rlabel, ea_deckel=cap, mae=mae, bestanden=m.passed,
                ruin=m.failed, zeit=m.timeout, tage=m.days_pass_mean, gewinn=m.profit_mean,
                phase1=m.phase_pass[0])


def scenarios(paths: int, maes=(0.0, 0.5), workers: int = 4):
    jobs = []
    for mae in maes:
        for edge in EDGES:
            for cap in (False, True):
                for pct in FTMO_RISK_PCT:
                    for f in ("FTMO 2-Step", "FTMO funded 120 T"):
                        jobs.append((f, edge, cap, f"{pct:g} %", pct * 1_000.0, 1_000.0, mae, paths))
                for risk in TOP_RISK:
                    for f in ("Topstep 50K Combine", "Topstep XFA 120 T"):
                        jobs.append((f, edge, cap, f"{risk:g} $", risk, 500.0, mae, paths))
    if workers > 1:
        from multiprocessing import Pool
        with Pool(workers) as pool:
            return pool.map(_job, jobs, chunksize=1)
    return [_job(j) for j in jobs]


def csv_scenarios(path: Path, paths: int):
    days = P.load_ea_trade_days(path)
    rows = []
    for shift_label, shift in (("echt", 0.0), ("Vorteil 0", None)):
        allr = [r for d in days for r in d]
        sh = (sum(allr) / len(allr)) if shift is None else shift
        src = P.bootstrap_day_source(days, sh)
        for pct in FTMO_RISK_PCT:
            m = P.run_mc(P.ftmo_2step(), P.Sizing(pct * 1_000.0), src, paths=paths, seed=SEED)
            rows.append(dict(firma="FTMO 2-Step (CSV)", edge=shift_label, risiko=f"{pct:g} %", ea_deckel=False,
                             mae=0.0, bestanden=m.passed, ruin=m.failed, zeit=m.timeout, tage=m.days_pass_mean,
                             gewinn=m.profit_mean, phase1=m.phase_pass[0]))
    return rows


def fmt_pct(x: float) -> str:
    return f"{100 * x:.1f}".replace(".", ",")


def table(rows, firma, cap, mae):
    sel = [r for r in rows if r["firma"] == firma and r["ea_deckel"] == cap and r["mae"] == mae]
    risks = list(dict.fromkeys(r["risiko"] for r in sel))
    head = "| Vorteil R/Trade | " + " | ".join(risks) + " |"
    out = [head, "|---|" + "---|" * len(risks)]
    for e in EDGES:
        cells = []
        for rk in risks:
            r = next(x for x in sel if x["edge"] == e and x["risiko"] == rk)
            cells.append(f"{fmt_pct(r['bestanden'])} / {fmt_pct(r['ruin'])}")
        out.append(f"| {e:+.3f} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", type=int, default=20_000)
    ap.add_argument("--csv", type=Path, default=None)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    st = selftest(a.paths)
    ok = abs(st - 0.5) <= 0.015
    print(f"Selbsttest Spielerruin: {st:.4f} ({'ok' if ok else 'FEHLER'})")
    if not ok:
        sys.exit(1)
    rows = scenarios(a.paths, workers=a.workers)
    if a.csv:
        rows += csv_scenarios(a.csv, a.paths)
    out = ROOT / "results" / "p6_prop_mc.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in r.items()})
    md = [f"Selbsttest Spielerruin (Ziel 10 gegen Verlust 10, fair): {fmt_pct(st)} % bestanden (Soll 50 ± 1,5).", ""]
    for firma in ("FTMO 2-Step", "Topstep 50K Combine", "FTMO funded 120 T", "Topstep XFA 120 T"):
        for cap in (False, True):
            for mae in (0.0, 0.5):
                md += [f"#### {firma}, {'EA-Deckel' if cap else 'festes Risiko'}, Zwischentief {mae:g} R "
                       "(bestanden bzw. ueberlebt % / Ruin %)", "", table(rows, firma, cap, mae), ""]
    (ROOT / "results" / "p6_tables.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
