"""Aufruf: python -m korb [--today YYYY-MM-DD] [--dir log]

Lädt den Zustand aus <dir>/state.json (fehlt er, wird ein neues Papierdepot mit 10 000 angelegt),
holt Kurse, führt einen Tageslauf aus und schreibt nav.csv, trades.csv, signals.csv und state.json.
Kein Broker, keine Orders, kein echtes Geld.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .run import new_state, run_day
from .signal import as_date

NAV_COLS = ["date", "book", "nav", "cash", "invested_pct", "n_positions"]
TRADE_COLS = ["date", "book", "ticker", "side", "notional", "price", "price_date", "units_after", "cost",
              "signal_month", "signal"]
SIGNAL_COLS = ["decided_on", "month", "ticker", "month_close", "ma12", "distance_pct", "signal"]


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _write(path: Path, cols, rows) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def write_logs(out: Path, state: dict, nav_rows, trade_rows, signal_rows) -> None:
    out.mkdir(parents=True, exist_ok=True)
    keys = {(r["date"], r["book"]) for r in nav_rows}
    navs = [r for r in _read(out / "nav.csv") if (r["date"], r["book"]) not in keys] + nav_rows
    navs.sort(key=lambda r: (r["date"], r["book"]))
    _write(out / "nav.csv", NAV_COLS, navs)
    _write(out / "trades.csv", TRADE_COLS, _read(out / "trades.csv") + trade_rows)
    _write(out / "signals.csv", SIGNAL_COLS, _read(out / "signals.csv") + signal_rows)
    tmp = out / "state.json.tmp"
    tmp.write_text(json.dumps(state, indent=1, sort_keys=True), encoding="utf-8")
    tmp.replace(out / "state.json")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="korb")
    ap.add_argument("--today", help="Datum des Laufs (Standard: heute UTC)")
    ap.add_argument("--dir", default=str(Path(__file__).resolve().parent.parent / "log"))
    a = ap.parse_args(argv)
    today = as_date(a.today) if a.today else datetime.now(timezone.utc).date()
    out = Path(a.dir)

    sp = out / "state.json"
    state = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else new_state(today)
    if state.get("last_run") and as_date(state["last_run"]) > today:
        print(f"Zustand ist neuer ({state['last_run']}) als der Lauf ({today}); nichts zu tun.")
        return 0

    from .data import fetch
    bars, errors = fetch(state["markets"])
    state, nav_rows, trade_rows, signal_rows, notes = run_day(state, bars, today, errors)
    write_logs(out, state, nav_rows, trade_rows, signal_rows)

    print(f"Lauf {today}: {len(bars)} von {len(state['markets'])} Märkten geladen, "
          f"{len(signal_rows)} neue Signale, {len(trade_rows)} Papier-Trades")
    for r in nav_rows:
        print(f"  {r['book']:10s} NAV {r['nav']:>11,.2f}  investiert {r['invested_pct']:5.1f} %  "
              f"Positionen {r['n_positions']}")
    for n in notes:
        print(f"  Hinweis: {n}")
    # Ganz ohne Kurse ist der Lauf fehlgeschlagen (Actions zeigt Rot), sonst grün.
    return 1 if not bars else 0


if __name__ == "__main__":
    sys.exit(main())
