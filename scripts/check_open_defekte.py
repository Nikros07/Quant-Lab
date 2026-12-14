"""Datenprüfung: Tage mit Open NaN oder <= 0 bei gültigem Close (Bug in qlab/engine.py, 2026-11-30).

Die Engine zerlegt die Tagesrendite in close[t-1]->open[t] und open[t]->close[t]. Fehlt Open (NaN),
setzt sie beide Faktoren auf 1: die Tagesrendite geht verloren. Ist Open == 0, wird der Übernacht-
Faktor 0: die Position wird auf null gesetzt. Dieses Skript zählt solche Tage je Yahoo-Ticker, den
Quant-Lab nutzt (SPEC-Ticker aller Strategien + Marktlisten der Skripte). Ändert keinen Engine-Code.

Ausgabe: results/OPEN_DEFEKTE.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np
import pandas as pd

from qlab.data import load_ticker

OUT = ROOT / "results" / "OPEN_DEFEKTE.csv"
END = "2026-11-27"
FRENCH_NAMES = {"RF", "MKT", "SMB", "HML", "RMW", "CMA", "MOM", "PI_E"}


def used_tickers() -> dict[str, set[str]]:
    """Ticker -> Menge der Nutzer (Strategie-ID oder Skript)."""
    from strategies._registry import discover
    import check_trend_multi_market as h5

    use: dict[str, set[str]] = {}
    for sid, mod in discover().items():
        for t in mod.SPEC.get("tickers", []) or []:
            # Strategien mit eigenem load() mischen Yahoo-Ticker mit Ken-French-Spalten (RF, Hlth, ...):
            # dort nur Yahoo-typische Namen (Großbuchstaben, ^, =, -USD) und keine French-Faktoren.
            if hasattr(mod, "load") and (t != t.upper() or " " in t or ":" in t or "_" in t or t in FRENCH_NAMES):
                continue
            use.setdefault(t, set()).add(sid)
    for t in h5.MARKETS:
        use.setdefault(t, set()).add("MA12-Korb (H5/H6/P2)")
    return use


def count(df: pd.DataFrame, end: str = END) -> dict:
    df = df.loc[:end]
    o, c = df["Open"], df["Close"]
    cv = c.notna() & np.isfinite(c) & (c > 0)
    o_nan = cv & o.isna()
    o_zero = cv & (o <= 0)
    o_eq = cv & (o == c)
    bad = o_nan | o_zero
    first_bad = bad[bad].index.min()
    last_bad = bad[bad].index.max()
    return {
        "von": df.index[0].date().isoformat(), "bis": df.index[-1].date().isoformat(),
        "tage": int(cv.sum()), "open_nan": int(o_nan.sum()), "open_null": int(o_zero.sum()),
        "defekt": int(bad.sum()), "anteil": float(bad.sum() / max(cv.sum(), 1)),
        "erster": "" if pd.isna(first_bad) else first_bad.date().isoformat(),
        "letzter": "" if pd.isna(last_bad) else last_bad.date().isoformat(),
        "open_gleich_close": int(o_eq.sum()),
    }


def main() -> None:
    use = used_tickers()
    rows = []
    for t in sorted(use):
        try:
            df = load_ticker(t, start="1960-01-01")
            r = count(df)
        except Exception as exc:
            print(f"[{t}] nicht ladbar: {exc}")
            r = {"fehler": str(exc)[:80]}
        rows.append({"ticker": t, **r, "genutzt_von": ", ".join(sorted(use[t]))})
    T = pd.DataFrame(rows).sort_values(["defekt", "ticker"], ascending=[False, True])
    OUT.parent.mkdir(exist_ok=True)
    T.to_csv(OUT, index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 500, "display.max_colwidth", 60):
        print(T.drop(columns=["genutzt_von"]).to_string(index=False))
    print(f"\n{len(T)} Ticker, davon mit defekten Tagen: {int((T['defekt'] > 0).sum())}")


if __name__ == "__main__":
    main()
