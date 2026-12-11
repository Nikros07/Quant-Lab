"""Kuenstliche 5-min-Kerzen fuer Tests (London-Session, Winterzeit: UTC = London)."""
import numpy as np
import pandas as pd


def make_day(date: str, path, vol=100.0) -> pd.DataFrame:
    """Eine Handelsphase 06:00-18:00 UTC in 5-min-Kerzen entlang eines Preispfads (Liste je Kerze)."""
    idx = pd.date_range(f"{date} 06:00", periods=len(path), freq="5min", tz="UTC")
    c = np.asarray(path, float)
    o = np.concatenate([[c[0]], c[:-1]])
    h = np.maximum(o, c) + 0.05
    l = np.minimum(o, c) - 0.05
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": vol}, index=idx)


def trend_history(days=6, start_price=100.0, drift=0.012, seed=1) -> pd.DataFrame:
    """Mehrere Werktage mit leichtem Aufwaertstrend (fuer Stunden-EMA und Vortagesschluss)."""
    rng = np.random.default_rng(seed)
    frames, price = [], start_price
    dates = pd.bdate_range("2026-11-23", periods=days)
    for d in dates:
        n = 12 * 12
        steps = drift + rng.normal(0, 0.12, n)
        path = price + np.cumsum(steps)
        price = path[-1]
        frames.append(make_day(str(d.date()), path))
    return pd.concat(frames)


def breakout_day(prev: pd.DataFrame, date="2026-12-02") -> pd.DataFrame:
    """Neuer Tag: enge Opening Range (08:00-08:30), dann sauberer Ausbruch nach oben."""
    p0 = float(prev["close"].iloc[-1])
    n = 12 * 12
    path = np.full(n, p0)
    # 06:00-08:00 (24 Kerzen): ruhig knapp ueber Vortagesschluss
    path[:24] = p0 + 0.2
    # 08:00-08:30 (6 Kerzen): Range 0.2..0.8 ueber p0
    path[24:30] = p0 + np.array([0.3, 0.6, 0.4, 0.7, 0.3, 0.5])
    # 08:30-09:00: seitwaerts in der Range
    path[30:36] = p0 + np.array([0.5, 0.45, 0.55, 0.5, 0.6, 0.55])
    # ab 09:00: Ausbruch nach oben, danach stetig weiter
    k = np.arange(n - 36)
    path[36:] = p0 + 0.9 + 0.02 * k
    return make_day(date, path)
