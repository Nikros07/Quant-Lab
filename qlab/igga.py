"""Genetische Suche über die Parameter der Intraday-Guide-Familie (H-GA1), auf 1h-Kerzen.

Motor: `deploy/papier-ig/igpaper/engine.py` unverändert, nur mit 60-min-Kerzen. Ein Genom (Parameter-Tupel) wird einmal über die
ganze Reihe gerechnet; Trainings- und Testfenster schneiden danach nach Einstiegszeit. Das ist kausal, weil jede Session
flach schließt und die Tageszähler zurückgesetzt werden (Test `test_prefix_does_not_change_past` im Motor).

Kosten je Trade wie im Cloud-Konto: Spread pauschal je Symbol plus Gebühr je Lot, Risiko 50 USD; Ergebnis in R.
Der Holdout (ab 2026-08-21) ist für Fitness und Berichte gesperrt (`window` wirft sonst `HoldoutError`).
"""
from __future__ import annotations

import hashlib
import json
import math
import pickle
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "deploy" / "papier-ig"))
from igpaper.engine import Params, run  # noqa: E402

HOLDOUT_START = pd.Timestamp("2026-08-21", tz="UTC")
RISK_USD = 50.0
WARMUP_END = pd.Timestamp("2025-01-06", tz="UTC")   # Trades davor nicht werten (Indikator-Einschwingen)
CLOSED = ("Stopp", "Ziel", "Zeit", "Schluss")

GRID: dict[str, list] = {
    "or_min": [60, 120],
    "atr_mult": [1.0, 1.25, 1.5, 2.0, 2.5, 3.0],
    "rr": [1.0, 1.5, 2.0, 2.5, 3.0],
    "max_sig": [1, 2, 3],
    "max_loss": [1, 2, 3],
    "max_hold": [120, 180, 240, 360, 480],
    "bo_fresh": [60, 120, 180],
    "max_ext": [1.0, 1.5, 2.0, 3.0],
    "htf_len": [20, 50, 100],
    "min_left": [60, 120, 180],
    "atr_len": [10, 14, 20],
}
# Guide v5.2 Standard (A) und Full-B-nah, soweit auf 1h abbildbar
GENOME_A = {"or_min": 60, "atr_mult": 1.5, "rr": 2.0, "max_sig": 3, "max_loss": 2, "max_hold": 240, "bo_fresh": 60,
            "max_ext": 2.0, "htf_len": 50, "min_left": 180, "atr_len": 14}
GENOME_B = {**GENOME_A, "atr_mult": 2.0, "rr": 1.5, "max_sig": 2, "max_hold": 360}
FIXED = dict(core_min=60, chart_min=60, pb_min=60, fast_min=60, count_at="entry")

FOLDS = [  # (Train von, Train bis exkl., Test von, Test bis exkl.)
    ("2025-01-06", "2025-10-06", "2025-10-06", "2026-01-06"),
    ("2025-04-06", "2026-01-06", "2026-01-06", "2026-04-06"),
    ("2025-07-06", "2026-04-06", "2026-04-06", "2026-07-06"),
    ("2025-10-06", "2026-07-06", "2026-07-06", "2026-08-21"),
]


class HoldoutError(ValueError):
    pass


def folds() -> list[tuple[pd.Timestamp, ...]]:
    return [tuple(pd.Timestamp(x, tz="UTC") for x in f) for f in FOLDS]


def load_config() -> dict:
    return json.loads((ROOT / "deploy" / "papier-ig" / "config.json").read_text(encoding="utf-8"))


def genome_key(g: dict) -> tuple:
    return tuple(GRID[k].index(g[k]) for k in GRID)


def genome_from_key(key: tuple) -> dict:
    return {k: GRID[k][i] for k, i in zip(GRID, key)}


def _hash(key: tuple) -> str:
    return hashlib.sha1(repr(key).encode()).hexdigest()[:16]


def params_for(g: dict, sym_cfg: dict) -> Params:
    return Params(**FIXED, **{k: g[k] for k in GRID}, pv=sym_cfg["pv"], pv_jpy=bool(sym_cfg.get("pv_jpy", False)),
                  comm_lot=0.0)


def load_bars(dirpath: Path, symbols=("XAUUSD", "EURUSD", "USDJPY")) -> dict[str, pd.DataFrame]:
    out = {}
    for s in symbols:
        d = pd.read_csv(Path(dirpath) / f"{s}_1h.csv", index_col=0, parse_dates=True)
        d.index = pd.DatetimeIndex(d.index).tz_convert("UTC") if d.index.tz is not None else \
            pd.DatetimeIndex(d.index).tz_localize("UTC")
        out[s] = d
    return out


