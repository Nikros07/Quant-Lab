"""Zusätzliche Risikokennzahlen aus Renditereihen (ergänzt `qlab.metrics`, ändert nichts daran).

Herkunft: Ulcer Index aus NEMI `backtest/metrics.py` (dort auf Bars), hier auf Tagesrenditen;
Drawdown-Dauer und CDaR neu. Alle Drawdowns sind NEGATIVE Anteile wie in `qlab.metrics.drawdown`,
nur `ulcer_index` und `cdar` werden als positive Beträge ausgegeben (Verlusthöhe).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from qlab.metrics import drawdown


def _nav(ret: pd.Series) -> pd.Series:
    return (1.0 + ret.dropna()).cumprod()


def ulcer_index(ret: pd.Series) -> float:
    """Quadratisches Mittel aller Drawdowns (Bruchteil, 0.05 = 5 %). Berücksichtigt Tiefe UND Dauer."""
    nav = _nav(ret)
    if nav.empty:
        return float("nan")
    dd = drawdown(nav).to_numpy()
    return float(np.sqrt(np.mean(dd ** 2)))


def drawdown_durations(ret: pd.Series) -> pd.DataFrame:
    """Alle Unterwasser-Phasen: start, ende (None = noch offen), tage, tiefe (negativ)."""
    nav = _nav(ret)
    if nav.empty:
        return pd.DataFrame(columns=["start", "end", "days", "depth"])
    dd = drawdown(nav)
    under = (dd < -1e-12).to_numpy()
    rows = []
    i, n = 0, len(dd)
    while i < n:
        if under[i]:
            j = i
            while j < n and under[j]:
                j += 1
            seg = dd.iloc[i:j]
            rows.append({"start": dd.index[i], "end": dd.index[j] if j < n else None,
                         "days": j - i, "depth": float(seg.min())})
            i = j
        else:
            i += 1
    return pd.DataFrame(rows, columns=["start", "end", "days", "depth"])


def cdar(ret: pd.Series, alpha: float = 0.05) -> float:
    """Conditional Drawdown at Risk: Mittel der schlechtesten `alpha`-Anteile aller Tages-Drawdowns (positiv)."""
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha muss in (0, 1) liegen")
    nav = _nav(ret)
    if nav.empty:
        return float("nan")
    dd = -drawdown(nav).to_numpy()
    k = max(1, int(np.ceil(alpha * len(dd))))
    return float(np.sort(dd)[-k:].mean())


def martin_ratio(ret: pd.Series, rf: float = 0.0, periods: float = 252.0) -> float:
    """(annualisierte Überrendite, arithmetisch) / Ulcer Index. NaN ohne Drawdown."""
    ui = ulcer_index(ret)
    if not np.isfinite(ui) or ui <= 0:
        return float("nan")
    return float((ret.dropna().mean() * periods - rf) / ui)
