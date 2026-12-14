"""Risikosteuerung für einen Korb aus Strategie-Sleeves (H-RK, siehe results/PREREG_hrk_risk_portfolio_2026-11-30.md).

Bausteine (einzeln schaltbar über `RiskConfig`):
1. Fractional Kelly je Sleeve: f_i = fraction * Mittel(r_i - rf) / Var(r_i), auf [0, kelly_cap] begrenzt.
2. CVaR-Budget: historischer CVaR des Korbs mit den aktuellen Gewichten, Skalierung min(1, budget / CVaR).
3. Korrelations-Cluster-Limit: Average-Linkage auf 1 - rho (5-Tages-Renditen), Summe je Cluster <= cluster_cap.
4. Drawdown-Bremse: Investitionsgrad als Stufenfunktion des eigenen Drawdowns, täglich.

Zeitlogik: Entscheidung am Schluss von Tag d nur mit Daten bis d, wirksam ab d + lag (Standard 2 = Ausführung
Schluss d+1). Kelly/Cluster/CVaR werden an Entscheidungstagen (z. B. Monatsende) neu gerechnet, die Bremse täglich.
Nicht investierter Teil: Rendite 0. Kosten der Steuerung: cost_bp je Seite auf |Delta Gewicht|. Keine Hebelwirkung.

Das Modul rechnet nur mit übergebenen Reihen, es lädt keine Daten und schreibt nichts.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform


@dataclass(frozen=True)
class RiskConfig:
    kelly: bool = False
    kelly_fraction: float = 0.5
    kelly_cap: float = 1.0
    cvar: bool = False
    cvar_alpha: float = 0.95
    cvar_budget: float = 0.01
    cluster: bool = False
    cluster_max_dist: float = 0.5
    cluster_cap: float = 0.35
    cluster_step: int = 5
    dd: bool = False
    dd_levels: tuple = ((0.10, 1.0), (0.15, 0.75), (0.20, 0.5))
    dd_floor: float = 0.35
    window: int = 756
    min_window: int = 252
    lag: int = 2
    cost_bp: float = 5.0

    def with_(self, **kw) -> "RiskConfig":
        return replace(self, **kw)


# ---------------------------------------------------------------------------------------------------------------
# Einzelne Bausteine (rein, ohne Zeitachse)
# ---------------------------------------------------------------------------------------------------------------

def fractional_kelly(excess_mean, var, fraction: float = 0.5, cap: float = 1.0) -> np.ndarray:
    """f = fraction * excess_mean / var, auf [0, cap]. Nicht endliche Werte oder var <= 0 ergeben 0 (kein Trade)."""
    if fraction < 0 or cap < 0:
        raise ValueError("fraction und cap muessen >= 0 sein")
    m = np.atleast_1d(np.asarray(excess_mean, float))
    v = np.atleast_1d(np.asarray(var, float))
    with np.errstate(divide="ignore", invalid="ignore"):
        f = fraction * m / v
    f = np.where(np.isfinite(f) & (v > 0), f, 0.0)
    return np.clip(f, 0.0, cap)


def historical_cvar(returns, alpha: float = 0.95) -> float:
    """Historischer CVaR (Expected Shortfall) als positiver Verlust: -Mittel der schlechtesten ceil((1-alpha) n) Werte.

    NaN werden ignoriert. Leere Reihe: NaN.
    """
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha muss in (0, 1) liegen")
    r = np.asarray(returns, float)
    r = r[np.isfinite(r)]
    if r.size == 0:
        return float("nan")
    k = max(1, int(np.ceil((1.0 - alpha) * r.size - 1e-9)))
    worst = np.partition(r, k - 1)[:k]
    return float(-worst.mean())


def cvar_scale(cvar: float, budget: float) -> float:
    """min(1, budget / cvar). CVaR nicht endlich oder <= 0 (kein Verlust im Fenster): 1,0."""
    if budget <= 0:
        raise ValueError("budget muss > 0 sein")
    if not np.isfinite(cvar) or cvar <= 0:
        return 1.0
    return float(min(1.0, budget / cvar))


def aggregate_returns(df: pd.DataFrame, step: int = 5) -> pd.DataFrame:
    """Nicht überlappende Summen über `step` Zeilen, vom Ende her (die letzte Gruppe endet am letzten Tag)."""
    if step < 1:
        raise ValueError("step muss >= 1 sein")
    n = len(df)
    grp = np.arange(n)[::-1] // step  # 0 = letzte Gruppe
    out = df.groupby(grp, sort=True).sum(min_count=1)
    return out.iloc[::-1].reset_index(drop=True)


def correlation_clusters(returns: pd.DataFrame, max_dist: float = 0.5) -> np.ndarray:
    """Cluster-Nummern je Spalte: Average-Linkage auf Distanz 1 - rho, Schnitt bei `max_dist`.

    Spalten ohne Streuung bekommen ein eigenes Cluster (rho nicht definiert = Distanz 1).
    """
    k = returns.shape[1]
    if k == 0:
        return np.array([], dtype=int)
    if k == 1:
        return np.array([1])
    rho = returns.corr(min_periods=10).to_numpy(float)
    rho = np.where(np.isfinite(rho), rho, 0.0)
    np.fill_diagonal(rho, 1.0)
    dist = np.clip(1.0 - rho, 0.0, 2.0)
    dist = (dist + dist.T) / 2.0
    np.fill_diagonal(dist, 0.0)
    Z = linkage(squareform(dist, checks=False), method="average")
    return fcluster(Z, t=max_dist, criterion="distance")


def cap_clusters(weights, labels, cap: float) -> np.ndarray:
    """Skaliert jedes Cluster mit Summe > cap proportional auf cap. Überschuss geht in Cash (wird nicht verteilt)."""
    if cap < 0:
        raise ValueError("cap muss >= 0 sein")
    w = np.asarray(weights, float).copy()
    labels = np.asarray(labels)
    for lab in np.unique(labels):
        m = labels == lab
        s = w[m].sum()
        if s > cap and s > 0:
            w[m] *= cap / s
    return w


def dd_exposure(dd, levels=((0.10, 1.0), (0.15, 0.75), (0.20, 0.5)), floor: float = 0.35):
    """Investitionsgrad je Drawdown (positiv, 0.12 = 12 %): erste Stufe mit dd < Grenze, sonst floor."""
    d = np.asarray(dd, float)
    out = np.full(d.shape, float(floor))
    for bound, expo in reversed(levels):
        out = np.where(d < bound, expo, out)
    return out if out.ndim else float(out)


def apply_dd_layer(r_pre, gross=None, *, levels=((0.10, 1.0), (0.15, 0.75), (0.20, 0.5)), floor: float = 0.35,
                   lag: int = 2, cost_bp: float = 5.0):
    """Drawdown-Bremse auf der eigenen NAV. r_pre: (T,) oder (T, P) Pfade. gross: investierter Anteil vor der Bremse
    (für die Kosten, gleiche Form wie r_pre; None = 1).

    Entscheidung am Schluss t aus dd_t, wirksam ab t + lag. Rendite_t = e_t r_pre_t - |e_t - e_{t-1}| gross_t bp.
    Gibt (Rendite, wirksamer Investitionsgrad e) in der Form von r_pre zurück.
    """
    if lag < 1:
        raise ValueError("lag muss >= 1 sein (sonst Blick in die Zukunft)")
    r = np.asarray(r_pre, float)
    one_d = r.ndim == 1
    R = r[:, None] if one_d else r
    G = np.ones_like(R) if gross is None else np.asarray(gross, float).reshape(R.shape)
    T, P = R.shape
    e_dec = np.ones((T, P))
    e_eff = np.ones((T, P))
    out = np.empty((T, P))
    nav = np.ones(P)
    peak = np.ones(P)
    prev = np.ones(P)
    bp = cost_bp / 1e4
    for t in range(T):
        e = e_dec[t - lag] if t >= lag else np.ones(P)
        e_eff[t] = e
        rt = e * R[t] - np.abs(e - prev) * G[t] * bp
        out[t] = rt
        prev = e
        nav = nav * (1.0 + rt)
        peak = np.maximum(peak, nav)
        e_dec[t] = dd_exposure(1.0 - nav / peak, levels, floor)
    if one_d:
        return out[:, 0], e_eff[:, 0]
    return out, e_eff


# ---------------------------------------------------------------------------------------------------------------
# Zeitachse: Gewichte an Entscheidungstagen
# ---------------------------------------------------------------------------------------------------------------

def decision_rows(index: pd.DatetimeIndex) -> np.ndarray:
    """Positionen des letzten Indextags jedes Kalendermonats (Monatsende = Kalenderwissen, wie qlab.calendar)."""
    p = pd.Series(np.arange(len(index)), index=index)
    return p.groupby([index.year, index.month]).max().to_numpy()


@dataclass
class Prepared:
    """Vorberechnete, von c unabhängige Teile (Kelly-Faktoren, Cluster) je Entscheidungstag."""
    rows: np.ndarray
    valid: list
    kelly: list
    labels: list


def prepare(S: pd.DataFrame, M: pd.DataFrame, rf: pd.Series, cfg: RiskConfig) -> Prepared:
    """Kelly-Faktoren und Cluster je Entscheidungstag, nur aus Daten bis zum Entscheidungstag."""
    if not S.index.equals(M.index) or list(S.columns) != list(M.columns):
        raise ValueError("S und M brauchen denselben Index und dieselben Spalten")
    rows = decision_rows(S.index)
    Sv = S.to_numpy(float)
    Mv = M.to_numpy(float)
    rfv = rf.reindex(S.index).fillna(0.0).to_numpy(float)
    valid, kel, labs = [], [], []
    for i in rows:
        # gueltig = in den letzten 10 Zeilen mindestens ein Wert (ein Feiertag am Entscheidungstag streicht keinen Sleeve)
        V = np.flatnonzero(np.isfinite(Sv[max(0, i - 9):i + 1]).any(axis=0))
        valid.append(V)
        lo = max(0, i - cfg.window + 1)
        enough = (i + 1 - lo) >= cfg.min_window
        k = np.ones(len(V))
        if cfg.kelly and enough and len(V):
            H = Sv[lo:i + 1][:, V]
            X = H - rfv[lo:i + 1, None]
            n_ok = np.isfinite(H).sum(axis=0)
            mu = np.nanmean(X, axis=0)
            with np.errstate(all='ignore'), warnings.catch_warnings():
                warnings.simplefilter('ignore', RuntimeWarning)
                var = np.nanvar(H, axis=0, ddof=1)
            f = fractional_kelly(mu, var, cfg.kelly_fraction, cfg.kelly_cap)
            k = np.where(n_ok >= cfg.min_window, f, 1.0)
        kel.append(k)
        lab = np.arange(1, len(V) + 1)
        if cfg.cluster and enough and len(V) > 1:
            H = pd.DataFrame(Mv[lo:i + 1][:, V])
            lab = correlation_clusters(aggregate_returns(H, cfg.cluster_step), cfg.cluster_max_dist)
        labs.append(lab)
    return Prepared(rows, valid, kel, labs)


def build_weights(S: pd.DataFrame, prep: Prepared, cfg: RiskConfig, c: float) -> np.ndarray:
    """Wirksame Gewichtsmatrix (T, N) vor der DD-Bremse für Kalibrierfaktor c."""
    T, N = S.shape
    Sv = S.to_numpy(float)
    W = np.zeros((T, N))
    eff_rows = []
    vecs = []
    for i, V, k, lab in zip(prep.rows, prep.valid, prep.kelly, prep.labels):
        x = np.zeros(N)
        if len(V):
            a = k / len(V)
            xv = c * a
            if cfg.cluster:
                xv = cap_clusters(xv, lab, cfg.cluster_cap)
            if cfg.cvar:
                lo = max(0, i - cfg.window + 1)
                if (i + 1 - lo) >= cfg.min_window:
                    H = np.nan_to_num(Sv[lo:i + 1][:, V])
                    xv = xv * cvar_scale(historical_cvar(H @ xv, cfg.cvar_alpha), cfg.cvar_budget)
            s = xv.sum()
            if s > 1.0:
                xv = xv / s
            x[V] = xv
        eff_rows.append(i + cfg.lag)
        vecs.append(x)
    # vor der ersten wirksamen Entscheidung: 1/n * c der gültigen Sleeves (wie base1x skaliert), gekappt auf 1
    first = eff_rows[0] if eff_rows else T
    for t in range(min(first, T)):
        V = np.flatnonzero(np.isfinite(Sv[max(0, t - 9):t + 1]).any(axis=0))
        if len(V):
            W[t, V] = min(1.0, c) / len(V)
    for j, (start, x) in enumerate(zip(eff_rows, vecs)):
        end = eff_rows[j + 1] if j + 1 < len(eff_rows) else T
        if start < T:
            W[start:min(end, T)] = x
    return W


def run(S: pd.DataFrame, M: pd.DataFrame, rf: pd.Series, cfg: RiskConfig, c: float = 1.0,
        prep: Prepared | None = None) -> pd.DataFrame:
    """Gesteuerte Korbreihe. Spalten: ret, ret_pre (vor DD-Bremse), gross_pre, exposure (Summe der wirksamen Gewichte)."""
    if prep is None:
        prep = prepare(S, M, rf, cfg)
    W = build_weights(S, prep, cfg, c)
    S_raw = S.to_numpy(float)
    ok = np.isfinite(S_raw)
    Sv = np.where(ok, S_raw, 0.0)
    W_prev = np.vstack([W[:1], W[:-1]])
    turn = np.abs(W - W_prev).sum(axis=1)
    # Fehlt ein Sleeve heute (Feiertag), wird sein Gewicht auf die vorhandenen verteilt (wie basket(): Mittel ueber
    # die heute gueltigen Sleeves). Der investierte Anteil bleibt die Summe der Entscheidungsgewichte.
    sw, swv = W.sum(axis=1), (W * ok).sum(axis=1)
    renorm = np.divide(sw, swv, out=np.zeros_like(sw), where=swv > 0)
    r_pre = (W * Sv).sum(axis=1) * renorm - turn * cfg.cost_bp / 1e4
    gross = W.sum(axis=1)
    if cfg.dd:
        r, e = apply_dd_layer(r_pre, gross, levels=cfg.dd_levels, floor=cfg.dd_floor, lag=cfg.lag,
                              cost_bp=cfg.cost_bp)
    else:
        r, e = r_pre, np.ones(len(r_pre))
    return pd.DataFrame({"ret": r, "ret_pre": r_pre, "gross_pre": gross, "exposure": gross * e}, index=S.index)


def calibrate(S: pd.DataFrame, M: pd.DataFrame, rf: pd.Series, cfg: RiskConfig, mask, target: float = 0.70,
              lo: float = 0.05, hi: float = 10.0, tol: float = 1e-4, max_iter: int = 60) -> tuple[float, float]:
    """Bisektion auf c, sodass der mittlere Investitionsgrad auf `mask` = target. Gibt (c, erreichter Wert) zurück."""
    prep = prepare(S, M, rf, cfg)
    mask = np.asarray(mask, bool)

    def f(c):
        return float(run(S, M, rf, cfg, c, prep)["exposure"].to_numpy()[mask].mean())

    f_hi = f(hi)
    if f_hi < target:
        return hi, f_hi
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        v = f(mid)
        if abs(v - target) < tol:
            return mid, v
        if v < target:
            lo = mid
        else:
            hi = mid
    return mid, v
