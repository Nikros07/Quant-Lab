"""Prueft config.json vor dem Lauf und nennt Fehler in Klartext (statt KeyError mitten im Lauf).

Prueft nur die Form der Konfiguration, rechnet nichts. Eine gueltige Konfiguration veraendert nie das Ergebnis eines Laufs.
"""
from __future__ import annotations

import dataclasses
import re

import pandas as pd

from .engine import Params
from .ledger import Rules

VARIANTEN = ("full", "lite")
GRUPPEN = ("haupt", "variante", "muenze")
_HHMM = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _felder(cls) -> set[str]:
    return {f.name for f in dataclasses.fields(cls)}


def _zeit_mit_zone(wert, wo: str, fehler: list[str]) -> None:
    try:
        ts = pd.Timestamp(wert)
    except (ValueError, TypeError):
        fehler.append(f"{wo}: '{wert}' ist keine gueltige Zeit")
        return
    if ts.tzinfo is None:
        fehler.append(f"{wo}: '{wert}' braucht eine Zeitzone (z. B. 2026-12-03T00:00:00+01:00)")


def validate(cfg: dict) -> list[str]:
    """Liste der Probleme (leer = in Ordnung)."""
    fehler: list[str] = []
    for k in ("start", "ftmo", "symbols", "accounts"):
        if k not in cfg:
            fehler.append(f"Schluessel '{k}' fehlt")
    if fehler:
        return fehler

    _zeit_mit_zone(cfg["start"], "start", fehler)

    rules_felder = _felder(Rules)
    for k in cfg["ftmo"]:
        if k not in rules_felder:
            fehler.append(f"ftmo.{k}: unbekannte Regel (erlaubt: {', '.join(sorted(rules_felder))})")
    for i, w in enumerate(cfg["ftmo"].get("entry_windows_berlin", [])):
        if len(w) != 2 or not all(isinstance(x, str) and _HHMM.match(x) for x in w) or w[0] >= w[1]:
            fehler.append(f"ftmo.entry_windows_berlin[{i}]: erwartet ['HH:MM', 'HH:MM'] mit Beginn vor Ende, gefunden {w}")

    if not cfg["symbols"]:
        fehler.append("symbols ist leer")
    for sym, s in cfg["symbols"].items():
        if not s.get("yahoo"):
            fehler.append(f"symbols.{sym}: 'yahoo' (Kurssymbol) fehlt")
        for k in ("pv", "lot_step", "min_lot"):
            if k in s and not (isinstance(s[k], (int, float)) and s[k] > 0):
                fehler.append(f"symbols.{sym}.{k}: muss eine Zahl > 0 sein, gefunden {s[k]!r}")
        if "pv" not in s:
            fehler.append(f"symbols.{sym}: 'pv' (Geldwert je 1,0 Kursbewegung und Lot) fehlt")

    params_felder = _felder(Params)
    namen: set[str] = set()
    if not cfg["accounts"]:
        fehler.append("accounts ist leer")
    for i, a in enumerate(cfg["accounts"]):
        name = a.get("name")
        wo = f"accounts[{i}] '{name}'"
        if not name or not isinstance(name, str):
            fehler.append(f"accounts[{i}]: 'name' fehlt")
        elif name in namen:
            fehler.append(f"{wo}: Name doppelt (Konten wuerden sich ueberschreiben)")
        else:
            namen.add(name)
        if a.get("variant") not in VARIANTEN:
            fehler.append(f"{wo}: variant muss {' oder '.join(VARIANTEN)} sein, gefunden {a.get('variant')!r}")
        if a.get("gruppe", "haupt") not in GRUPPEN:
            fehler.append(f"{wo}: gruppe muss eine von {', '.join(GRUPPEN)} sein, gefunden {a.get('gruppe')!r}")
        if a.get("start"):
            _zeit_mit_zone(a["start"], f"{wo}.start", fehler)
        for k in a.get("params") or {}:
            if k not in params_felder:
                fehler.append(f"{wo}.params.{k}: unbekannte Stellschraube")
        cp = (a.get("params") or {}).get("coin_prob", 0)
        if not (isinstance(cp, (int, float)) and 0 <= cp <= 1):
            fehler.append(f"{wo}.params.coin_prob: muss zwischen 0 und 1 liegen, gefunden {cp!r}")
        for k in a.get("rules") or {}:
            if k not in rules_felder:
                fehler.append(f"{wo}.rules.{k}: unbekannte Regel")
    return fehler
