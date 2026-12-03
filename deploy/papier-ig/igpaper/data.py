"""Kursdaten: Yahoo-Finance (kostenlos, ohne Schluessel) und ein Archiv der 5-min-Kerzen.

Yahoo liefert 5-min-Kerzen nur fuer die letzten 60 Tage. Das Archiv (CSV im Log-Ordner) haelt alles, was einmal fertig war,
und aendert bestehende Kerzen nie mehr (eingefroren). So rechnet jeder Lauf auf derselben Historie wie der Lauf davor.
Hinweis: Gold kommt als Futures-Kurs (GC=F), TradingView zeigt OANDA-Spot. Der Unterschied ist ein fast fester Aufschlag
(Terminkurve), Signale haengen nur von Abstaenden ab. Yahoo hat bei Forex kein Volumen: der VWAP wird dann zeitgewichtet.
"""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

HOSTS = ("query1.finance.yahoo.com", "query2.finance.yahoo.com")
UA = {"User-Agent": "Mozilla/5.0 (compatible; papier-ig/1.0)"}
COLS = ["open", "high", "low", "close", "volume"]


def fetch_yahoo(symbol: str, interval: str = "5m", rng: str = "60d", retries: int = 3) -> pd.DataFrame:
    last_err = None
    for k in range(retries):
        host = HOSTS[k % len(HOSTS)]
        try:
            r = requests.get(f"https://{host}/v8/finance/chart/{symbol}", params={"interval": interval, "range": rng},
                             headers=UA, timeout=30)
            r.raise_for_status()
            res = r.json()["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            df = pd.DataFrame({c: q.get(c) for c in COLS}, index=pd.to_datetime(res["timestamp"], unit="s", utc=True))
            df["volume"] = df["volume"].fillna(0.0)
            return df.dropna(subset=["open", "high", "low", "close"])
        except Exception as e:  # noqa: BLE001 - jede Stoerung -> naechster Versuch
            last_err = e
            time.sleep(2 * (k + 1))
    raise RuntimeError(f"Yahoo-Abruf {symbol} fehlgeschlagen: {last_err}")


def merge_archive(old: pd.DataFrame | None, new: pd.DataFrame, now: pd.Timestamp, bar_min: int = 5) -> pd.DataFrame:
    """Neue fertige Kerzen anhaengen. Bestehende bleiben unveraendert. Laufende Kerze (noch offen) wird verworfen."""
    new = new[(new.index.second == 0) & (new.index.minute % bar_min == 0)]   # Yahoo haengt die laufende Kerze mit krummer Zeit an
    new = new[new.index + pd.Timedelta(minutes=bar_min) <= now - pd.Timedelta(seconds=20)]
    if old is None or old.empty:
        return new.sort_index()
    add = new[~new.index.isin(old.index)]
    return pd.concat([old, add]).sort_index()


def load_archive(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    df.index = pd.DatetimeIndex(df.index).tz_convert("UTC") if df.index.tz else pd.DatetimeIndex(df.index).tz_localize("UTC")
    return df


def save_archive(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, float_format="%.8g")
