"""H24 — Absorptionsquote (Kritzman/Li/Page/Rigobon 2011): steigende Branchen-Kopplung -> Aktien reduzieren.
Vorab festgelegt in docs/HYPOTHESEN.md.

Daten: Ken French 30 Branchen täglich + Gesamtmarkt (MKT), ab 1926-07. Panel mit open == close: Handel Schluss t+1.
Regel (jeder Tag t):
    Kovarianz der 30 Branchen-Tagesrenditen der letzten 500 Tage (bis einschließlich t), exponentiell gewichtet
    (Halbwertszeit 250 Tage, gewichteter Mittelwert abgezogen). AR_t = Summe der 6 größten Eigenwerte / Spur.
    ΔAR_t = (Mittel AR der letzten 15 Tage − Mittel AR der letzten 252 Tage) / Std AR der letzten 252 Tage (ddof 1).
    Gewicht MKT: 1,0 bei ΔAR ≤ −k, 0,0 bei ΔAR ≥ +k, sonst 0,5 (Basis k = 1).
Zeilen nur bei Zustandswechsel. Varianten: `binary` (1,0 außer ΔAR ≥ +1 -> 0), `bands15` (k = 1,5).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from strategies._french_panel import MKT, emit_on_change, industry_columns, load_industries

WINDOW = 500
HALF_LIFE = 250.0
SHORT, LONG = 15, 252

SPEC = {
    "id": "absorption_ratio_kritzman",
    "name": "H24 Absorptionsquote (Shift ±1σ) als Markt-Timing, French 30 Branchen",
    "family": "structure_timing",
    "tickers": [],
    "start": "1926-07-01",
    "sources": [
        "Kritzman, Li, Page, Rigobon 2011, Principal Components as a Measure of Systemic Risk, "
        "Journal of Portfolio Management 37(4)",
    ],
    "params": {"k": 1.0, "binary": False},
    "variants": {"binary": {"binary": True}, "bands15": {"k": 1.5}},
}


def load():
    return load_industries("30_Industry_Portfolios")


def absorption_ratio(ret: np.ndarray, n_eig: int, window: int = WINDOW, half_life: float = HALF_LIFE) -> np.ndarray:
    """AR je Zeile (NaN, bis `window` Renditen vorliegen). ret: Zeilen = Tage, Spalten = Branchen, ohne NaN."""
    n = ret.shape[0]
    out = np.full(n, np.nan)
    age = np.arange(window - 1, -1, -1, dtype=float)          # 0 = jüngster Tag
    wts = 0.5 ** (age / half_life)
    wts /= wts.sum()
    for t in range(window - 1, n):
        x = ret[t - window + 1:t + 1]
        mu = wts @ x
        xc = x - mu
        cov = (xc * wts[:, None]).T @ xc
        ev = np.linalg.eigvalsh(cov)
        tot = ev.sum()
        out[t] = ev[-n_eig:].sum() / tot if tot > 0 else np.nan
    return out


def delta_ar(ar: pd.Series) -> pd.Series:
    sd = ar.rolling(LONG, min_periods=LONG).std(ddof=1)
    return (ar.rolling(SHORT, min_periods=SHORT).mean() - ar.rolling(LONG, min_periods=LONG).mean()) / sd


def weights(panel, k: float = 1.0, binary: bool = False) -> pd.DataFrame:
    cols = industry_columns(panel)
    close = panel.close[cols]
    ret = close.pct_change().iloc[1:]
    ret = ret.dropna()
    n_eig = max(1, round(len(cols) / 5))
    ar = pd.Series(absorption_ratio(ret.to_numpy(float), n_eig), index=ret.index)
    d = delta_ar(ar).dropna()
    if binary:
        w = pd.Series(np.where(d >= k, 0.0, 1.0), index=d.index)
    else:
        w = pd.Series(np.where(d <= -k, 1.0, np.where(d >= k, 0.0, 0.5)), index=d.index)
    return pd.DataFrame({MKT: emit_on_change(w)}) + 0.0
