"""Mehrfachtest-Korrektur für p-Werte (ergänzt Deflated Sharpe / PBO in `qlab.stats`).

Herkunft: Bonferroni aus Polymarket-Bot `paperbot/backtest/metrics.py`; Holm und
Benjamini-Hochberg neu, gleiche Konventionen (NaN gilt nie als signifikant).
Alle Funktionen sind rein deterministisch und nehmen ein Mapping Name -> p-Wert.
"""
from __future__ import annotations

import math
from typing import Mapping


def _check(p_values: Mapping[str, float], alpha: float) -> None:
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha muss in (0, 1) liegen")
    for k, p in p_values.items():
        p = float(p)
        if not math.isnan(p) and not 0.0 <= p <= 1.0:
            raise ValueError(f"p-Wert für {k!r} liegt ausserhalb [0, 1]: {p}")


def bonferroni(p_values: Mapping[str, float], alpha: float = 0.05) -> dict[str, bool]:
    """Signifikant, wenn p <= alpha / m. m zählt alle Tests, auch NaN-Tests (konservativ)."""
    _check(p_values, alpha)
    m = len(p_values)
    if m == 0:
        return {}
    thr = alpha / m
    return {k: (not math.isnan(float(p))) and float(p) <= thr for k, p in p_values.items()}


def holm(p_values: Mapping[str, float], alpha: float = 0.05) -> dict[str, bool]:
    """Holm-Bonferroni (Step-down). Kontrolliert wie Bonferroni die Familien-Fehlerrate, ist aber nie schwächer.

    Sortiert aufsteigend; der k-te (0-basiert) wird gegen alpha/(m-k) geprüft, beim ersten Misserfolg
    ist Schluss. NaN steht ganz hinten und besteht nie.
    """
    _check(p_values, alpha)
    m = len(p_values)
    out = {k: False for k in p_values}
    order = sorted(p_values, key=lambda k: (math.isnan(float(p_values[k])), float(p_values[k])
                                            if not math.isnan(float(p_values[k])) else 0.0))
    for rank, k in enumerate(order):
        p = float(p_values[k])
        if math.isnan(p) or p > alpha / (m - rank):
            break
        out[k] = True
    return out


def benjamini_hochberg(p_values: Mapping[str, float], q: float = 0.05) -> dict[str, bool]:
    """Benjamini-Hochberg (Kontrolle der False-Discovery-Rate, lockerer als Holm).

    Nur als Screening-Hilfe gedacht; für das Freigabe-Tor gilt Holm/Bonferroni.
    """
    _check(p_values, q)
    m = len(p_values)
    out = {k: False for k in p_values}
    valid = sorted((float(p), k) for k, p in p_values.items() if not math.isnan(float(p)))
    cutoff = -1
    for i, (p, _) in enumerate(valid, start=1):
        if p <= q * i / m:
            cutoff = i
    for i, (_, k) in enumerate(valid, start=1):
        if i <= cutoff:
            out[k] = True
    return out


def adjusted_pvalues_holm(p_values: Mapping[str, float]) -> dict[str, float]:
    """Holm-korrigierte p-Werte (monoton, auf 1 gedeckelt). NaN bleibt NaN."""
    _check(p_values, 0.5)
    m = len(p_values)
    valid = sorted((float(p), k) for k, p in p_values.items() if not math.isnan(float(p)))
    out = {k: float("nan") for k in p_values}
    running = 0.0
    for i, (p, k) in enumerate(valid):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = running
    return out
