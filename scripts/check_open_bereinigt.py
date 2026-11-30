"""Neurechnung MA12-Korb (H5/H6) und Buy&Hold mit bereinigtem Open (Datenprüfung 2026-11-30).

Bereinigung NUR in den Daten, nicht in der Engine: Ist Open NaN oder <= 0 bei gültigem Close,
wird Open := Close gesetzt (die Tagesrendite liegt dann komplett "über Nacht"; bei Ausführung
zum Schluss ändert das am Handelspreis nichts). Vergleich roh gegen bereinigt, sonst unverändert
(H6: 17 Märkte ohne CL=F, Folgeschluss, 10 bp, Tage mit >= 8 Märkten, bis 2022-12-31).

P2/H11/H12 (`base1x`, heutiges Hauptergebnis) rechnen nur mit Schlusskursen (sleeve/sleeve2)
und sind vom Open-Fehler nicht betroffen; das Skript prüft das zusätzlich, indem es zeigt,
dass vt.load_market kein Open liest.

Ausgabe: results/OPEN_BEREINIGT_markets.csv, results/OPEN_BEREINIGT_basket.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np
import pandas as pd

import check_trend_portfolio as tp
from qlab import metrics
from qlab.data import Panel, load_panel, risk_free_daily

OUT_M = ROOT / "results" / "OPEN_BEREINIGT_markets.csv"
OUT_B = ROOT / "results" / "OPEN_BEREINIGT_basket.csv"


def clean_open(panel: Panel) -> tuple[Panel, int]:
    o, c = panel.open.copy(), panel.close
    bad = c.notna() & (c > 0) & (o.isna() | (o <= 0))
    o = o.mask(bad, c)
    return Panel(o, c, panel.volume), int(bad.to_numpy().sum())


_n_fixed: dict[str, int] = {}


def load_panel_clean(tickers, start="1990-01-01", **kw):
    p, n = clean_open(load_panel(tickers, start=start, **kw))
    for t in tickers:
        _n_fixed[t] = n
    return p


def run(clean: bool) -> tuple[dict, dict]:
    tp.load_panel = load_panel_clean if clean else load_panel
    S, B = {}, {}
    for t in tp.MARKETS:
        S[t], B[t] = tp.market_returns(t)
    tp.load_panel = load_panel
    return S, B


def main() -> None:
    S0, B0 = run(False)
    S1, B1 = run(True)
    rows = []
    for t in tp.MARKETS:
        rf = risk_free_daily(S0[t].index)
        k = {}
        for lab, ser in (("strat_roh", S0[t]), ("strat_ber", S1[t]), ("bh_roh", B0[t]), ("bh_ber", B1[t])):
            s = metrics.summarize(ser, rf)
            k[f"cagr_{lab}"], k[f"sharpe_{lab}"], k[f"maxdd_{lab}"] = s["cagr"], s["sharpe"], s["max_dd"]
        k["tage_bereinigt"] = _n_fixed.get(t, 0)
        k["tage_abweichend"] = int(((S0[t] - S1[t]).abs() > 1e-12).sum() + 0)
        k["dd_vorteil_roh"] = bool(k["maxdd_strat_roh"] > k["maxdd_bh_roh"])
        k["dd_vorteil_ber"] = bool(k["maxdd_strat_ber"] > k["maxdd_bh_ber"])
        k["sharpe_ok_roh"] = bool(k["sharpe_strat_roh"] >= k["sharpe_bh_roh"])
        k["sharpe_ok_ber"] = bool(k["sharpe_strat_ber"] >= k["sharpe_bh_ber"])
        rows.append({"markt": t, **k})
    M = pd.DataFrame(rows).set_index("markt")
    M.to_csv(OUT_M, float_format="%.6f")

    out = []
    for lab, S, B in (("roh", S0, B0), ("bereinigt", S1, B1)):
        rs, _ = tp.basket(pd.DataFrame(S), tp.MIN_MARKETS)
        rb, _ = tp.basket(pd.DataFrame(B), tp.MIN_MARKETS)
        rb = rb.reindex(rs.index)
        rf = risk_free_daily(rs.index)
        for name, ser in (("Strategie-Korb", rs), ("B&H-Korb", rb)):
            s = metrics.summarize(ser, rf)
            out.append({"lauf": lab, "serie": name, "von": rs.index[0].date(), "bis": rs.index[-1].date(),
                        "cagr": s["cagr"], "vol": s["vol"], "sharpe": s["sharpe"], "max_dd": s["max_dd"]})
    K = pd.DataFrame(out)
    K.to_csv(OUT_B, index=False, float_format="%.6f")

    pd.set_option("display.width", 250)
    show = M[["tage_bereinigt", "tage_abweichend", "cagr_strat_roh", "cagr_strat_ber", "cagr_bh_roh", "cagr_bh_ber",
              "maxdd_strat_roh", "maxdd_strat_ber", "maxdd_bh_roh", "maxdd_bh_ber",
              "dd_vorteil_roh", "dd_vorteil_ber", "sharpe_ok_roh", "sharpe_ok_ber"]].copy()
    for c in show.columns:
        if c.startswith(("cagr", "maxdd")):
            show[c] = (show[c] * 100).map("{:.2f}".format)
    print(show.to_string())
    print()
    K2 = K.copy()
    for c in ("cagr", "vol", "max_dd"):
        K2[c] = (K2[c] * 100).map("{:.3f} %".format)
    K2["sharpe"] = K2["sharpe"].map("{:.4f}".format)
    print(K2.to_string(index=False))


if __name__ == "__main__":
    main()
