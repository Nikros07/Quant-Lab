"""Statistik gegen Zufallstreffer: PSR, Deflated Sharpe, Bootstrap, PBO, beta-gematchter Mix, Alpha-t.

Referenzen (Formeln, nicht von mir erfunden):
* Bailey & López de Prado (2012), "The Sharpe Ratio Efficient Frontier" — Probabilistic Sharpe Ratio.
* Bailey & López de Prado (2014), "The Deflated Sharpe Ratio" — Mehrfachtest-Korrektur.
* Bailey, Borwein, López de Prado, Zhu (2017), "The Probability of Backtest Overfitting" — CSCV/PBO.
* Politis & Romano (1994), "The Stationary Bootstrap".
* Newey & West (1987), "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent
  Covariance Matrix" — HAC-Standardfehler; Newey & West (1994) — Lag-Regel floor(4 (n/100)^(2/9)).
Alle Sharpe-Werte hier sind **pro Periode (Tag)**, nicht annualisiert, sofern nicht anders genannt.
"""
from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats as sps

EULER_GAMMA = 0.5772156649015329


def psr(sr: float, sr_ref: float, n: int, skew: float, kurt: float) -> float:
    """Probabilistic Sharpe Ratio: P(wahre SR > sr_ref). kurt = NICHT-excess Kurtosis."""
    denom = 1.0 - skew * sr + (kurt - 1.0) / 4.0 * sr ** 2
    if n < 3 or denom <= 0 or not np.isfinite(sr):
        return float("nan")
    return float(sps.norm.cdf((sr - sr_ref) * np.sqrt(n - 1) / np.sqrt(denom)))


def expected_max_sr(n_trials: int, var_sr: float) -> float:
    """Erwartetes Maximum der Sharpe-Werte von n_trials unabhängigen Versuchen ohne echtes Können."""
    if n_trials <= 1 or var_sr <= 0:
        return 0.0
    z1 = sps.norm.ppf(1.0 - 1.0 / n_trials)
    z2 = sps.norm.ppf(1.0 - 1.0 / (n_trials * np.e))
    return float(np.sqrt(var_sr) * ((1 - EULER_GAMMA) * z1 + EULER_GAMMA * z2))


def deflated_sharpe(ret: pd.Series, n_trials: int, var_sr_trials: float, rf: pd.Series | None = None) -> dict:
    """DSR: PSR gegen die Schwelle, die der beste von n_trials Zufallsversuchen erreichen würde."""
    r = ret.dropna()
    ex = r - (rf.reindex(r.index).fillna(0.0) if rf is not None else 0.0)
    sr = float(ex.mean() / ex.std(ddof=1))
    sr0 = expected_max_sr(n_trials, var_sr_trials)
    return {
        "sr_daily": sr, "sr_annual": sr * np.sqrt(252), "sr0_daily": sr0, "sr0_annual": sr0 * np.sqrt(252),
        "dsr": psr(sr, sr0, len(r), float(r.skew()), float(r.kurt() + 3.0)),
        "psr_vs_zero": psr(sr, 0.0, len(r), float(r.skew()), float(r.kurt() + 3.0)),
        "n_trials": n_trials,
    }


