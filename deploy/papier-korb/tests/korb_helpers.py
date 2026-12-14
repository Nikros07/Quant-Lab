"""Synthetische Tageskurse: je Monat Kurse am 5., 15. und letzten Werktag."""
from datetime import date, timedelta


def last_weekday(y: int, m: int) -> date:
    d = date(y + (m == 12), 1 if m == 12 else m + 1, 1) - timedelta(days=1)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


def make_bars(y: int, m: int, month_closes, current=None):
    """Monatsschlüsse ab (y, m); `current` = [(datum, kurs), ...] für den laufenden Monat."""
    bars = []
    for c in month_closes:
        bars += [(date(y, m, 5), c), (date(y, m, 15), c), (last_weekday(y, m), c)]
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return bars + list(current or [])


def rising(n=14, start=100.0):
    return [start + i for i in range(n)]


def falling(n=14, start=200.0):
    return [start - i for i in range(n)]
