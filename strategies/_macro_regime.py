"""H-MA: Makro-Regime-Allokation über 8 ETFs (saubere, testbare Fassung der Apex-Capital-Idee).

Apex Capital ließ 10 KI-Agenten Makro, Sentiment und Kurse "besprechen" und Zahlen schätzen. Hier rechnet
nur deterministischer Code: 7 Merkmale aus freien Yahoo-Reihen werden zu einem Risiko-Score verdichtet,
der monatlich zwischen Risiko-ETFs, Schutz-ETFs und Cash umschaltet. Die Gewichte der Merkmale und die
Schwellen sucht ein genetischer Algorithmus (qlab.genetic_macro), aber nur im Trainingsfenster (siehe
scripts/run_macro_regime.py, Hypothesen H-MA1..3).

Merkmale (positiv = Risiko an, alle in [-1, 1], nur Daten bis zum Schluss des Entscheidungstags):
    curve    Zinskurve ^TNX − ^IRX (Prozentpunkte), inverse Kurve = Stress
    vix_ts   ^VIX3M/^VIX − 1 (Contango = ruhig, Backwardation = Panik), vor 2006-07 neutral 0
    vix_lvl  (20 − ^VIX)/10
    credit   LQD/IEF gegen 6-Monats-Schnitt (fallend = Kreditspannen weiten sich)
    dollar   DX-Y.NYB gegen 6-Monats-Schnitt, steigend = Risiko aus
    cugold   HG=F/GC=F gegen 6-Monats-Schnitt (Kupfer/Gold, Konjunktur-Proxy)
    trend    SPY gegen SMA(L Monate)
Zusatz für den Schutzteil: Zinsen steigen (^TNX höher als vor 6 Monaten) -> optional keine Anleihen.

Regel je Monatsende t:
    S = Σ w_i f_i / Σ w_i   (Σ w = 0 -> S = 0)
    S > θ + band/2  -> 100 % Risikoteil; S < θ − band/2 -> 100 % Schutzteil; dazwischen 50/50.
    Risikoteil: Top-k Risiko-ETFs nach L-Monats-Momentum (optional nur über eigenem SMA), gleichgewichtet.
    Schutzteil: IEF/TLT/GLD über eigenem SMA (Pflicht), gleichgewichtet.
    Leerer Teil = Cash. Kein Hebel, kein Short. NO TRADE ist damit immer erreichbar.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from qlab.calendar import month_end_dates
from qlab.data import Panel
from qlab.genetic_macro import Gene

RISK = ["SPY", "QQQ", "EFA", "EEM", "DBC"]
DEFENSIVE = ["IEF", "TLT", "GLD"]
BONDS = ["IEF", "TLT"]
TRADED = RISK + DEFENSIVE
SIGNALS = ["LQD", "^TNX", "^IRX", "^VIX", "^VIX3M", "DX-Y.NYB", "HG=F", "GC=F"]
ALL_TICKERS = TRADED + SIGNALS
FEATURES = ["curve", "vix_ts", "vix_lvl", "credit", "dollar", "cugold", "trend"]
MACRO = FEATURES[:-1]
DAYS_PER_MONTH = 21

GENES = [Gene(f"w_{f}", "float", 0.0, 1.0) for f in FEATURES] + [
    Gene("theta", "float", -0.5, 0.5),
    Gene("band", "float", 0.0, 0.6),
    Gene("L", "int", 3, 12),
    Gene("k", "int", 1, 5),
    Gene("asset_filter", "bool"),
    Gene("rate_filter", "bool"),
]

# Fester Trendfilter ohne Optimierung (Konkurrent): nur Trend, SMA 10 Monate, alle Risiko-ETFs mit Einzelfilter.
FIXED_TREND = {**{f"w_{f}": 0.0 for f in MACRO}, "w_trend": 1.0, "theta": 0.0, "band": 0.0,
               "L": 10, "k": 5, "asset_filter": 1, "rate_filter": 0}


def _clip(x: pd.Series | pd.DataFrame, scale: float):
    return (x * scale).clip(-1.0, 1.0)


def _sma(s, n: int):
    return s.rolling(n, min_periods=n).mean()


def macro_features(close: pd.DataFrame) -> pd.DataFrame:
    """Tägliche Makro-Merkmale (ohne trend), kausal: jede Zeile nutzt nur Schlusskurse bis dahin.

    Signalreihen haben andere Handelskalender (Futures, Dollar-Index); Lücken werden nur VORWÄRTS gefüllt.
    """
    c = close.ffill()
    win = 6 * DAYS_PER_MONTH
    f = pd.DataFrame(index=close.index)
    f["curve"] = _clip(c["^TNX"] - c["^IRX"], 1.0)
    f["vix_ts"] = _clip(c["^VIX3M"] / c["^VIX"] - 1.0, 5.0).fillna(0.0)
    f["vix_lvl"] = _clip((20.0 - c["^VIX"]) / 10.0, 1.0)
    cr = c["LQD"] / c["IEF"]
    f["credit"] = _clip(cr / _sma(cr, win) - 1.0, 50.0)
    f["dollar"] = _clip(-(c["DX-Y.NYB"] / _sma(c["DX-Y.NYB"], win) - 1.0), 20.0)
    cg = c["HG=F"] / c["GC=F"]
    f["cugold"] = _clip(cg / _sma(cg, win) - 1.0, 10.0)
    f["rates_up"] = (c["^TNX"] - c["^TNX"].shift(win)) > 0
    return f


@dataclass
class Prepared:
    """Alles, was die Regel braucht, einmal vorgerechnet (pro L zwischengespeichert)."""
    close: pd.DataFrame          # gehandelte Titel, nicht gefüllt (NaN = noch nicht gelistet)
    dates: pd.DatetimeIndex      # Entscheidungstage (Monatsenden, kausal)
    macro: pd.DataFrame          # Makro-Merkmale an den Entscheidungstagen
    rates_up: np.ndarray

    def __post_init__(self):
        self._by_L: dict = {}

    def by_L(self, L: int):
        if L not in self._by_L:
            n = L * DAYS_PER_MONTH
            cl = self.close.ffill()
            sma = _sma(cl, n)
            mom = cl / cl.shift(n) - 1.0
            listed = self.close.notna() & sma.notna()
            above = (cl > sma) & listed
            trend = _clip(cl["SPY"] / sma["SPY"] - 1.0, 10.0)
            d = self.dates
            self._by_L[L] = (trend.reindex(d).fillna(0.0).to_numpy(),
                             mom.reindex(d).where(listed.reindex(d)).to_numpy(),
                             above.reindex(d).fillna(False).to_numpy(bool),
                             listed.reindex(d).fillna(False).to_numpy(bool))
        return self._by_L[L]


def prepare(panel: Panel) -> Prepared:
    close = panel.close
    feats = macro_features(close)
    dates = month_end_dates(close.index)
    mac = feats.loc[dates, MACRO].fillna(0.0)
    return Prepared(close=close[TRADED], dates=dates, macro=mac,
                    rates_up=feats.loc[dates, "rates_up"].fillna(False).to_numpy(bool))


def score(prep: Prepared, genome: dict) -> np.ndarray:
    trend = prep.by_L(int(genome["L"]))[0]
    w = np.array([genome[f"w_{f}"] for f in FEATURES], float)
    X = np.column_stack([prep.macro[f].to_numpy() for f in MACRO] + [trend])
    tot = w.sum()
    return X @ w / tot if tot > 1e-12 else np.zeros(len(X))


def target_weights(prep: Prepared, genome: dict) -> pd.DataFrame:
    """Zielgewichte an jedem Entscheidungstag (Zeilen = Monatsenden, Spalten = TRADED). Zeile mit Nullen = Cash."""
    L, k = int(genome["L"]), int(genome["k"])
    _, mom, above, listed = prep.by_L(L)
    S = score(prep, genome)
    hi = genome["theta"] + genome["band"] / 2.0
    lo = genome["theta"] - genome["band"] / 2.0
    p_risk = np.where(S > hi, 1.0, np.where(S < lo, 0.0, 0.5))
    nr = len(RISK)
    W = np.zeros((len(prep.dates), len(TRADED)))
    for i in range(len(prep.dates)):
        if p_risk[i] > 0:
            ok = listed[i, :nr] & (above[i, :nr] if genome["asset_filter"] else True)
            cand = np.flatnonzero(ok)
            if len(cand):
                m = mom[i, cand]
                top = cand[np.argsort(-m, kind="stable")[:k]]
                W[i, top] = p_risk[i] / len(top)
        if p_risk[i] < 1:
            ok = above[i, nr:].copy()
            if genome["rate_filter"] and prep.rates_up[i]:
                ok[[DEFENSIVE.index(b) for b in BONDS]] = False
            cand = np.flatnonzero(ok)
            if len(cand):
                W[i, nr + cand] = (1.0 - p_risk[i]) / len(cand)
    return pd.DataFrame(W, index=prep.dates, columns=TRADED)


def weights_fn(genome: dict):
    """Für qlab.engine.check_causality / run_backtest: panel -> Zielgewichte."""
    return lambda panel: target_weights(prepare(panel), genome)


# --------------------------------------------------------------------------------------
# Schneller Bewerter für den GA (Näherung der Engine mit exec_mode="close_next")
# --------------------------------------------------------------------------------------

class FastEval:
    """Tagesrenditen einer Zielgewichts-Folge, ohne die Tagesschleife der Engine.

    Signal am Schluss von t, Handel zum Schluss von t+1 (= Engine "close_next", konservativ). Gewichte
    werden bis zum nächsten Signal konstant gehalten (tägliches Rebalancing statt Drift: kleine Näherung).
    Kosten = bps × gehandeltes Volumen am Handelstag; Cash bekommt RF. Der GA nutzt nur diese Näherung,
    alle berichteten Zahlen kommen aus qlab.engine.run_backtest.
    """

    def __init__(self, close: pd.DataFrame, rf: pd.Series, bps: float = 5.0):
        self.idx = close.index
        self.R = close[TRADED].pct_change().fillna(0.0).to_numpy()
        self.rf = rf.reindex(self.idx).fillna(0.0).to_numpy()
        self.bps = bps / 1e4
        self._pos = {d: i for i, d in enumerate(self.idx)}

    def returns(self, target: pd.DataFrame) -> pd.Series:
        n = len(self.idx)
        W = np.zeros((n, len(TRADED)))
        cost = np.zeros(n)
        prev = np.zeros(len(TRADED))
        rows = [(self._pos[d] + 1, w) for d, w in zip(target.index, target.to_numpy()) if self._pos[d] + 1 < n]
        for j, (start, w) in enumerate(rows):
            end = rows[j + 1][0] if j + 1 < len(rows) else n
            W[start + 1:end + 1 if end < n else n] = w
            cost[start] += np.abs(w - prev).sum() * self.bps
            prev = w
        r = (W * self.R).sum(axis=1) + (1.0 - W.sum(axis=1)) * self.rf - cost
        return pd.Series(r, index=self.idx)


def sharpe_ann(r: pd.Series, rf: pd.Series) -> float:
    ex = r - rf.reindex(r.index).fillna(0.0)
    sd = ex.std(ddof=1)
    return float(ex.mean() / sd * np.sqrt(252)) if sd > 0 else float("-inf")
