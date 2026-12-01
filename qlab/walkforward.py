"""Walk-forward-Auswahl und Plateau-Prüfung von Parameter-Sweeps.

Herkunft: NEMI `backtest/validation.py` (`make_folds`, Idee „Auswahl auf Training, Messung auf Test")
und NEMI `backtest/montecarlo.py` (`parameter_sensitivity`). Hier umgebaut auf qlab-Konventionen:
Folds liegen auf einem echten Handelstags-Index, Strategien liefern Tagesrenditen.

Voraussetzung für `walk_forward`: Die Renditereihe jeder Variante ist KAUSAL (Rendite am Tag t hängt
nur von Daten bis t-1 ab). Das prüft `qlab.engine.check_causality`, nicht dieses Modul. Dann ist es
gleichwertig, alle Varianten einmal über den ganzen Zeitraum zu rechnen und pro Fold nur
auszuwählen; die Testfenster sehen bei der Auswahl nichts.

Ein gutes Walk-forward-Ergebnis ersetzt nicht Deflated Sharpe/PBO: jeder Sweep zählt als
Mehrfachtest und gehört in `results/trials.json`.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping, Sequence

import numpy as np
import pandas as pd

from qlab.holdout import assert_before_holdout
from qlab.metrics import sharpe_daily


@dataclass(frozen=True)
class Fold:
    index: int
    train_start: pd.Timestamp
    train_end: pd.Timestamp   # inklusive
    test_start: pd.Timestamp  # inklusive
    test_end: pd.Timestamp    # inklusive

    def __str__(self) -> str:
        return (f"Fold {self.index}: Training {self.train_start:%Y-%m-%d}..{self.train_end:%Y-%m-%d}, "
                f"Test {self.test_start:%Y-%m-%d}..{self.test_end:%Y-%m-%d}")


def make_folds(index: pd.DatetimeIndex, n_folds: int = 4, train_ratio: float = 0.6,
               anchored: bool = True, embargo: int = 0, allow_holdout: bool = False) -> list[Fold]:
    """Index in aufeinanderfolgende Trainings-/Testfenster schneiden (nach Beobachtungen, nicht Kalendertagen).

    anchored=True: Training wächst mit (nutzt die ganze Vergangenheit). False: gleitendes Fenster fester
    Länge. `embargo` Beobachtungen zwischen Trainingsende und Testbeginn werden ausgelassen (gegen
    Überlappung langer Signale). Testfenster überlappen sich nie und decken das Ende vollständig ab.
    """
    idx = pd.DatetimeIndex(index)
    assert_before_holdout(idx, "make_folds-Index", allow_holdout)
    if not idx.is_monotonic_increasing or idx.has_duplicates:
        raise ValueError("index muss streng aufsteigend sein")
    if n_folds < 1:
        raise ValueError("n_folds muss >= 1 sein")
    if not 0.0 < train_ratio < 1.0:
        raise ValueError("train_ratio muss in (0, 1) liegen")
    if embargo < 0:
        raise ValueError("embargo muss >= 0 sein")
    n = len(idx)
    first_train = int(n * train_ratio)
    rest = n - first_train
    if first_train < 2 or rest < n_folds * (embargo + 1):
        raise ValueError("zu wenige Beobachtungen für diese Aufteilung")
    edges = [first_train + (rest * i) // n_folds for i in range(n_folds + 1)]
    folds = []
    for i in range(n_folds):
        tr_end = edges[i] - 1
        te_start = edges[i] + embargo
        te_end = edges[i + 1] - 1
        if te_start > te_end:
            raise ValueError("embargo frisst ein Testfenster komplett auf")
        tr_start = 0 if anchored else max(0, edges[i] - first_train)
        folds.append(Fold(i, idx[tr_start], idx[tr_end], idx[te_start], idx[te_end]))
    return folds


def _sharpe_score(r: pd.Series) -> float:
    return sharpe_daily(r)


def walk_forward(variants: Mapping[object, pd.Series], folds: Sequence[Fold],
                 score: Callable[[pd.Series], float] | None = None) -> dict:
    """Pro Fold die Variante mit dem besten Trainings-Score wählen und NUR im Testfenster messen.

    variants: Name/Parameter -> Tagesrenditen. score: höher = besser (Default: Tages-Sharpe).
    Rückgabe:
      folds: DataFrame je Fold (gewählt, train_score, test_score, test_rank, n_test)
      oos_returns: aneinandergehängte Testrenditen der jeweils gewählten Variante
      median_test_rank: Mittel über Folds; 1.0 = gewählte Variante war im Test die beste,
                        0.0 = die schlechteste. Um 0.5 heisst: Auswahl bringt nichts.
      decay: mittlere Differenz train_score - test_score (Überanpassungs-Schwund)
    """
    if not variants:
        raise ValueError("keine Varianten")
    sc = score or _sharpe_score
    df = pd.DataFrame(dict(variants))
    rows, parts = [], []
    for f in folds:
        tr = df.loc[f.train_start:f.train_end]
        te = df.loc[f.test_start:f.test_end]
        tr_scores = {c: sc(tr[c].dropna()) for c in df.columns}
        finite = {c: s for c, s in tr_scores.items() if np.isfinite(s)}
        if not finite:
            rows.append({"fold": f.index, "selected": None, "train_score": np.nan, "test_score": np.nan,
                         "test_rank": np.nan, "n_test": len(te)})
            continue
        # Gleichstand: erste Variante in Eingabereihenfolge (deterministisch).
        best = max(finite, key=lambda c: (finite[c], -list(df.columns).index(c)))
        te_scores = pd.Series({c: sc(te[c].dropna()) for c in df.columns}).dropna()
        if len(te_scores) > 1 and best in te_scores:
            rank = float((te_scores < te_scores[best]).sum() / (len(te_scores) - 1))
        else:
            rank = np.nan
        rows.append({"fold": f.index, "selected": best, "train_score": finite[best],
                     "test_score": float(te_scores.get(best, np.nan)), "test_rank": rank, "n_test": len(te)})
        parts.append(te[best])
    table = pd.DataFrame(rows)
    oos = pd.concat(parts) if parts else pd.Series(dtype=float)
    return {"folds": table, "oos_returns": oos,
            "median_test_rank": float(table["test_rank"].median()) if table["test_rank"].notna().any() else np.nan,
            "decay": float((table["train_score"] - table["test_score"]).mean())}


def parameter_sensitivity(results: Mapping[float, float], higher_is_better: bool = True,
                          tolerance: float = 0.20, min_plateau_points: int = 3,
                          min_plateau_fraction: float = 0.25, flat_tolerance: float = 0.02) -> dict:
    """Stabiles Plateau oder isolierter Ausreisser? (aus NEMI übernommen, gleiche Logik und Schwellen)

    Vom Optimum aus nach links/rechts laufen, solange die Kennzahl innerhalb `tolerance * scale` bleibt,
    scale = max(|Optimum|, Spannweite). verdict: stable_plateau / narrow_plateau / isolated_peak /
    insufficient_data. robust_value = Plateaumitte (nicht die Spitze).
    """
    pairs = sorted((float(k), float(v)) for k, v in results.items()
                   if np.isfinite(float(k)) and np.isfinite(float(v)))
    n = len(pairs)
    out = {"n_points": n, "verdict": "insufficient_data", "best_value": None, "best_metric": None,
           "plateau_values": (), "plateau_points": 0, "plateau_fraction": None,
           "neighbour_drop": None, "relative_spread": None, "is_flat": None, "robust_value": None}
    if n < 3:
        return out
    params = np.array([p for p, _ in pairs])
    metrics = np.array([m for _, m in pairs])
    o = metrics if higher_is_better else -metrics
    bi = int(np.argmax(o))
    best_o = float(o[bi])
    spread = float(best_o - o.min())
    scale = max(abs(best_o), spread)
    degenerate = scale <= 1e-12
    rel = 0.0 if degenerate else spread / scale
    thr = best_o if degenerate else best_o - tolerance * scale
    ok = o >= thr - 1e-12
    lo = hi = bi
    while lo - 1 >= 0 and ok[lo - 1]:
        lo -= 1
    while hi + 1 < n and ok[hi + 1]:
        hi += 1
    pts = hi - lo + 1
    total = float(params[-1] - params[0])
    frac = float(params[hi] - params[lo]) / total if total > 0 else pts / n
    nb = [i for i in (bi - 1, bi + 1) if 0 <= i < n]
    drop = 0.0 if degenerate else float(np.mean((best_o - o[nb]) / scale))
    centre = 0.5 * (params[lo] + params[hi])
    ri = lo + int(np.argmin(np.abs(params[lo:hi + 1] - centre)))
    if pts >= min_plateau_points and frac >= min_plateau_fraction:
        verdict = "stable_plateau"
    elif pts >= 2:
        verdict = "narrow_plateau"
    else:
        verdict = "isolated_peak"
    out.update(verdict=verdict, best_value=float(params[bi]), best_metric=float(metrics[bi]),
               plateau_values=tuple(float(p) for p in params[lo:hi + 1]), plateau_points=int(pts),
               plateau_fraction=frac, neighbour_drop=drop, relative_spread=rel,
               is_flat=bool(rel < flat_tolerance), robust_value=float(params[ri]))
    return out
