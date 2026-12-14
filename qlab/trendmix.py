"""Multi-Symbol-Trend-Mix (H-MS1/H-MS2): Zeitreihen- + Querschnitts-Momentum, Risikoparität je Klasse, Ziel-Vol.

Vorab-Festlegung: `results/PREREG_hms_2026-11-30.md`. Alles deterministisch, nur numpy/pandas.

Zeitkonvention (wie H11/H12): Entscheidung am Schluss von Tag t (nur Daten bis t), Ausführung zum Schluss von t+1,
wirksam für die Rendite ab Tag t+2. `check_causality` in den Tests prüft das.

Eingabe ist eine Matrix täglicher ÜBERRENDITEN je Symbol (`excess`), dazu die Kurse für die Momentum-Rückblicke.
Konto-Rendite H-MS1 (CFD, Konto ohne Zins):  sum_i p_i x_i - Spread|dp| - Aufschlag sum|p| / 252.
Konto-Rendite H-MS2 (Depot, Cash verzinst):   rf + sum_i p_i x_i - Gebühr|dp| - TER sum|p| / 252.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd

TRADING_DAYS = 252
MONTH = 21

GENES: dict[str, tuple] = {
    "lb_a": (1, 2, 3, 4, 6, 9),
    "lb_b": (6, 9, 12, 15),
    "w_xs": (0.0, 0.25, 0.5, 0.75),
    "vol_hl": (10, 20, 40, 60),
    "port_vol": (0.06, 0.08, 0.10, 0.12, 0.15),
    "max_gross": (1.0, 1.5, 2.0, 3.0),
    "short_eq": (0, 1),
    "rebal": (5, 21),
    "cw": (0, 1),
}


@dataclass(frozen=True)
class Params:
    lb_a: int = 6
    lb_b: int = 12
    w_xs: float = 0.0
    vol_hl: int = 40
    port_vol: float = 0.10
    max_gross: float = 2.0
    short_eq: int = 1
    rebal: int = 21
    cw: int = 1

    def key(self) -> tuple:
        return tuple(getattr(self, g) for g in GENES)


DEFAULT_MS1 = Params()
DEFAULT_MS2 = Params(max_gross=1.0, short_eq=0)


@dataclass(frozen=True)
class Costs:
    spread_bps: dict = field(default_factory=dict)  # je Klasse, je Seite
    carry_pa: float = 0.02                           # Aufschlag (CFD) bzw. TER (ETF) auf sum|p|
    cash_rf: bool = False                            # Depot: freies Cash verzinst

    def per_symbol(self, classes: list[str]) -> np.ndarray:
        return np.array([self.spread_bps.get(c, 5.0) for c in classes], float) / 1e4


COSTS_MS1 = Costs(spread_bps={"equity": 3.0, "fx": 2.0, "bond": 3.0, "commodity": 5.0}, carry_pa=0.02, cash_rf=False)
COSTS_MS2 = Costs(spread_bps={"equity": 5.0, "fx": 5.0, "bond": 5.0, "commodity": 5.0}, carry_pa=0.003, cash_rf=True)


class Universe:
    """Vorberechnete Bausteine für schnelle Auswertung vieler Parameter (GA)."""

    def __init__(self, close: pd.DataFrame, excess: pd.DataFrame, classes: dict[str, str], rf: pd.Series,
                 min_hist: int = 252, cov_span: int = 120):
        if not close.index.equals(excess.index):
            raise ValueError("close und excess brauchen denselben Index")
        self.index = close.index
        self.symbols = list(close.columns)
        self.classes = [classes[s] for s in self.symbols]
        self.class_names = sorted(set(self.classes))
        self.class_id = np.array([self.class_names.index(c) for c in self.classes])
        self.is_equity = np.array([c == "equity" for c in self.classes])
        self.close = close.to_numpy(float)
        self.x = np.nan_to_num(excess.to_numpy(float))
        self.rf = rf.reindex(self.index).fillna(0.0).to_numpy(float)
        n_obs = np.cumsum(np.isfinite(close.to_numpy(float)), axis=0)
        self.valid = n_obs >= min_hist
        raw = close.pct_change(fill_method=None).to_numpy(float)
        self.raw = np.nan_to_num(raw)
        self._mom: dict[int, np.ndarray] = {}
        self._sig: dict[int, np.ndarray] = {}
        self.cov = self._ewma_cov(cov_span)

    def mom(self, months: int) -> np.ndarray:
        if months not in self._mom:
            L = months * MONTH
            c = self.close
            m = np.full_like(c, np.nan)
            m[L:] = c[L:] / c[:-L] - 1.0
            self._mom[months] = m
        return self._mom[months]

    def sigma(self, hl: int) -> np.ndarray:
        if hl not in self._sig:
            s = pd.DataFrame(self.raw ** 2).ewm(halflife=hl, adjust=False).mean().to_numpy()
            self._sig[hl] = np.sqrt(s * TRADING_DAYS)
        return self._sig[hl]

    def _ewma_cov(self, span: int) -> np.ndarray:
        a = 2.0 / (span + 1.0)
        n, k = self.raw.shape
        out = np.empty((n, k, k))
        c = np.zeros((k, k))
        for t in range(n):
            r = self.raw[t]
            c = (1 - a) * c + a * np.outer(r, r)
            out[t] = c
        return out * TRADING_DAYS


def target_weights(u: Universe, p: Params, long_only: bool, max_gross_cap: float | None = None,
                   sign_rng: np.random.Generator | None = None, force_long: bool = False) -> np.ndarray:
    """Zielgewichte an Rebalancing-Tagen (NaN an anderen Tagen). Nur Daten bis t."""
    n, k = u.close.shape
    W = np.full((n, k), np.nan)
    ma, mb = u.mom(p.lb_a), u.mom(p.lb_b)
    sig = u.sigma(p.vol_hl)
    gross_cap = p.max_gross if max_gross_cap is None else min(p.max_gross, max_gross_cap)
    first = int(np.argmax(u.valid.any(axis=1)))
    for t in range(first, n, p.rebal):
        ok = u.valid[t] & np.isfinite(ma[t]) & np.isfinite(mb[t]) & np.isfinite(sig[t]) & (sig[t] > 0)
        w = np.zeros(k)
        if ok.any():
            if force_long:
                s = np.where(ok, 1.0, 0.0)
            else:
                ts = 0.5 * (np.sign(ma[t]) + np.sign(mb[t]))
                xs = np.zeros(k)
                if p.w_xs > 0:
                    for c in range(len(u.class_names)):
                        m = ok & (u.class_id == c)
                        if m.sum() >= 3:
                            vals = mb[t][m]
                            ranks = vals.argsort().argsort().astype(float)
                            xs[m] = 2.0 * ranks / (m.sum() - 1) - 1.0
                s = (1.0 - p.w_xs) * ts + p.w_xs * xs
                s = np.where(ok, s, 0.0)
                if sign_rng is not None:
                    s = np.abs(s) * sign_rng.choice([-1.0, 1.0], size=k)
            if long_only:
                s = np.maximum(s, 0.0)
            elif not p.short_eq:
                s = np.where(u.is_equity, np.maximum(s, 0.0), s)
            # Risikobudget
            budget = np.zeros(k)
            if p.cw:
                act_classes = [c for c in range(len(u.class_names)) if (ok & (u.class_id == c)).any()]
                for c in act_classes:
                    m = ok & (u.class_id == c)
                    budget[m] = 1.0 / len(act_classes) / m.sum()
            else:
                budget[ok] = 1.0 / ok.sum()
            w = np.where(ok, s * budget / np.where(ok, sig[t], 1.0), 0.0)
            pv = float(np.sqrt(max(w @ u.cov[t] @ w, 0.0)))
            if pv > 0:
                w = w * (p.port_vol / pv)
            g = np.abs(w).sum()
            if g > gross_cap:
                w = w * (gross_cap / g)
        W[t] = w
    return W


def run(u: Universe, p: Params, costs: Costs, long_only: bool = False, max_gross_cap: float | None = None,
        sign_rng: np.random.Generator | None = None, force_long: bool = False) -> pd.DataFrame:
    """Konto-Tagesrenditen. Spalten: ret (Konto), excess (ret - rf), gross, turnover."""
    W = target_weights(u, p, long_only, max_gross_cap, sign_rng, force_long)
    n, k = W.shape
    dec = pd.DataFrame(W).shift(2).ffill().fillna(0.0).to_numpy()  # Entscheidung t -> wirksam t+2
    prev = np.vstack([np.zeros((1, k)), dec[:-1]])
    turn = np.abs(dec - prev)
    sp = costs.per_symbol(u.classes)
    pnl = (dec * u.x).sum(axis=1)
    cost = (turn * sp).sum(axis=1) + np.abs(dec).sum(axis=1) * costs.carry_pa / TRADING_DAYS
    ret = pnl - cost + (u.rf if costs.cash_rf else 0.0)
    ex = ret - (u.rf if costs.cash_rf else 0.0)
    return pd.DataFrame({"ret": ret, "excess": ex, "gross": np.abs(dec).sum(axis=1), "turnover": turn.sum(axis=1)},
                        index=u.index)


def sharpe_ann(x: pd.Series | np.ndarray) -> float:
    a = np.asarray(x, float)
    a = a[np.isfinite(a)]
    if len(a) < 20 or a.std(ddof=1) == 0:
        return float("nan")
    return float(a.mean() / a.std(ddof=1) * np.sqrt(TRADING_DAYS))


def neighbours(p: Params, rng: np.random.Generator, n: int, fixed: dict | None = None) -> list[Params]:
    """n zufällige Nachbarn: ein Gen um eine Rasterstufe verschoben (feste Gene bleiben)."""
    fixed = fixed or {}
    free = [g for g in GENES if g not in fixed]
    out = []
    for _ in range(n * 4):
        g = free[rng.integers(len(free))]
        vals = GENES[g]
        i = vals.index(getattr(p, g))
        j = i + (1 if rng.random() < 0.5 else -1)
        if 0 <= j < len(vals):
            out.append(replace(p, **{g: vals[j]}))
        if len(out) == n:
            break
    return out
