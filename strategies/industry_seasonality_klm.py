"""H23 — Gleicher-Kalendermonat-Saisonalität der Branchen (Keloharju/Linnainmaa/Nyberg 2016; Heston/Sadka 2008).
Vorab festgelegt in docs/HYPOTHESEN.md.

Universum: Ken French 17 Branchen, täglich, value-weighted, ab 1926-07 (Forschungsfassung, nicht handelbar).
Regel (Monatsende t, Zielmonat = Folgemonat m):
    S_i = Mittel der Monatsrenditen von Branche i im Kalendermonat m der Jahre (Jahr des Zielmonats − k), k = 1..20.
          Alle 20 Werte müssen vorliegen (sonst kein Signal).
    Basis: Long die n=2 besten (je +0,5), Short die 2 schlechtesten (je −0,5). Gleichstand: Spaltenreihenfolge.
Zielzeile an jedem Monatsende, Handel zum Schlusskurs t+1 (Panel mit open == close).
Varianten: `long_only` (nur Top 2, je 0,5), `n4` (Top 4 / Bottom 4, je ±0,25).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from strategies._french_panel import industry_columns, load_industries, monthly_returns

LOOKBACK_YEARS = 20

SPEC = {
    "id": "industry_seasonality_klm",
    "name": "H23 Branchen-Saisonalität gleicher Kalendermonat (French 17, Long-Short 2/2)",
    "family": "seasonality_xs",
    "tickers": [],                       # Panel aus load()
    "start": "1926-07-01",
    "sources": [
        "Keloharju, Linnainmaa, Nyberg 2016, Return Seasonalities, Journal of Finance 71(4) (NBER WP 20815)",
        "Heston, Sadka 2008, Seasonality in the cross-section of stock returns, JFE 87(2)",
    ],
    "params": {"n": 2, "long_only": False},
    "variants": {"long_only": {"long_only": True}, "n4": {"n": 4}},
}


def load():
    return load_industries("17_Industry_Portfolios", with_market=False)


def seasonal_scores(mret: pd.DataFrame) -> pd.DataFrame:
    """Zeile t = Signal am Monatsende t für den Folgemonat. NaN, wenn nicht alle 20 Vorjahre vorliegen."""
    key = {(d.year, d.month): d for d in mret.index}
    rows = {}
    for t in mret.index:
        ty, tm = (t.year + 1, 1) if t.month == 12 else (t.year, t.month + 1)
        past = [key.get((ty - k, tm)) for k in range(1, LOOKBACK_YEARS + 1)]
        if any(p is None for p in past):
            continue
        block = mret.loc[past]
        if block.isna().any().any():
            continue
        rows[t] = block.mean()
    return pd.DataFrame(rows).T.reindex(columns=mret.columns)


def weights(panel, n: int = 2, long_only: bool = False) -> pd.DataFrame:
    cols = industry_columns(panel)
    if not 1 <= n <= len(cols) // 2:
        raise ValueError("n ungültig")
    mret = monthly_returns(panel.close[cols])
    sc = seasonal_scores(mret)
    out = pd.DataFrame(0.0, index=sc.index, columns=cols)
    w = 1.0 / n                                   # je Seite Summe 1: n=2 -> je 0,5, n=4 -> je 0,25
    for t, s in sc.iterrows():
        order = np.argsort(-s.to_numpy(), kind="stable")
        out.loc[t, [cols[i] for i in order[:n]]] = w
        if not long_only:
            out.loc[t, [cols[i] for i in order[-n:]]] = -w
    return out + 0.0
