"""Sondierung (nur lesen, nichts wird gespeichert): Gibt es kostenlose Spot-Kurse fuer Gold/EURUSD,
die TradingView (OANDA) naeher kommen als Yahoo-Futures? Druckt 5-min-Kerzen aus Dukascopy-Tickdaten.
Aufruf: python scripts/probe_dukascopy.py XAUUSD 2026-12-02 10
"""
import lzma
import struct
import sys

import pandas as pd
import requests

SCALE = {"XAUUSD": 1000.0, "EURUSD": 100000.0}


def ticks(sym: str, day: str, hour: int) -> pd.DataFrame:
    d = pd.Timestamp(day)
    url = f"https://datafeed.dukascopy.com/datafeed/{sym}/{d.year:04d}/{d.month - 1:02d}/{d.day:02d}/{hour:02d}h_ticks.bi5"
    r = requests.get(url, timeout=30)
    print("GET", url, r.status_code, len(r.content))
    r.raise_for_status()
    raw = lzma.decompress(r.content) if r.content else b""
    base = pd.Timestamp(d.year, d.month, d.day, hour, tz="UTC")
    rows = []
    for i in range(0, len(raw) - 19, 20):
        ms, ask, bid, av, bv = struct.unpack(">IIIff", raw[i:i + 20])
        rows.append((base + pd.Timedelta(milliseconds=ms), ask / SCALE[sym], bid / SCALE[sym]))
    return pd.DataFrame(rows, columns=["t", "ask", "bid"]).set_index("t")


if __name__ == "__main__":
    sym, day, hour = sys.argv[1], sys.argv[2], int(sys.argv[3])
    t = ticks(sym, day, hour)
    t["mid"] = (t["ask"] + t["bid"]) / 2
    print(len(t), "Ticks, Spread im Mittel", round((t["ask"] - t["bid"]).mean(), 5))
    bars = t["mid"].resample("5min").ohlc()
    bars["ticks"] = t["mid"].resample("5min").count()
    print(bars.round(3).to_string())
