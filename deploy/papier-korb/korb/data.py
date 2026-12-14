"""Tageskurse von Yahoo (yfinance), wie im Prüfstand mit auto_adjust=True."""
from __future__ import annotations

import time


def fetch(tickers, period: str = "2y", retries: int = 3, pause: float = 5.0):
    """Gibt ({ticker: [(datum, schluss), ...]}, {ticker: fehlertext}) zurück. Ein Fehler stoppt nicht den Rest."""
    import yfinance as yf

    bars, errors = {}, {}
    for t in tickers:
        last = None
        for i in range(retries):
            try:
                df = yf.Ticker(t).history(period=period, auto_adjust=True, actions=False)
                s = df["Close"].dropna()
                if s.empty:
                    raise ValueError("keine Kurse")
                rows = [(ts.date(), float(v)) for ts, v in s.items()]
                # doppelte Tage (Zeitzonen-Artefakte) zusammenfassen: letzter Wert zählt
                dedup = {}
                for d, v in rows:
                    dedup[d] = v
                bars[t] = sorted(dedup.items())
                last = None
                break
            except Exception as e:  # Netz, Rate-Limit, leere Antwort
                last = f"{type(e).__name__}: {e}"
                time.sleep(pause * (i + 1))
        if last:
            errors[t] = last
    return bars, errors