def trades_raw(bars: dict[str, pd.DataFrame], g: dict, cfg: dict) -> pd.DataFrame:
    """Alle abgeschlossenen Trades (Einstieg gefüllt) eines Genoms über alle Symbole, brutto, mit Kostengrößen."""
    rows = []
    for sym, df in bars.items():
        sc = cfg["symbols"][sym]
        p = params_for(g, sc)
        tr, _ = run(df, p)
        for t in tr:
            if t["why"] not in CLOSED or not np.isfinite(t["entry"]) or t["exit"] is None:
                continue
            pv = p.pv_at(t["entry"])
            rows.append((sym, t["entry_time"], t["exit_time"], t["dir"], t["entry"], t["exit"], t["dist"], pv,
                         sc["spread"], t["why"]))
    cols = ["sym", "entry_time", "exit_time", "dir", "entry", "exit", "dist", "pv", "spread", "why"]
    df = pd.DataFrame(rows, columns=cols)
    if len(df):
        df["entry_time"] = pd.to_datetime(df["entry_time"], utc=True)
        df["exit_time"] = pd.to_datetime(df["exit_time"], utc=True)
        df = df.sort_values("entry_time", kind="stable").reset_index(drop=True)
    return df


def net_r(tr: pd.DataFrame, comm_lot: float = 5.0, spread_mult: float = 1.0) -> pd.Series:
    """Netto-R je Trade: Lots = Risiko / ((Stop + Spread) x Geldwert + Gebühr); PnL = Lots x (Bewegung - Spread) x Geldwert - Gebühr."""
    if len(tr) == 0:
        return pd.Series(dtype=float)
    sp = tr["spread"].to_numpy(float) * spread_mult
    pv = tr["pv"].to_numpy(float)
    dist = tr["dist"].to_numpy(float)
    move = (tr["exit"].to_numpy(float) - tr["entry"].to_numpy(float)) * tr["dir"].to_numpy(float)
    lots = RISK_USD / ((dist + sp) * pv + comm_lot)
    pnl = lots * ((move - sp) * pv - comm_lot)
    return pd.Series(pnl / RISK_USD, index=tr.index)


class GenomeCache:
    """Plattenspeicher-Cache je Genom (teilbar zwischen Prozessen, Wiederaufnahme nach Abbruch)."""

    def __init__(self, directory: Path, bars: dict[str, pd.DataFrame], cfg: dict):
        self.dir = Path(directory)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.bars, self.cfg = bars, cfg
        self.mem: dict[tuple, pd.DataFrame] = {}

    def get(self, key: tuple) -> pd.DataFrame:
        if key in self.mem:
            return self.mem[key]
        f = self.dir / f"{_hash(key)}.pkl"
        if f.exists():
            try:
                with open(f, "rb") as fh:
                    tr = pickle.load(fh)
                self.mem[key] = tr
                return tr
            except Exception:  # halb geschriebene Datei
                pass
        tr = trades_raw(self.bars, genome_from_key(key), self.cfg)
        tmp = f.with_suffix(f".{id(self)}.tmp")
        with open(tmp, "wb") as fh:
            pickle.dump(tr, fh)
        tmp.replace(f)
        self.mem[key] = tr
        return tr

    def n_genomes(self) -> int:
        return len(list(self.dir.glob("*.pkl")))


def window(tr: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp, allow_holdout: bool = False) -> pd.DataFrame:
    """Trades mit Einstieg in [start, end). Ohne Freigabe nie über den Holdout hinaus."""
    if end > HOLDOUT_START and not allow_holdout:
        raise HoldoutError(f"Fenster endet {end:%Y-%m-%d}; Holdout ab {HOLDOUT_START:%Y-%m-%d} ist gesperrt")
    s = max(start, WARMUP_END)
    return tr[(tr["entry_time"] >= s) & (tr["entry_time"] < end)]


def fitness_from(tr: pd.DataFrame, min_trades: int = 120, spread_mult: float = 1.0) -> float:
    """Mittel-R minus 1 Standardfehler; unter `min_trades` ungültig (-inf)."""
    n = len(tr)
    if n < min_trades:
        return -math.inf
    r = net_r(tr, spread_mult=spread_mult).to_numpy()
    return float(r.mean() - r.std(ddof=1) / math.sqrt(n))


def make_fitness(cache: GenomeCache, start: pd.Timestamp, end: pd.Timestamp, min_trades: int = 120):
    def f(params: dict) -> float:
        return fitness_from(window(cache.get(genome_key(params)), start, end), min_trades)
    return f


def stats_r(r: pd.Series) -> dict:
    n = len(r)
    if n < 2:
        return {"n": n, "mean": float("nan"), "t": float("nan")}
    sd = float(r.std(ddof=1))
    return {"n": n, "mean": float(r.mean()), "t": float(r.mean() / (sd / math.sqrt(n))) if sd > 0 else float("nan"),
            "hit": float((r > 0).mean())}


def daily_r(tr: pd.DataFrame, r: pd.Series, days: pd.DatetimeIndex) -> pd.Series:
    """Summe R je Einstiegstag (UTC) über alle Symbole; Tage ohne Trade = 0."""
    if len(tr) == 0:
        return pd.Series(0.0, index=days)
    s = r.groupby(tr["entry_time"].dt.tz_convert("UTC").dt.normalize().dt.tz_localize(None)).sum()
    return s.reindex(days, fill_value=0.0)


def random_genome(rng: np.random.Generator) -> tuple:
    return tuple(int(rng.integers(len(v))) for v in GRID.values())


def neighbors(key: tuple) -> list[tuple]:
    out = []
    for j, vals in enumerate(GRID.values()):
        for d in (-1, 1):
            i = key[j] + d
            if 0 <= i < len(vals):
                out.append(key[:j] + (i,) + key[j + 1:])
    return out
