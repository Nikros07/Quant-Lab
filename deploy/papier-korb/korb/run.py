"""Ein Tageslauf ohne Ein-/Ausgabe: bewerten, Signale bestimmen, je Markt höchstens einmal pro Monat umschichten.

Ablauf (deterministisch, idempotent bei Wiederholung am selben Tag):
1. Alle Depots mit den neuesten Schlusskursen bewerten.
2. Je Markt das Monats-MA12-Signal aus den abgeschlossenen Monaten bestimmen (Fehler -> kein Signal).
3. Hat ein Markt einen Kurs aus dem laufenden Monat und wurde in diesem Monat noch nicht umgeschichtet,
   wird er auf das Ziel gebracht: exposure * NAV / Anzahl Märkte, wenn long, sonst 0.
   Ausführung = erster Schlusskurs des neuen Monats (wie im Backtest: Signal am Monatsschluss,
   Handel zum Schluss des Folgetags).
4. Ohne gültiges Signal wird in dem Markt NICHT gehandelt (NO TRADE). Haben weniger als
   MIN_VALID Märkte ein gültiges Signal, wird an diesem Tag gar nicht gehandelt.
"""
from __future__ import annotations

from .book import Book
from .signal import DataError, MarketSignal, as_date, decide

MARKETS = ["^GSPC", "^IXIC", "^DJI", "^N225", "^FTSE", "^GDAXI", "^FCHI", "^HSI", "^AXJO",
           "^GSPTSE", "^KS11", "^STOXX50E", "EEM", "EFA", "TLT", "GC=F", "BTC-USD"]   # H6: H5 ohne CL=F
EXPOSURE = 0.7            # H22 scale70, siehe deploy/mt5/TrendFilter_MA12_v3_US500_D1_w070.set
COST_BPS = 10.0           # wie H5/H6 je Wechsel
START_CASH = 10_000.0
MIN_VALID = 12
STRATEGY = "ma12_w070"
BENCH = "bh_korb"         # Pflichtvergleich: gleichgewichteter Buy&Hold-Korb, voll investiert, monatlich ausgeglichen


def new_state(today) -> dict:
    books = {STRATEGY: Book(STRATEGY, EXPOSURE, START_CASH), BENCH: Book(BENCH, 1.0, START_CASH)}
    return {"version": 1, "start": as_date(today).isoformat(), "markets": list(MARKETS),
            "books": {k: b.to_dict() for k, b in books.items()}, "signal_logged": {}}


def latest_prices(bars_by_ticker: dict) -> dict:
    out = {}
    for t, bars in bars_by_ticker.items():
        if bars:
            d, p = bars[-1]
            out[t] = (as_date(d), float(p))
    return out


def run_day(state: dict, bars_by_ticker: dict, today, fetch_errors: dict | None = None):
    """Gibt (neuer_zustand, nav_zeilen, handels_zeilen, signal_zeilen, notizen) zurück."""
    today = as_date(today)
    month = f"{today:%Y-%m}"
    markets = state["markets"]
    books = {k: Book.from_dict(v) for k, v in state["books"].items()}
    notes = [f"{t}: {e}" for t, e in sorted((fetch_errors or {}).items())]

    prices = latest_prices(bars_by_ticker)
    for b in books.values():
        b.mark(prices)

    signals: dict[str, MarketSignal] = {}
    for t in markets:
        bars = bars_by_ticker.get(t)
        if not bars:
            continue
        try:
            signals[t] = decide(t, bars, today)
        except DataError as e:
            notes.append(f"{t}: kein Signal ({e})")

    signal_rows = []
    logged = dict(state.get("signal_logged", {}))
    for t, s in signals.items():
        if logged.get(t) != s.month:
            signal_rows.append({"decided_on": today.isoformat(), "month": s.month, "ticker": t,
                                "month_close": round(s.month_close, 6), "ma12": round(s.ma, 6),
                                "distance_pct": round(s.distance * 100, 3), "signal": "LONG" if s.long else "CASH"})
            logged[t] = s.month

    trade_rows = []
    if len(signals) < MIN_VALID:
        notes.append(f"nur {len(signals)} gültige Signale (< {MIN_VALID}): heute kein Handel")
    else:
        for b in books.values():
            nav_ref = b.nav()
            # durch (1 + Kosten) geteilt, damit Kosten nie mit geliehenem Geld bezahlt werden (Bargeld >= 0)
            per_market = b.exposure * nav_ref / len(markets) / (1 + COST_BPS / 1e4)
            for t in markets:
                if t not in signals or t not in prices:
                    continue
                if prices[t][0].strftime("%Y-%m") != month:   # noch kein Kurs aus dem neuen Monat
                    continue
                if b.rebalanced.get(t) == month:
                    continue
                want_long = signals[t].long if b.name == STRATEGY else True
                row = b.trade_to(t, per_market if want_long else 0.0, COST_BPS)
                b.rebalanced[t] = month
                if row is not None:
                    row.update({"date": today.isoformat(), "signal_month": signals[t].month,
                                "signal": "LONG" if want_long else "CASH"})
                    trade_rows.append(row)

    nav_rows = []
    for b in books.values():
        n_long = sum(1 for t in b.units if b.units[t] > 0)
        nav_rows.append({"date": today.isoformat(), "book": b.name, "nav": round(b.nav(), 2),
                         "cash": round(b.cash, 2), "invested_pct": round(b.invested() * 100, 2),
                         "n_positions": n_long})

    new = dict(state)
    new["books"] = {k: b.to_dict() for k, b in books.items()}
    new["signal_logged"] = logged
    new["last_run"] = today.isoformat()
    return new, nav_rows, trade_rows, signal_rows, notes
