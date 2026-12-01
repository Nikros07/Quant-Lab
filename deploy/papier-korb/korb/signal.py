"""Monats-MA12-Signal je Markt (reines Python).

Regel wie im Prüfstand (H5/H6, `scripts/check_trend_multi_market.py::monthly_state`):
    P  = Schlusskurs des letzten ABGESCHLOSSENEN Kalendermonats
    MA = Mittel der letzten 12 abgeschlossenen Monatsschlüsse (inkl. P)
    P >= MA -> long, sonst Cash

Der laufende Monat wird nie verwendet (kein Blick in die Zukunft). Fehlende oder veraltete Daten
werfen DataError; der Aufrufer handelt dann in diesem Markt nicht.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

MA_MONTHS = 12
MIN_LAST_DAY = 24          # letzter Kurs eines Monats muss mindestens vom 24. sein (sonst Daten unvollständig)


class DataError(Exception):
    """Kursdaten unvollständig oder unplausibel."""


@dataclass(frozen=True)
class MarketSignal:
    ticker: str
    month: str             # 'YYYY-MM' des letzten abgeschlossenen Monats
    month_close: float
    ma: float
    long: bool

    @property
    def distance(self) -> float:
        return self.month_close / self.ma - 1.0


def as_date(d) -> date:
    if isinstance(d, date):
        return d
    return date.fromisoformat(str(d)[:10])


def month_closes(bars, today) -> list[tuple[str, float, date]]:
    """Letzter Schluss je Kalendermonat vor dem Monat von `today`: [(YYYY-MM, schluss, datum), ...]."""
    today = as_date(today)
    cur = (today.year, today.month)
    last: dict[tuple[int, int], tuple[float, date]] = {}
    prev = None
    for d, c in bars:
        d, c = as_date(d), float(c)
        if prev is not None and d <= prev:
            raise DataError(f"Kurse nicht streng aufsteigend bei {d}")
        prev = d
        if not (c > 0):                    # fängt auch NaN
            raise DataError(f"Unplausibler Kurs {c} am {d}")
        key = (d.year, d.month)
        if key >= cur:
            continue
        last[key] = (c, d)
    return [(f"{y:04d}-{m:02d}", c, d) for (y, m), (c, d) in sorted(last.items())]


def _next(y: int, m: int) -> tuple[int, int]:
    return (y + 1, 1) if m == 12 else (y, m + 1)


def decide(ticker: str, bars, today, ma_months: int = MA_MONTHS) -> MarketSignal:
    mc = month_closes(bars, today)
    if len(mc) < ma_months:
        raise DataError(f"nur {len(mc)} abgeschlossene Monate, {ma_months} nötig")
    window = mc[-ma_months:]
    y, m = int(window[0][0][:4]), int(window[0][0][5:7])
    for label, _, _ in window:
        if label != f"{y:04d}-{m:02d}":
            raise DataError(f"Monat {y:04d}-{m:02d} fehlt")
        y, m = _next(y, m)
    t = as_date(today)
    if (y, m) != (t.year, t.month):
        raise DataError(f"neuester abgeschlossener Monat {window[-1][0]} liegt nicht direkt vor {t:%Y-%m}")
    for label, _, d in window:
        if d.day < MIN_LAST_DAY:
            raise DataError(f"Monat {label}: letzter Kurs erst am {d}")
    closes = [c for _, c, _ in window]
    p = closes[-1]
    ma = sum(closes) / ma_months
    return MarketSignal(ticker=ticker, month=window[-1][0], month_close=p, ma=ma, long=p >= ma)
