"""H31 — Branchen führen den Markt, Mittelwert-Kombination (Hong/Torous/Valkanov 2007; Rapach/Strauss/Zhou 2010).
Vorab festgelegt in docs/HYPOTHESEN.md.

Daten: Ken French 30 Branchen täglich (zu Monatsrenditen verkettet), MKT, RF (als Index RFIDX), ab 1926-07.
Monat p = Monatsende-Zeile. x_j(s) = Branchen-Überrendite j im Monat s, y(s) = Markt-Überrendite im Monat s.
Regel (Monatsende t = Monat p): je Branche OLS über alle Paare (x_j(s), y(s+1)) mit s+1 ≤ p (mind. 240 Paare):
    f_j = a_j + b_j · x_j(p);  F = Mittel der f_j.
    Basis `mv`:  w = clip(F / (3 · σ²), 0, 1), σ² = Varianz (ddof 1) von y der letzten 60 Monate bis p.
    `sign`:      w = 1, wenn F > 0, sonst 0.
    `above_hm`:  w = 1, wenn F > Mittel der y(s+1) derselben Stichprobe, sonst 0.
Zielzeile an jedem Monatsende, Handel Schluss t+1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from strategies._french_panel import MKT, RFIDX, industry_columns, load_industries, monthly_returns

MIN_PAIRS = 240
GAMMA = 3.0
VAR_MONTHS = 60

SPEC = {
    "id": "industry_lead_combo_htv",
    "name": "H31 Branchen-Vorlauf, Kombinationsprognose der Marktrendite (French 30)",
    "family": "predictive_combo",
    "tickers": [],
    "start": "1926-07-01",
    "sources": [
        "Hong, Torous, Valkanov 2007, Do industries lead stock markets?, JFE 83(2), 367-396",
        "Rapach, Strauss, Zhou 2010, Out-of-sample equity premium prediction: combination forecasts, RFS 23(2)",
    ],
    "params": {"mode": "mv"},
    "variants": {"sign": {"mode": "sign"}, "above_hm": {"mode": "above_hm"}},
}


def load():
    return load_industries("30_Industry_Portfolios")


def combo_forecast(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """F[p] und historischer Mittelwert hm[p] je Monat p (NaN bei zu wenig Paaren).

    x: (T, J) Branchen-Überrenditen, y: (T,) Markt-Überrenditen, gleiche Monatszeilen.
    """
    T, J = x.shape
    F = np.full(T, np.nan)
    hm = np.full(T, np.nan)
    for p in range(1, T):
        xs, ys = x[:p], y[1:p + 1]                    # Paare (x(s), y(s+1)), s+1 <= p
        ok = np.isfinite(ys) & np.isfinite(xs).all(axis=1)
        if ok.sum() < MIN_PAIRS or not np.isfinite(x[p]).all():
            continue
        xs, ys = xs[ok], ys[ok]
        mx, my = xs.mean(axis=0), ys.mean()
        b = ((xs - mx) * (ys - my)[:, None]).sum(axis=0) / ((xs - mx) ** 2).sum(axis=0)
        a = my - b * mx
        F[p] = float(np.mean(a + b * x[p]))
        hm[p] = my
    return F, hm


def weights(panel, mode: str = "mv") -> pd.DataFrame:
    if mode not in ("mv", "sign", "above_hm"):
        raise ValueError(f"mode {mode!r}")
    cols = industry_columns(panel)
    m = monthly_returns(panel.close[cols + [MKT, RFIDX]])
    rf = m[RFIDX]
    x = m[cols].sub(rf, axis=0).to_numpy(float)
    y = (m[MKT] - rf).to_numpy(float)
    F, hm = combo_forecast(x, y)
    var = pd.Series(y, index=m.index).rolling(VAR_MONTHS, min_periods=VAR_MONTHS).var(ddof=1).to_numpy()
    if mode == "mv":
        w = np.clip(F / (GAMMA * var), 0.0, 1.0)
    elif mode == "sign":
        w = np.where(F > 0, 1.0, 0.0)
    else:
        w = np.where(F > hm, 1.0, 0.0)
    valid = np.isfinite(F) & (np.isfinite(var) if mode == "mv" else True)
    s = pd.Series(w, index=m.index)[valid]
    return pd.DataFrame({MKT: s}) + 0.0
