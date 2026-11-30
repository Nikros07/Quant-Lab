"""Gemeinsame Helfer für H23–H26: Ken-French-Branchen als Panel, Monatsrenditen aus Tagesdaten.

Kein Strategie-Modul (führender Unterstrich). Das Panel hat open == close (qlab.data.panel_from_returns):
Ein Signal von Tag t wird zum Schlusskurs von t+1 gehandelt.

Spalten: die Branchen der gewählten French-Datei, `MKT` (Mkt-RF + RF, handelbar gedacht) und `RFIDX`
(aufgezinster RF als Index, nur Rechengröße: keine Strategie gewichtet ihn).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from qlab.calendar import month_end_flags
from qlab.data import Panel, french, panel_from_returns

MKT = "MKT"
RFIDX = "RFIDX"


def build_panel(ind_ret: pd.DataFrame, mkt_ret: pd.Series | None = None, rf: pd.Series | None = None) -> Panel:
    """Panel aus Tagesrenditen der Branchen (+ optional Markt und RF)."""
    df = ind_ret.astype(float).copy()
    if mkt_ret is not None:
        df[MKT] = mkt_ret.reindex(df.index).astype(float)
    if rf is not None:
        df[RFIDX] = rf.reindex(df.index).astype(float)
    return panel_from_returns(df)


def load_industries(dataset: str, with_market: bool = True) -> Panel:
    ind = french(dataset, daily=True)
    if not with_market:
        return build_panel(ind)
    ff = french("F-F_Research_Data_Factors", daily=True)
    return build_panel(ind, ff["Mkt-RF"] + ff["RF"], ff["RF"])


def industry_columns(panel: Panel) -> list[str]:
    return [c for c in panel.close.columns if c not in (MKT, RFIDX)]


def month_end_index(close: pd.DataFrame) -> pd.DatetimeIndex:
    """Monatsend-Handelstage (kausal nach qlab.calendar.month_end_flags)."""
    f = month_end_flags(close.index)
    return close.index[f.to_numpy()]


def monthly_returns(close: pd.DataFrame) -> pd.DataFrame:
    """Rendite von Monatsende zu Monatsende, Index = Monatsend-Tag. Erste Zeile NaN."""
    me = month_end_index(close)
    return close.loc[me].pct_change()


def emit_on_change(w: pd.Series) -> pd.Series:
    """Nur Zeilen bei Zustandswechsel (und die erste gültige Zeile)."""
    w = w.dropna()
    if len(w) == 0:
        return w
    chg = w.ne(w.shift(1))
    chg.iloc[0] = True
    return w[chg]
