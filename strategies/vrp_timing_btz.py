"""H27 — Varianzrisikoprämie als Aktien-Timing (Bollerslev/Tauchen/Zhou 2009). Vorab festgelegt in docs/HYPOTHESEN.md.

Regel (Monatsende t, nur Tage mit SPY-Kurs):
    RV²_t  = 252 · Mittel(r²) der letzten 21 SPY-Log-Tagesrenditen bis einschließlich t
    VRP_t  = (VIX_t / 100)² − RV²_t
    Basis: long SPY 100 %, wenn VRP_t > Median aller VRP-Monatsendwerte bis einschließlich t (mind. 36), sonst Cash.
Eine Zielzeile an jedem Monatsende (auch unverändert), Handel zur Eröffnung t+1 (Harness-Standard).
^VIX-Lücken werden höchstens 5 Zeilen mit dem letzten Wert überbrückt (nur Vergangenheit).
Varianten: `pos` (VRP_t > 0, gleicher Start nach 36 Monaten), `half` (50 % statt Cash).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from qlab.calendar import month_end_flags

SPY, VIX = "SPY", "^VIX"
MIN_MONTHS = 36
RV_DAYS = 21

SPEC = {
    "id": "vrp_timing_btz",
    "name": "H27 Varianzrisikoprämie (VIX² − RV²) als SPY-Timing",
    "family": "volpremium_timing",
    "tickers": [SPY, VIX],
    "start": "1990-01-01",
    "sources": [
        "Bollerslev, Tauchen, Zhou 2009, Expected Stock Returns and Variance Risk Premia, RFS 22(11), "
        "https://public.econ.duke.edu/~boller/Published_Papers/rfs_09.pdf",
    ],
    "params": {"mode": "median", "low_weight": 0.0},
    "variants": {"pos": {"mode": "pos"}, "half": {"low_weight": 0.5}},
    "cost_bps": {SPY: 5.0},
}


def vrp_series(spy: pd.Series, vix: pd.Series) -> pd.Series:
    """Tägliche VRP auf den SPY-Handelstagen (NaN, solange 21 Renditen fehlen)."""
    s = spy.dropna()
    v = vix.reindex(spy.index).ffill(limit=5).reindex(s.index)
    lr = np.log(s).diff()
    rv2 = 252.0 * (lr ** 2).rolling(RV_DAYS, min_periods=RV_DAYS).mean()
    return (v / 100.0) ** 2 - rv2


def weights(panel, mode: str = "median", low_weight: float = 0.0) -> pd.DataFrame:
    if mode not in ("median", "pos"):
        raise ValueError(f"mode {mode!r}")
    if not 0.0 <= low_weight < 1.0:
        raise ValueError("low_weight in [0, 1)")
    vrp = vrp_series(panel.close[SPY], panel.close[VIX])
    days = vrp.index
    me = days[month_end_flags(days).to_numpy()]
    x = vrp.loc[me].dropna()
    cnt = pd.Series(np.arange(1, len(x) + 1), index=x.index)
    med = x.expanding(min_periods=MIN_MONTHS).median()
    ok = cnt >= MIN_MONTHS
    on = (x > med) if mode == "median" else (x > 0.0)
    w = np.where(on, 1.0, float(low_weight))
    out = pd.DataFrame({SPY: pd.Series(w, index=x.index)[ok]})
    return out + 0.0
