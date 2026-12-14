"""Holdout-Sperre: Daten ab 2023-01-01 sind für Entwicklung und Auswahl gesperrt (CLAUDE.md, Regel 3/4).

Wer den Holdout bewusst öffnet (nur nach bestandenem Vorab-Kriterium, einmal, mit Eintrag in
results/holdout_log.json), übergibt `allow_holdout=True`. Alles andere bricht ab.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

HOLDOUT_START = pd.Timestamp("2023-01-01")


class HoldoutError(ValueError):
    pass


def assert_before_holdout(obj, what: str = "Daten", allow: bool = False) -> None:
    """Wirft HoldoutError, wenn `obj` (Index, Series oder DataFrame mit Datumsindex) Tage ab HOLDOUT_START enthält.

    Reihen ohne Datumsindex (z. B. numpy-Arrays) können nicht geprüft werden und gehen durch.
    """
    if allow:
        return
    idx = obj if isinstance(obj, pd.Index) else getattr(obj, "index", None)
    if not isinstance(idx, pd.DatetimeIndex) or len(idx) == 0:
        return
    last = idx.max()
    if last >= HOLDOUT_START:
        raise HoldoutError(f"{what} reichen bis {last:%Y-%m-%d}; Holdout ab {HOLDOUT_START:%Y-%m-%d} ist gesperrt "
                           f"(bewusst öffnen nur mit allow_holdout=True und Eintrag in results/holdout_log.json)")
