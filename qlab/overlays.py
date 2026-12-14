"""Drawdown-Bremse als Overlay (Roadmap Phase 5: rollierendes Fenster, NICHT Allzeithoch).

Herkunft: Leiter-Logik aus NEMI `risk/sizing.py::drawdown_multiplier_from_ladder` (schlechteste
Schwelle zuerst, NaN -> 0, falsch sortierte Leiter -> Fehler). Neu: Drawdown gegen das Hoch der
letzten `window` Beobachtungen statt gegen das Allzeithoch, und streng kausal (Multiplikator für
Tag t nutzt nur Renditen bis t-1).

Die Bremse misst den Drawdown der UNGEBREMSTEN Strategie (Schattenkurve). Würde sie die eigene,
gebremste Kurve messen, bliebe sie nach einem Stopp auf 0 ewig stehen (keine Rendite -> kein neues
Hoch). Für exakte Kosten den Multiplikator auf die Zielgewichte anwenden (`scale_weights`) und neu
durch `qlab.engine.run_backtest` rechnen; `apply_to_returns` ist nur eine Näherung ohne Kosten.
"""
from __future__ import annotations

import math
from typing import Sequence

import numpy as np
import pandas as pd

Ladder = Sequence[tuple[float, float]]


def _check_ladder(ladder: Ladder) -> None:
    th = [t for t, _ in ladder]
    if any(a <= b for a, b in zip(th, th[1:])):
        raise ValueError(f"Leiter muss schlechteste Schwelle zuerst haben (streng fallend), bekam {th}")
    for t, m in ladder:
        if not 0.0 < t < 1.0 or not 0.0 <= m <= 1.0:
            raise ValueError(f"ungültige Stufe ({t}, {m}): Schwelle in (0,1), Multiplikator in [0,1]")


def ladder_multiplier(current_drawdown: float, ladder: Ladder) -> float:
    """Multiplikator für einen Drawdown (Betrag, Vorzeichen egal). NaN -> 0.0, unter allen Schwellen -> 1.0."""
    _check_ladder(ladder)
    dd = abs(float(current_drawdown))
    if math.isnan(dd):
        return 0.0
    for t, m in ladder:
        if dd >= t:
            return float(m)
    return 1.0


def rolling_drawdown(ret: pd.Series, window: int) -> pd.Series:
    """Drawdown (negativ) gegen das Hoch der letzten `window` NAV-Werte, inkl. Startwert 1.0 im ersten Fenster."""
    if window < 1:
        raise ValueError("window muss >= 1 sein")
    nav = (1.0 + ret.fillna(0.0)).cumprod()
    padded = pd.concat([pd.Series([1.0]), pd.Series(nav.to_numpy())], ignore_index=True)
    peak = padded.rolling(window + 1, min_periods=1).max().iloc[1:].to_numpy()
    return pd.Series(nav.to_numpy() / peak - 1.0, index=ret.index)


def brake_multiplier(ret: pd.Series, ladder: Ladder, window: int = 252) -> pd.Series:
    """Kausaler Multiplikator je Tag: Stufe aus dem rollierenden Drawdown bis Vortag. Erster Tag = 1.0."""
    _check_ladder(ladder)
    dd = rolling_drawdown(ret, window).shift(1)
    vals = [1.0 if pd.isna(d) else ladder_multiplier(d, ladder) for d in dd.to_numpy()]
    vals[0] = 1.0
    return pd.Series(vals, index=ret.index, name="brake")


def apply_to_returns(ret: pd.Series, mult: pd.Series, cash: pd.Series | float = 0.0) -> pd.Series:
    """Näherung: m*r + (1-m)*cash. Ohne Handelskosten für die Gewichtsänderungen."""
    m = mult.reindex(ret.index).fillna(1.0)
    c = cash.reindex(ret.index).fillna(0.0) if isinstance(cash, pd.Series) else float(cash)
    return m * ret + (1.0 - m) * c


def scale_weights(target: pd.DataFrame, mult: pd.Series) -> pd.DataFrame:
    """Zielgewichte zeilenweise skalieren (Rest bleibt Cash). Für den exakten Lauf durch die Engine.

    Zeitachse: `brake_multiplier` liefert für Tag t einen Wert aus Renditen bis t-1. Die Engine liest
    Zielgewichte am Schluss t und handelt zur Eröffnung t+1. Unverschoben benutzt bremst das Overlay
    also einen Tag später als möglich (konservativ, sicher kausal). `mult.shift(-1)` wäre ebenfalls
    kausal (Wert für t+1 nutzt Renditen bis t, am Schluss t bekannt), nur muss der letzte Tag dann
    aufgefüllt werden.
    """
    m = mult.reindex(target.index).fillna(1.0)
    return target.mul(m, axis=0)
