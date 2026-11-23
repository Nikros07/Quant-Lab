"""Versuchs-Register (Trials-Ledger): zählt alle getesteten Varianten im ganzen Projekt.

Zweck: Schwäche 1 aus docs/audits/UEBERSICHT.md. Deflated Sharpe (qlab/stats.py) braucht die
Zahl aller Versuche. Bisher zählte ein Aufruf nur seine eigenen Läufe. Dieses Register hält
dauerhaft fest, welche Hypothese, Strategie und Variante mit welchem Sharpe getestet wurde.
Jede Variante steht nur einmal drin: ein doppelter Eintrag wird nicht geschrieben.

Die Datei liegt standardmäßig unter results/trials_ledger.csv. Dieses Modul rechnet keine
Deflated Sharpe, es liefert nur Anzahl und Streuung der Sharpe-Werte.

Spalte sharpe: Tages-Sharpe, nicht annualisiert (qlab.metrics.sharpe_daily), so wie
qlab.stats.deflated_sharpe Versuchszahl und Streuung erwartet. scripts/run_all.py trägt
jeden Lauf unter der Hypothese "run_all" ein (seit 2026-11-23).
"""
from __future__ import annotations

import csv
import math
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

LEDGER = Path(__file__).resolve().parent.parent / "results" / "trials_ledger.csv"
COLUMNS = ["recorded_at", "hypothesis", "strategy", "variant", "sharpe", "n_obs", "source"]
_TEXT_FIELDS = ("hypothesis", "strategy", "variant", "source")


def _path(path: Path | None) -> Path:
    return LEDGER if path is None else Path(path)


def record_trial(hypothesis: str, strategy: str, variant: str, sharpe: float, n_obs: int, source: str,
                 *, path: Path | None = None, now: str | None = None) -> bool:
    """Trägt eine Variante ein. True = neue Zeile geschrieben, False = (hypothesis, strategy, variant) gab es schon."""
    for name, value in (("hypothesis", hypothesis), ("strategy", strategy), ("variant", variant)):
        if not str(value).strip():
            raise ValueError(f"{name} darf nicht leer sein")
    for name, value in zip(_TEXT_FIELDS, (hypothesis, strategy, variant, source)):
        if any(ch in str(value) for ch in (",", '"', "\n", "\r")):
            raise ValueError(f"{name} enthält unzulässige Zeichen (, \" Zeilenumbruch)")
    if int(n_obs) < 1:
        raise ValueError("n_obs muss mindestens 1 sein")
    if not math.isfinite(float(sharpe)):
        raise ValueError("sharpe muss endlich sein")

    p = _path(path)
    if p.exists():
        existing = load_trials(p)
        dup = existing[
            (existing["hypothesis"] == hypothesis)
            & (existing["strategy"] == strategy)
            & (existing["variant"] == variant)
        ]
        if len(dup) > 0:
            return False

    if now is None:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    p.parent.mkdir(parents=True, exist_ok=True)
    new_file = not p.exists()
    with open(p, "a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        if new_file:
            writer.writerow(COLUMNS)
        writer.writerow([now, hypothesis, strategy, variant, float(sharpe), int(n_obs), source])
    return True


def load_trials(path: Path | None = None) -> pd.DataFrame:
    """Alle Einträge als DataFrame mit genau COLUMNS. Fehlt die Datei, ist er leer."""
    p = _path(path)
    if not p.exists():
        return pd.DataFrame({c: pd.Series(dtype=object) for c in COLUMNS})
    df = pd.read_csv(p, dtype=str, keep_default_na=False, encoding="utf-8")
    df["sharpe"] = df["sharpe"].astype(float)
    df["n_obs"] = df["n_obs"].astype(int)
    return df[COLUMNS]


def n_trials(path: Path | None = None, hypothesis: str | None = None) -> int:
    """Anzahl der Einträge, optional nur für eine Hypothese."""
    df = load_trials(path)
    if hypothesis is not None:
        df = df[df["hypothesis"] == hypothesis]
    return int(len(df))


def sharpe_variance(path: Path | None = None) -> float:
    """Stichprobenvarianz (ddof=1) aller eingetragenen Sharpe-Werte. Bei weniger als 2 Einträgen NaN."""
    df = load_trials(path)
    if len(df) < 2:
        return float("nan")
    return float(df["sharpe"].var(ddof=1))
