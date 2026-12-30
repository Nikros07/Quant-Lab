"""H-MS2-Depotsignal: Zielgewichte des Trend-Mix (nur long, ohne Hebel) für ein ETF-Depot (z. B. Alpaca-Papierkonto).

Rechnet mit `qlab.trendmix.target_weights` auf Yahoo-Tagesdaten und gibt die Zielgewichte für den letzten
Rebalancing-Stichtag als JSON aus. Handelt NICHT selbst (Kein-Order-Code, wie Apex-/Polymarket-Regeln).

Aufruf:  python deploy/depot/trendmix_depot.py [--params results/HMS_ms2_result.json]

Grenzen: FX-Signale auf USDJPY/USDCAD/USDCHF/NZDUSD haben kein einfaches Long-ETF → bleiben Cash.
Indizes werden über Länder-ETFs (US-Listing) abgebildet; deutsche Anleger brauchen UCITS-Entsprechungen.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import pandas as pd

from qlab import trendmix as tm

ETF = {"^GSPC": "SPY", "^NDX": "QQQ", "^DJI": "DIA", "^GDAXI": "EWG", "^FTSE": "EWU", "^FCHI": "EWQ",
       "^N225": "EWJ", "^HSI": "EWH", "^AXJO": "EWA", "^STOXX50E": "FEZ", "IEF": "IEF", "TLT": "TLT",
       "EURUSD=X": "FXE", "GBPUSD=X": "FXB", "AUDUSD=X": "FXA", "JPY=X": None, "CAD=X": None, "CHF=X": None,
       "NZDUSD=X": None, "GLD": "GLD", "SLV": "SLV", "USO": "USO", "UNG": "UNG", "DBA": "DBA", "DBB": "DBB",
       "DBC": "DBC"}


def weights_from(close: pd.DataFrame, classes: dict, p: tm.Params) -> pd.Series:
    """Zielgewichte am letzten Rebalancing-Tag (nur long, Brutto <= 1). Reine Funktion, testbar."""
    close = close.ffill()
    ex = close.pct_change(fill_method=None)
    u = tm.Universe(close, ex, classes, pd.Series(0.0, index=close.index))
    W = tm.target_weights(u, p, long_only=True, max_gross_cap=1.0)
    last = pd.DataFrame(W, index=close.index, columns=close.columns).dropna(how="all")
    return last.iloc[-1] if len(last) else pd.Series(0.0, index=close.columns)


def main():
    import check_hms_trendmix as h
    from qlab.data import load_ticker

    ap = argparse.ArgumentParser()
    ap.add_argument("--params", default=str(ROOT / "results" / "HMS_ms2_result.json"))
    a = ap.parse_args()
    d = json.loads(Path(a.params).read_text(encoding="utf-8"))["endparameter"]
    p = tm.Params(**{k: d[k] for k in tm.GENES})
    close = pd.DataFrame({t: load_ticker(t, start="2000-01-01")["Close"] for t in h.CLASSES}).sort_index()
    close = close[close.index.day_of_week < 5]
    w = weights_from(close, h.CLASSES, p)
    out = {ETF[t]: round(float(v), 4) for t, v in w.items() if ETF.get(t) and v > 0}
    out["CASH"] = round(1.0 - sum(out.values()), 4)
    print(json.dumps({"stichtag": str(close.index[-1].date()), "parameter": p.__dict__, "ziel": out}, indent=1))


if __name__ == "__main__":
    main()
