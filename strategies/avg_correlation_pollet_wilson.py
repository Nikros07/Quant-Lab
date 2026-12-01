"""H30 — Hohe mittlere Korrelation -> höhere Marktrendite (Pollet/Wilson 2010). Vorab festgelegt in docs/HYPOTHESEN.md.

Daten: Ken French 30 Branchen täglich + Gesamtmarkt (MKT), ab 1926-07 (Proxy: Branchen statt Einzelaktien).
Regel (Monatsende t): ρ̄_t = Mittel aller paarweisen Korrelationen der Branchen-Tagesrenditen der letzten `window`
Handelstage bis einschließlich t (Basis 63). Long MKT 100 %, wenn ρ̄_t > Median aller ρ̄-Monatsendwerte bis
einschließlich t (mind. 120), sonst `low_weight` (Basis 0 = Cash). Zielzeile an jedem Monatsende, Handel Schluss t+1.
Varianten: `half` (50 % statt Cash), `w21` (Fenster 21 Tage).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from strategies._french_panel import MKT, industry_columns, load_industries, month_end_index

MIN_MONTHS = 120

SPEC = {
    "id": "avg_correlation_pollet_wilson",
    "name": "H30 Mittlere Branchen-Korrelation (über Median) als Markt-Timing, French 30",
    "family": "structure_timing",
    "tickers": [],
    "start": "1926-07-01",
    "sources": ["Pollet, Wilson 2010, Average correlation and stock market returns, JFE 96(3), 364-380"],
    "params": {"window": 63, "low_weight": 0.0},
    "variants": {"half": {"low_weight": 0.5}, "w21": {"window": 21}},
}


def load():
    return load_industries("30_Industry_Portfolios")


def avg_corr(x: np.ndarray) -> float:
    c = np.corrcoef(x, rowvar=False)
    m = c.shape[0]
    return float((c.sum() - np.trace(c)) / (m * (m - 1)))


def weights(panel, window: int = 63, low_weight: float = 0.0) -> pd.DataFrame:
    cols = industry_columns(panel)
    ret = panel.close[cols].pct_change()
    arr = ret.to_numpy(float)
    pos = {d: i for i, d in enumerate(ret.index)}
    vals = {}
    for t in month_end_index(panel.close):
        i = pos[t]
        if i - window + 1 < 1:
            continue
        x = arr[i - window + 1:i + 1]
        if np.isnan(x).any():
            continue
        vals[t] = avg_corr(x)
    rho = pd.Series(vals, dtype=float)
    cnt = pd.Series(np.arange(1, len(rho) + 1), index=rho.index)
    med = rho.expanding().median()
    ok = cnt >= MIN_MONTHS
    w = pd.Series(np.where(rho > med, 1.0, float(low_weight)), index=rho.index)[ok]
    return pd.DataFrame({MKT: w}) + 0.0
