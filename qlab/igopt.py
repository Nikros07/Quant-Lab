"""H-GA4: breite genetische Optimierung der Intraday-Guide-Logik auf der langen MT5-Historie (5-min-Kerzen, Live-Engine).

Ein Genom gilt fuer alle drei Symbole (keine Anpassung an ein Symbol oder einen Datensatz). Es enthaelt Zahlen (Stop, Ziel, Haltedauer ...)
und Logik-Schalter (Filter an/aus, Ausbruch/Ruecksetzer, Session). Fitness nur im Trainingsfenster; Holdout (ab 2024-12-22) ist gesperrt.
"""
from __future__ import annotations

import hashlib
import math
import pickle
from pathlib import Path

import numpy as np
import pandas as pd

from qlab import igbt

HOLDOUT_START = pd.Timestamp("2024-12-22", tz="UTC")
DATA_START = pd.Timestamp("2019-01-07", tz="UTC")
WARM = pd.Timedelta(days=45)

SESSIONS = {"London": {"tz": "Europe/London", "sess_start_min": 8 * 60, "sess_len": 510},
            "NewYork": {"tz": "America/New_York", "sess_start_min": 9 * 60 + 30, "sess_len": 390}}
TRIGGERS = {"beide": (True, True), "ausbruch": (True, False), "ruecksetzer": (False, True)}

GRID: dict[str, list] = {
    "or_min": [15, 30, 45, 60],
    "atr_mult": [1.0, 1.5, 2.0, 2.5, 3.0, 4.0],
    "rr": [1.0, 1.5, 2.0, 3.0],
    "max_sig": [1, 2, 3],
    "max_loss": [1, 2, 3],
    "max_hold": [120, 240, 360, 480],
    "bo_fresh": [30, 60, 120],
    "max_ext": [1.0, 2.0, 3.0],
    "htf_len": [20, 50, 100],
    "min_left": [120, 180, 240],
    "atr_len": [10, 14, 20],
    "use_htf": [True, False],
    "use_dref": [True, False],
    "use_vwap": [True, False],
    "trigger": list(TRIGGERS),
    "session": list(SESSIONS),
}
GUIDE = {"or_min": 30, "atr_mult": 1.5, "rr": 2.0, "max_sig": 3, "max_loss": 2, "max_hold": 240, "bo_fresh": 60, "max_ext": 2.0,
         "htf_len": 50, "min_left": 180, "atr_len": 14, "use_htf": True, "use_dref": True, "use_vwap": True,
         "trigger": "beide", "session": "London"}

# Folds: Training 3 Jahre, Test 1 Jahr (Tests: 2022, 2023, 2024 bis zum Holdout)
FOLDS = [("2019-01-07", "2022-01-01", "2022-01-01", "2023-01-01"),
         ("2020-01-01", "2023-01-01", "2023-01-01", "2024-01-01"),
         ("2021-01-01", "2024-01-01", "2024-01-01", "2024-12-22")]
MIN_TRADES_TRAIN = 400


class HoldoutError(ValueError):
    pass


def folds(spec=None) -> list[tuple[pd.Timestamp, ...]]:
    return [tuple(pd.Timestamp(x, tz="UTC") for x in f) for f in (spec or FOLDS)]


def key(g: dict) -> tuple:
    return tuple(GRID[k].index(g[k]) for k in GRID)


def genome(k: tuple) -> dict:
    return {n: GRID[n][i] for n, i in zip(GRID, k)}


def overrides(g: dict) -> dict:
    """Genom -> Params-Ueberschreibungen fuer den Motor (live-gleiche Namen)."""
    o = {k: g[k] for k in ("or_min", "atr_mult", "rr", "max_sig", "max_loss", "max_hold", "bo_fresh", "max_ext", "htf_len",
                           "min_left", "atr_len", "use_htf", "use_dref", "use_vwap")}
    o["allow_bo"], o["allow_pb"] = TRIGGERS[g["trigger"]]
    o.update(SESSIONS[g["session"]])
    return o


def _h(k, tag) -> str:
    return hashlib.sha1(repr((k, tag)).encode()).hexdigest()[:16]


class Evaluator:
    """Rechnet ein Genom auf [von - Einschwingzeit, bis) ueber alle Symbole und haelt das Ergebnis auf der Platte (prozessuebergreifend)."""

    def __init__(self, bars: dict[str, pd.DataFrame], cache_dir: Path, cfg: dict | None = None):
        self.bars, self.dir, self.cfg = bars, Path(cache_dir), cfg or igbt.load_config()
        self.dir.mkdir(parents=True, exist_ok=True)
        self.mem: dict = {}

    def trades(self, k: tuple, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
        if end > HOLDOUT_START:
            raise HoldoutError(f"Lauf bis {end:%Y-%m-%d} reicht in den Holdout (ab {HOLDOUT_START:%Y-%m-%d})")
        tag = (str(start.date()), str(end.date()))
        mk = (k, tag)
        if mk in self.mem:
            return self.mem[mk]
        f = self.dir / f"{_h(k, tag)}.pkl"
        if f.exists():
            try:
                tr = pickle.load(open(f, "rb"))
                self.mem[mk] = tr
                return tr
            except Exception:  # noqa: BLE001
                pass
        o = overrides(genome(k))
        parts = []
        for sym, df in self.bars.items():
            d = df[(df.index >= start - WARM) & (df.index < end)]
            if len(d) < 500:
                continue
            parts.append(igbt.account_trades(d, sym, "full", o, self.cfg))
        tr = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
        if len(tr):
            tr = tr[(tr["entry_time"] >= start) & (tr["entry_time"] < end)].sort_values("entry_time", kind="stable").reset_index(drop=True)
        tmp = f.with_suffix(f".{id(self)}.tmp")
        pickle.dump(tr, open(tmp, "wb"))
        tmp.replace(f)
        self.mem[mk] = tr
        return tr


def fitness(tr: pd.DataFrame, min_trades: int = MIN_TRADES_TRAIN) -> float:
    """Mittel-R minus 1 Standardfehler (gepoolt); zu wenige Trades = ungueltig."""
    n = len(tr)
    if n < min_trades:
        return -math.inf
    r = igbt.net_r(tr).to_numpy()
    return float(r.mean() - r.std(ddof=1) / math.sqrt(n))


def train_fitness_fn(ev: Evaluator, fold: tuple):
    ts, te, _, tend = fold

    def f(params: dict) -> float:
        k = key(params)
        tr = ev.trades(k, ts, tend)                    # Lauf ueber Training + Test (kausal), die Fitness sieht nur das Training
        return fitness(tr[tr["entry_time"] < te])
    return f


def random_key(rng: np.random.Generator) -> tuple:
    return tuple(int(rng.integers(len(v))) for v in GRID.values())
