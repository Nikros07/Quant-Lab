"""Nachtrag der Korb-Versuche H10-H21 (Tages-Sharpe der Ueberrendite) nach results/trials_backfill.csv.

Vorab-Festlegung: results/PREREG_basket_dsr_pbo_2026-11-29.md (Zaehlregel). Das Register
results/trials_ledger.csv wird NICHT angefasst; der Nachtrag liegt in einer eigenen Datei mit
denselben Spalten (qlab.trials.COLUMNS). Schreiben geht ueber qlab.trials.record_trial, deshalb
ist der Lauf idempotent (ein zweiter Lauf aendert nichts; Zeitstempel ist fest).

Zaehlregel (Zuordnung Hypothese -> CSV -> Spalte steht in SPECS):
* je Spalte, die eine eigene Signal- oder Risikovariante ist, ein Versuch;
* nicht gezaehlt: bh, bh_basket, iv_bh, ew_bh (Vergleich); base1x zaehlt nur einmal (H11);
  ew_filter (H10) und strat_basket (H6) sind base1x in aelterer Fassung;
* Duplikate (H12 vt15_cap10 = H11; H19 steps = H13 steps; H20 tranche21 = H16) zaehlen einmal;
* phi00-phi20 (H16, inkl. tranche21) zaehlen als EINE Gruppe; Sharpe der Gruppe = Median der 21;
* P2/P4 sind dieselben Regeln auf anderem Korb (Messvarianten laut HYPOTHESEN) und zaehlen nicht.
Sharpe: Tages-Sharpe der Ueberrendite (Rendite minus Fama-French-RF), nicht annualisiert.

Aufruf: python scripts/backfill_trials.py [--dry-run]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from qlab import trials
from qlab.metrics import sharpe_daily

RESULTS = ROOT / "results"
OUT = RESULTS / "trials_backfill.csv"
STRATEGY = "basket_ma12"
RECORDED_AT = "2026-11-29T00:00:00Z"   # fest, damit ein zweiter Lauf nichts aendert
HOLDOUT_START = pd.Timestamp("2023-01-01")

# (Hypothese, CSV, Spalten, Variantenname). Mehrere Spalten = Gruppe (ein Versuch, Median-Sharpe).
PHI = [f"phi{i:02d}" for i in range(21)] + ["tranche21"]
SPECS = [
    ("H10", "H10_basket_returns.csv", ["iv_filter"], "iv_filter"),
    ("H11", "H11_basket_returns.csv", ["base1x"], "base1x"),
    ("H11", "H11_basket_returns.csv", ["vt15_cap15"], "vt15_cap15"),
    ("H11", "H11_basket_returns.csv", ["vt15_cap10"], "vt15_cap10"),
    ("H11", "H11_basket_returns.csv", ["trail"], "trail"),
    ("H11", "H11_basket_returns.csv", ["trail_rr"], "trail_rr"),
    ("H11", "H11_basket_returns.csv", ["stress"], "stress"),
    ("H12", "H12_basket_returns.csv", ["vt20_cap10"], "vt20_cap10"),
    ("H12", "H12_basket_returns.csv", ["vt25_cap10"], "vt25_cap10"),
    ("H12", "H12_basket_returns.csv", ["ens3"], "ens3"),
    ("H12", "H12_basket_returns.csv", ["ens3_vt20"], "ens3_vt20"),
    ("H13", "H13_basket_returns.csv", ["chand"], "chand"),
    ("H13", "H13_basket_returns.csv", ["chand_ratchet"], "chand_ratchet"),
    ("H13", "H13_basket_returns.csv", ["steps"], "steps"),
    ("H16", "H16_basket_returns.csv", PHI, "phi00-phi20 (Gruppe Median)"),
    ("H19", "H19_basket_returns.csv", ["sr_stop"], "sr_stop"),
    ("H19", "H19_basket_returns.csv", ["sr_trail"], "sr_trail"),
    ("H20", "H20_basket_returns.csv", ["tranche4"], "tranche4"),
    ("H21", "H21_basket_returns.csv", ["fvg_stop"], "fvg_stop"),
    ("H21", "H21_basket_returns.csv", ["fvg_trail"], "fvg_trail"),
]
N_BACKFILL = len(SPECS)


def assert_before_holdout(df: pd.DataFrame, name: str = "") -> None:
    """Bricht ab, wenn ein Datum ab 2023-01-01 vorkommt (Holdout gesperrt)."""
    if len(df) and pd.Timestamp(df.index.max()) >= HOLDOUT_START:
        raise SystemExit(f"ABBRUCH: {name} enthaelt Datum {pd.Timestamp(df.index.max()).date()} >= 2023-01-01 (Holdout gesperrt)")


def load_returns(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    assert_before_holdout(df, Path(path).name)
    return df


def excess_sharpe(ret: pd.Series, rf: pd.Series | None) -> tuple[float, int]:
    r = ret.dropna()
    base = rf.reindex(r.index).fillna(0.0).to_numpy() if rf is not None else 0.0
    return sharpe_daily(r.to_numpy(), base), int(len(r))


def compute_rows(results_dir: Path = RESULTS, rf_func=None) -> list[dict]:
    """Eine Zeile je Versuch (Reihenfolge wie SPECS). rf_func(index) -> Tages-RF, Standard qlab.data.risk_free_daily."""
    if rf_func is None:
        from qlab.data import risk_free_daily as rf_func
    cache: dict[str, pd.DataFrame] = {}
    rows = []
    for hyp, fname, cols, variant in SPECS:
        if fname not in cache:
            cache[fname] = load_returns(Path(results_dir) / fname)
        df = cache[fname]
        rf = rf_func(df.index)
        vals = [excess_sharpe(df[c], rf) for c in cols]
        sharpe = float(np.median([v[0] for v in vals]))
        n_obs = int(np.median([v[1] for v in vals]))
        src = f"backfill results/{fname} " + (cols[0] if len(cols) == 1 else f"{cols[0]}..{cols[-1]}")
        rows.append(dict(hypothesis=hyp, strategy=STRATEGY, variant=variant, sharpe=sharpe, n_obs=n_obs, source=src))
    return rows


def write_rows(rows: list[dict], out: Path | None = None) -> int:
    """Schreibt nur neue Zeilen; Rueckgabe = Zahl neu geschriebener Zeilen (0 beim zweiten Lauf)."""
    out = OUT if out is None else out
    new = 0
    for r in rows:
        new += bool(trials.record_trial(r["hypothesis"], r["strategy"], r["variant"], r["sharpe"], r["n_obs"],
                                        r["source"], path=out, now=RECORDED_AT))
    return new


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="nur anzeigen, nichts schreiben")
    a = ap.parse_args(argv)
    rows = compute_rows()
    for r in rows:
        print(f"{r['hypothesis']:4s} {r['variant']:30s} sharpe_daily={r['sharpe']:.6f} n_obs={r['n_obs']}")
    print(f"{len(rows)} Versuche")
    if a.dry_run:
        print("--dry-run: nichts geschrieben")
        return 0
    print(f"{write_rows(rows)} neue Zeilen nach {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
