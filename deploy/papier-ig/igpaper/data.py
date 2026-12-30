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


# ----------------------------------------------------------------------------------------------------------------------
# OANDA (Demo-Zugang, kostenlos): dieselbe Kursquelle wie TradingView "OANDA:XAUUSD" / "OANDA:EURUSD", mit Tick-Volumen.
# Der Token kommt aus dem GitHub-Secret OANDA_TOKEN (Umgebungsvariable). Er wird nie ausgegeben oder gespeichert.
# ----------------------------------------------------------------------------------------------------------------------
OANDA_HOST = "api-fxpractice.oanda.com"
OANDA_PAGE = 4000          # Kerzen je Abruf (OANDA erlaubt 5000)


def _oanda_time(ts: pd.Timestamp) -> str:
    return ts.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S.000000000Z")


def parse_oanda(payload: dict) -> pd.DataFrame:
    """Fertige Kerzen (complete=true) als DataFrame im Archivformat. Mittelkurs (price=M)."""
    rows = []
    for c in payload.get("candles", []):
        if not c.get("complete"):
            continue
        m = c["mid"]
        rows.append((pd.Timestamp(c["time"]), float(m["o"]), float(m["h"]), float(m["l"]), float(m["c"]),
                     float(c.get("volume", 0))))
    if not rows:
        return pd.DataFrame(columns=COLS, index=pd.DatetimeIndex([], tz="UTC"))
    df = pd.DataFrame(rows, columns=["t", *COLS]).set_index("t")
    df.index = pd.DatetimeIndex(df.index).tz_convert("UTC")
    return df


def fetch_oanda(instrument: str, token: str, since: pd.Timestamp, now: pd.Timestamp, host: str = OANDA_HOST,
                get=requests.get, retries: int = 3) -> pd.DataFrame:
    """5-min-Kerzen ab `since` bis jetzt, seitenweise. Nur Lesen (Kerzen), keine Konto- oder Order-Endpunkte."""
    frames, cur = [], since
    while cur < now:
        last_err, payload = None, None
        for k in range(retries):
            try:
                r = get(f"https://{host}/v3/instruments/{instrument}/candles",
                        params={"granularity": "M5", "price": "M", "from": _oanda_time(cur), "count": OANDA_PAGE},
                        headers={"Authorization": f"Bearer {token}"}, timeout=30)
                r.raise_for_status()
                payload = r.json()
                break
            except Exception as e:  # noqa: BLE001
                code = getattr(getattr(e, "response", None), "status_code", None)
                last_err = type(e).__name__ + (f" {code}" if code else "")
                time.sleep(2 * (k + 1))
        if payload is None:
            raise RuntimeError(f"OANDA-Abruf {instrument} fehlgeschlagen: {last_err}")  # Token steht nie in der Meldung
        raw = payload.get("candles", [])
        df = parse_oanda(payload)
        if not df.empty:
            frames.append(df)
        if len(raw) < OANDA_PAGE or not raw:
            break
        nxt = pd.Timestamp(raw[-1]["time"]).tz_convert("UTC") + pd.Timedelta(minutes=5)
        if nxt <= cur:
            break
        cur = nxt
    if not frames:
        return pd.DataFrame(columns=COLS, index=pd.DatetimeIndex([], tz="UTC"))
    out = pd.concat(frames)
    return out[~out.index.duplicated(keep="last")].sort_index()


def find_gaps(df: pd.DataFrame | None, since: pd.Timestamp, now: pd.Timestamp, bar_min: int = 5,
              hours_utc: tuple = (7, 17), min_missing: int = 3) -> list[tuple[str, str]]:
    """Luecken in den Handelszeiten (Mo-Fr, 07-17 UTC): mindestens `min_missing` fehlende Kerzen am Stueck."""
    if df is None or df.empty:
        return [(str(since), str(now))]
    want = pd.date_range(since.ceil(f"{bar_min}min"), now.floor(f"{bar_min}min") - pd.Timedelta(minutes=bar_min),
                         freq=f"{bar_min}min", tz="UTC")
    want = want[(want.day_of_week < 5) & (want.hour >= hours_utc[0]) & (want.hour < hours_utc[1])]
    miss = want[~want.isin(df.index)]
    gaps, run = [], []
    for t in miss:
        if run and t - run[-1] > pd.Timedelta(minutes=bar_min):
            if len(run) >= min_missing:
                gaps.append((str(run[0]), str(run[-1] + pd.Timedelta(minutes=bar_min))))
            run = []
        run.append(t)
    if len(run) >= min_missing:
        gaps.append((str(run[0]), str(run[-1] + pd.Timedelta(minutes=bar_min))))
    return gaps