def _excess_pair(ret: pd.Series, bench: pd.Series, rf: pd.Series | None) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Gemeinsamer Zeitraum (beide Reihen mit Wert): Überrendite Strategie, Überrendite Benchmark, RF."""
    df = pd.concat([ret, bench], axis=1, join="inner").dropna()
    r = rf.reindex(df.index).fillna(0.0) if rf is not None else pd.Series(0.0, index=df.index)
    return df.iloc[:, 0] - r, df.iloc[:, 1] - r, r


def beta_matched_mix(ret: pd.Series, bench: pd.Series, rf: pd.Series | None = None) -> pd.Series:
    """Beta-gematchter Mix: Tagesrenditen von β·Benchmark + (1−β)·risikoloser Zins.

    β ist die OLS-Steigung (mit Achsenabschnitt) der Überrenditen ret − rf auf bench − rf über den gemeinsamen
    Zeitraum. Der Mix trägt dasselbe Marktrisiko wie die Strategie; ihr mittlerer Vorsprung vor dem Mix ist
    genau das Alpha aus `alpha_tstat`, dessen t-Wert ist also der Test gegen den Mix. β kommt aus der ganzen
    Stichprobe (ex post): ein Vergleichsmaßstab, keine handelbare Strategie, ohne Kosten. Bei β > 0 hat der Mix
    denselben Sharpe wie die Benchmark, denn seine Überrendite ist nur die mit β skalierte der Benchmark.
    Ohne `rf` ist der risikolose Zins 0. β steht zusätzlich in `attrs["beta"]`.
    """
    y, x, r = _excess_pair(ret, bench, rf)
    xc = x - x.mean()
    sxx = float((xc ** 2).sum())
    beta = float((xc * (y - y.mean())).sum()) / sxx if sxx > 0 else float("nan")
    mix = (beta * (x + r) + (1.0 - beta) * r).rename("beta_mix")
    mix.attrs["beta"] = beta
    return mix


def alpha_tstat(ret: pd.Series, bench: pd.Series, rf: pd.Series | None = None, lags: int | None = None) -> dict:
    """Alpha gegen die Benchmark mit t-Wert nach Newey-West (Bartlett-Gewichte, ohne Kleinstichproben-Korrektur).

    OLS über den gemeinsamen Zeitraum: (ret − rf) = α + β·(bench − rf) + e. Standardfehler mit der
    Newey-West-Kovarianz, weil Tagesrenditen von Timing-Strategien autokorreliert und heteroskedastisch sind.
    `lags` Standard: floor(4·(n/100)^(2/9)). `alpha_ann` = Tages-Alpha × 252; das ist nur die Skala, der t-Wert
    hängt nicht davon ab. Rückgabe: alpha_ann, beta, t_nw, lags, n. Zu wenig Daten oder eine Benchmark ohne
    Schwankung ergeben NaN.
    """
    y, x, _ = _excess_pair(ret, bench, rf)
    n = len(y)
    L = int(np.floor(4.0 * (n / 100.0) ** (2.0 / 9.0))) if lags is None else int(lags)
    out = {"alpha_ann": float("nan"), "beta": float("nan"), "t_nw": float("nan"), "lags": L, "n": n}
    xv, yv = x.to_numpy(float), y.to_numpy(float)
    if n < 3 or float(np.var(xv)) <= 0:
        return out
    X = np.column_stack([np.ones(n), xv])
    xtx_inv = np.linalg.inv(X.T @ X)
    coef = xtx_inv @ (X.T @ yv)
    u = X * (yv - X @ coef)[:, None]                       # Beiträge zur Score-Funktion je Tag
    S = u.T @ u
    for lag in range(1, min(L, n - 1) + 1):
        g = u[lag:].T @ u[:-lag]
        S += (1.0 - lag / (L + 1.0)) * (g + g.T)
    var_a = float((xtx_inv @ S @ xtx_inv)[0, 0])
    se = np.sqrt(var_a) if var_a > 0 else 0.0
    out.update(alpha_ann=float(coef[0]) * 252, beta=float(coef[1]),
               t_nw=float(coef[0]) / se if se > 0 else float("nan"))
    return out


def _stationary_idx(n: int, mean_block: float, rng: np.random.Generator) -> np.ndarray:
    jumps = rng.random(n) < 1.0 / mean_block
    jumps[0] = True
    first_t = np.flatnonzero(jumps)
    seg_id = np.cumsum(jumps) - 1
    starts = rng.integers(0, n, size=len(first_t))
    return (starts[seg_id] + (np.arange(n) - first_t[seg_id])) % n


def bootstrap_sharpe_diff(ret: pd.Series, bench: pd.Series, rf: pd.Series | None = None,
                          n_boot: int = 2000, mean_block: float = 21.0, seed: int = 0) -> dict:
    """Stationärer Bootstrap für die annualisierte Sharpe-Differenz Strategie − Benchmark."""
    df = pd.concat([ret, bench], axis=1, join="inner").dropna()
    if rf is not None:
        df = df.sub(rf.reindex(df.index).fillna(0.0), axis=0)
    a, b = df.iloc[:, 0].to_numpy(), df.iloc[:, 1].to_numpy()
    n = len(a)
    rng = np.random.default_rng(seed)
    ppy = n / max((df.index[-1] - df.index[0]).days / 365.25, 1e-9)

    def sr(x):
        s = x.std(ddof=1)
        return x.mean() / s * np.sqrt(ppy) if s > 0 else 0.0

    obs = sr(a) - sr(b)
    d = np.empty(n_boot)
    for k in range(n_boot):
        ix = _stationary_idx(n, mean_block, rng)
        d[k] = sr(a[ix]) - sr(b[ix])
    centered = d - d.mean()
    p_one_sided = float((centered >= obs).mean())  # H0: Differenz <= 0
    lo, hi = np.percentile(d, [5, 95])
    return {"sharpe_diff": float(obs), "ci90": (float(lo), float(hi)), "p_value": p_one_sided, "n": n}


def pbo_cscv(returns: pd.DataFrame, n_slices: int = 16) -> dict:
    """Probability of Backtest Overfitting (CSCV). Spalten = Strategien/Varianten, Zeilen = Tage.

    Misst, wie oft die in der Auswahlhälfte beste Variante in der Testhälfte unter dem Median landet.
    PBO nahe 0 = Auswahl trägt; nahe 0,5 oder darüber = Auswahl ist Zufall.
    """
    R = returns.dropna(how="any")
    T, N = R.shape
    if N < 3 or T < n_slices * 10:
        return {"pbo": float("nan"), "n_strategies": N, "note": "zu wenig Daten/Varianten"}
    S = n_slices - (n_slices % 2)
    edges = np.linspace(0, T, S + 1, dtype=int)
    blocks = [R.to_numpy()[edges[i]:edges[i + 1]] for i in range(S)]
    cnt = np.array([len(b) for b in blocks], float)
    sm = np.array([b.sum(axis=0) for b in blocks])
    sq = np.array([(b ** 2).sum(axis=0) for b in blocks])

    def sharpe_from(ix):
        n = cnt[list(ix)].sum()
        m = sm[list(ix)].sum(axis=0) / n
        v = sq[list(ix)].sum(axis=0) / n - m ** 2
        return np.where(v > 0, m / np.sqrt(np.maximum(v, 1e-18)), -np.inf)

    logits = []
    for ins in combinations(range(S), S // 2):
        oos = tuple(sorted(set(range(S)) - set(ins)))
        s_in, s_out = sharpe_from(ins), sharpe_from(oos)
        best = int(np.argmax(s_in))
        rank = (s_out < s_out[best]).sum() + 1  # 1..N, N = bester
        w = rank / (N + 1.0)
        logits.append(np.log(w / (1 - w)))
    logits = np.array(logits)
    return {"pbo": float((logits <= 0).mean()), "n_strategies": N, "n_splits": len(logits),
            "median_logit": float(np.median(logits))}
