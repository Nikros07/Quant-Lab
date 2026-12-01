"""Monte-Carlo-Risiko aus Tagesrenditen und aus Trade-R-Vielfachen.

Herkunft: Ruin-Formeln (Simulation + Lundberg) aus NEMI `backtest/montecarlo.py` bzw.
Polymarket-Bot `paperbot/backtest/montecarlo.py` (beide gleich). Neu gegenüber den Quellen:
vektorisierter stationärer Block-Bootstrap auf TAGESRENDITEN (statt Trades), passend zu den
qlab-Strategien. `scripts/check_p5_dd_perzentile.py` bleibt unverändert und ist die
Referenz für dieselbe Methode; `bootstrap_paths` ist daraus verallgemeinert (andere Zufallsfolge,
also nicht zahlengleich). Unterschied: `path_max_drawdowns` zählt den Startwert 1.0 als Hoch,
P5 nicht (dort zählt ein Verlust am ersten Tag nicht als Drawdown).

Keine Ergebnisse hier sind Prognosen: sie zeigen nur, wie breit die Streuung bei der historischen
Verteilung (und ihrer Autokorrelation, über die Blocklänge) sein kann.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from qlab.holdout import assert_before_holdout

DEFAULT_RUIN = 0.5  # Konto unter 50 % des Startwerts


def stationary_indices(n_src: int, n_out: int, mean_block: float, rng: np.random.Generator,
                       n_paths: int = 1) -> np.ndarray:
    """Index-Matrix (n_paths, n_out) für den stationären Block-Bootstrap (Politis-Romano, zyklisch)."""
    if n_src < 1 or n_out < 1 or n_paths < 1:
        raise ValueError("n_src, n_out und n_paths müssen >= 1 sein")
    if mean_block < 1:
        raise ValueError("mean_block muss >= 1 sein")
    pos = np.broadcast_to(np.arange(n_out), (n_paths, n_out))
    new = rng.random((n_paths, n_out)) < 1.0 / mean_block
    new[:, 0] = True
    starts = rng.integers(0, n_src, (n_paths, n_out))
    block_pos = np.maximum.accumulate(np.where(new, pos, 0), axis=1)
    base = np.take_along_axis(starts, block_pos, axis=1)
    return (base + (pos - block_pos)) % n_src


def bootstrap_paths(ret: pd.Series | np.ndarray, horizon: int, n_paths: int = 5000,
                    mean_block: float = 21.0, seed: int = 0, allow_holdout: bool = False) -> np.ndarray:
    """Simulierte Renditepfade (n_paths, horizon) aus der historischen Reihe.

    Eine Series mit Datumsindex ab 2023-01-01 wird abgelehnt (Holdout-Sperre), außer `allow_holdout=True`.
    """
    assert_before_holdout(ret, "Renditereihe", allow_holdout)
    r = np.asarray(ret, float)
    r = r[np.isfinite(r)]
    if r.size < 2:
        raise ValueError("zu wenige Renditen")
    rng = np.random.default_rng(seed)
    return r[stationary_indices(r.size, horizon, mean_block, rng, n_paths)]


def path_max_drawdowns(paths: np.ndarray) -> np.ndarray:
    """Max-Drawdown je Pfad als positiver Anteil. Pfad startet bei 1.0 (Anfangswert zählt als Hoch)."""
    p = np.atleast_2d(np.asarray(paths, float))
    nav = np.cumprod(1.0 + p, axis=1)
    nav = np.hstack([np.ones((nav.shape[0], 1)), nav])
    peak = np.maximum.accumulate(nav, axis=1)
    return (1.0 - nav / peak).max(axis=1)


def path_longest_underwater(paths: np.ndarray) -> np.ndarray:
    """Längste Unterwasser-Strecke je Pfad in Beobachtungen."""
    p = np.atleast_2d(np.asarray(paths, float))
    nav = np.cumprod(1.0 + p, axis=1)
    peak = np.maximum(np.maximum.accumulate(nav, axis=1), 1.0)
    under = nav < peak - 1e-12
    out = np.zeros(under.shape[0], dtype=int)
    cur = np.zeros(under.shape[0], dtype=int)
    for t in range(under.shape[1]):
        cur = np.where(under[:, t], cur + 1, 0)
        out = np.maximum(out, cur)
    return out


def analyse_returns(ret: pd.Series, horizon: int = 2520, n_paths: int = 5000, mean_block: float = 21.0,
                    seed: int = 0, ruin_threshold: float = DEFAULT_RUIN,
                    dd_levels: tuple[float, ...] = (0.20, 0.30), allow_holdout: bool = False) -> dict:
    """Streuung von MaxDD, Endwert und längster Unterwasser-Strecke über `horizon` Tage.

    `prob_dd_over_X`: Anteil der Pfade mit MaxDD > X. `prob_ruin`: Anteil, dessen NAV irgendwann
    <= ruin_threshold fällt. `terminal_p*`: Endwert-Perzentile (1.0 = Start).
    """
    if not 0.0 <= ruin_threshold < 1.0:
        raise ValueError("ruin_threshold muss in [0, 1) liegen")
    paths = bootstrap_paths(ret, horizon, n_paths, mean_block, seed, allow_holdout)
    nav = np.cumprod(1.0 + paths, axis=1)
    mdd = path_max_drawdowns(paths)
    uw = path_longest_underwater(paths)
    out = {"horizon": horizon, "n_paths": n_paths, "mean_block": mean_block, "seed": seed,
           "maxdd_p50": float(np.percentile(mdd, 50)), "maxdd_p95": float(np.percentile(mdd, 95)),
           "maxdd_p99": float(np.percentile(mdd, 99)),
           "terminal_p05": float(np.percentile(nav[:, -1], 5)), "terminal_p50": float(np.percentile(nav[:, -1], 50)),
           "terminal_p95": float(np.percentile(nav[:, -1], 95)),
           "underwater_p50": float(np.percentile(uw, 50)), "underwater_p95": float(np.percentile(uw, 95)),
           "prob_ruin": float(np.mean(nav.min(axis=1) <= ruin_threshold))}
    for lv in dd_levels:
        out[f"prob_dd_over_{int(round(lv * 100))}"] = float(np.mean(mdd > lv))
    return out


# ─── Trade-R-Vielfache (aus NEMI/paperbot übernommen) ────────────────────────

def simulate_equity_r(paths_r: np.ndarray, risk_per_trade: float, start: float = 1.0) -> np.ndarray:
    """Multiplikative Equity aus R-Vielfachen: e_{t+1} = e_t * (1 + risk * R_t), Faktor bei 0 gekappt."""
    if start <= 0:
        raise ValueError("start muss > 0 sein")
    if not 0 < risk_per_trade <= 1.0:
        raise ValueError("risk_per_trade muss in (0, 1] liegen")
    p = np.atleast_2d(np.asarray(paths_r, float))
    f = np.clip(1.0 + risk_per_trade * p, 0.0, None)
    eq = start * np.cumprod(f, axis=1)
    return np.hstack([np.full((p.shape[0], 1), float(start)), eq])


def _lundberg(p: float, a: float, b: float, units: float) -> float:
    q = 1.0 - p
    if p >= 1.0:
        return 0.0
    if p <= 0.0 or p * a - q * b <= 0.0:
        return 1.0
    lo, hi = 1e-12, 1.0 - 1e-9
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if p * mid ** a + q * mid ** (-b) - 1.0 > 0.0:
            lo = mid
        else:
            hi = mid
    return float(min(1.0, max(0.0, (0.5 * (lo + hi)) ** units)))


def risk_of_ruin(win_rate: float, avg_win_r: float, avg_loss_r: float, risk_per_trade: float,
                 ruin_threshold: float = DEFAULT_RUIN, n_trades: int = 200, n_paths: int = 5000,
                 method: str = "simulation", seed: int | None = None) -> float:
    """Ruinwahrscheinlichkeit für ein Zwei-Ausgang-Modell. Annahmen und Grenzen: siehe NEMI-Quelle.

    simulation: Endlicher Horizont, multiplikativ. analytic: Lundberg, unendlicher Horizont, additiv
    (konservativer). Nicht positiver Erwartungswert -> analytic = 1.0.
    """
    if not 0.0 <= win_rate <= 1.0:
        raise ValueError("win_rate muss in [0, 1] liegen")
    if not 0 < risk_per_trade <= 1.0:
        raise ValueError("risk_per_trade muss in (0, 1] liegen")
    if not 0.0 <= ruin_threshold < 1.0:
        raise ValueError("ruin_threshold muss in [0, 1) liegen")
    a, b = float(avg_win_r), abs(float(avg_loss_r))
    if a <= 0 or b <= 0:
        raise ValueError("avg_win_r und avg_loss_r müssen von null verschieden sein")
    if method == "analytic":
        return _lundberg(win_rate, a, b, (1.0 - ruin_threshold) / risk_per_trade)
    if method != "simulation":
        raise ValueError(f"unbekannte Methode {method!r}")
    if n_trades < 1 or n_paths < 1:
        raise ValueError("n_trades und n_paths müssen >= 1 sein")
    rng = np.random.default_rng(seed)
    r = np.where(rng.random((n_paths, n_trades)) < win_rate, a, -b)
    return float(np.mean(simulate_equity_r(r, risk_per_trade).min(axis=1) <= ruin_threshold))
