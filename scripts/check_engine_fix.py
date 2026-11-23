"""Engine-Fix 2026-11-23 (Commit efe352a): alle run_all-Läufe mit alter und neuer Engine auf denselben Daten.

Alte Engine = qlab/engine.py vor efe352a (per `git show`). Gleiche Gewichte, gleiche Kosten, exec "open",
Daten bis 2022-12-31 wie der Audit-Lauf. Ergebnis: results/engine_fix_2026-11-23.csv und eine Kurzliste der Läufe,
deren CAGR sich um mehr als 0,05 Prozentpunkte oder deren Sharpe sich um mehr als 0,01 ändert.
Hintergrund: Die alte Engine richtete Zielgewichte am NAV vor Kosten aus (Gewicht nach Kauf 1/(1-Kosten)); bei hohen
Kosten und Long-Short-Brutto 2 schaukelt sich das auf (z. B. wml_volscaled_ff, 330 bp je Seite).
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import warnings
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from qlab import engine as new_engine, metrics  # noqa: E402
from qlab.data import load_panel, risk_free_daily  # noqa: E402
from strategies._registry import discover  # noqa: E402

END = "2022-12-31"


def old_engine():
    src = subprocess.check_output(["git", "-C", str(ROOT), "show", "efe352a^:qlab/engine.py"]).decode("utf-8")
    tmp = ROOT / "qlab" / "_engine_vor_efe352a.py"
    tmp.write_text(src, encoding="utf-8")
    try:
        spec = importlib.util.spec_from_file_location("qlab._engine_vor_efe352a", tmp)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
    finally:
        tmp.unlink()
    return mod


def main() -> None:
    warnings.filterwarnings("ignore")
    old = old_engine()
    rows = []
    for sid, mod in sorted(discover().items()):
        sp = mod.SPEC
        variants = {"base": sp.get("params", {})}
        for vn, vp in (sp.get("variants") or {}).items():
            variants[vn] = {**sp.get("params", {}), **vp}
        try:
            panel = mod.load() if hasattr(mod, "load") else load_panel(sp["tickers"], start=sp.get("start", "1993-01-01"))
            panel = panel.truncate(END)
            cost = new_engine.CostModel(per_ticker_bps=dict(sp.get("cost_bps") or {}), default_bps=5.0)
            rf = risk_free_daily(panel.close.index)
        except Exception as exc:  # im Ergebnis ausweisen, nicht verschlucken
            rows.append({"key": sid, "error": str(exc)})
            continue
        for vn, vp in variants.items():
            w = mod.weights(panel, **vp)
            first = w.dropna(how="all").index.min()
            rec = {"key": sid if vn == "base" else f"{sid}:{vn}"}
            for tag, eng in (("alt", old), ("neu", new_engine)):
                r = eng.run_backtest(panel, w, cost=cost, exec_mode="open", rf=rf)
                s = metrics.summarize(r.ret.loc[first:], r.rf.loc[first:])
                rec.update({f"cagr_{tag}": s.get("cagr"), f"sharpe_{tag}": s.get("sharpe"),
                            f"maxdd_{tag}": s.get("max_dd"), f"wmax_{tag}": float(r.weights.abs().max().max())})
            rows.append(rec)
            print(f"  {rec['key']}: CAGR {rec['cagr_alt']:.4f} -> {rec['cagr_neu']:.4f}", flush=True)
    df = pd.DataFrame(rows)
    df["d_cagr_pp"] = (df["cagr_neu"] - df["cagr_alt"]) * 100
    df["d_sharpe"] = df["sharpe_neu"] - df["sharpe_alt"]
    out = ROOT / "results" / "engine_fix_2026-11-23.csv"
    df.to_csv(out, index=False)
    big = df[(df["d_cagr_pp"].abs() > 0.05) | (df["d_sharpe"].abs() > 0.01)]
    print(f"\n{len(df)} Läufe, davon {len(big)} mit |dCAGR| > 0,05 Pp oder |dSharpe| > 0,01:")
    if len(big):
        print(big[["key", "cagr_alt", "cagr_neu", "d_cagr_pp", "sharpe_alt", "sharpe_neu", "wmax_alt", "wmax_neu"]].to_string(index=False))
    print(f"max |dCAGR| übrige Läufe: {df.drop(big.index)['d_cagr_pp'].abs().max():.4f} Pp")
    print(out)


if __name__ == "__main__":
    main()
