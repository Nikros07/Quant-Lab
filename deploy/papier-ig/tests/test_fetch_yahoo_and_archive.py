"""Yahoo-Abruf (mit Fake-requests) und Archiv-Datei des Papier-IG: Parsen, Wiederholung/Hostwechsel, Speichern/Laden ohne Verlust."""
from __future__ import annotations

import pandas as pd
import pytest

from igpaper import data


class _Resp:
    def __init__(self, payload=None, status=200):
        self._p, self.status = payload, status

    def raise_for_status(self):
        if self.status >= 400:
            raise RuntimeError(f"HTTP {self.status}")

    def json(self):
        return self._p


def _payload(n=3):
    ts = [1_700_000_000 + 300 * i for i in range(n)]
    q = {"open": [1.0] * n, "high": [2.0] * n, "low": [0.5] * n, "close": [1.5] * n, "volume": [None] + [5] * (n - 1)}
    q["close"][1] = None                                    # Kerze ohne Schlusskurs wird verworfen
    return {"chart": {"result": [{"timestamp": ts, "indicators": {"quote": [q]}}]}}


@pytest.fixture(autouse=True)
def _kein_schlaf(monkeypatch):
    monkeypatch.setattr(data.time, "sleep", lambda s: None)


def test_fetch_yahoo_parst_und_verwirft_unvollstaendige_kerzen(monkeypatch):
    monkeypatch.setattr(data.requests, "get", lambda url, **kw: _Resp(_payload()))
    df = data.fetch_yahoo("GC=F")
    assert list(df.columns) == data.COLS and len(df) == 2
    assert str(df.index.tz) == "UTC"
    assert df["volume"].iloc[0] == 0.0                        # fehlendes Volumen (Forex) -> 0


def test_fetch_yahoo_wechselt_den_host_bei_fehler(monkeypatch):
    hosts = []

    def get(url, **kw):
        hosts.append(url.split("/")[2])
        return _Resp(status=429) if len(hosts) == 1 else _Resp(_payload())

    monkeypatch.setattr(data.requests, "get", get)
    assert len(data.fetch_yahoo("GC=F")) == 2
    assert hosts == ["query1.finance.yahoo.com", "query2.finance.yahoo.com"]


def test_fetch_yahoo_gibt_nach_allen_versuchen_klare_meldung(monkeypatch):
    monkeypatch.setattr(data.requests, "get", lambda url, **kw: _Resp(status=500))
    with pytest.raises(RuntimeError, match="Yahoo-Abruf EURUSD=X fehlgeschlagen"):
        data.fetch_yahoo("EURUSD=X", retries=2)


def test_archiv_roundtrip_ohne_verlust(tmp_path):
    idx = pd.DatetimeIndex(["2026-12-01 08:00", "2026-12-01 08:05"], tz="UTC")
    df = pd.DataFrame({"open": [1.123456789, 2.0], "high": [2.0, 3.0], "low": [0.5, 1.0], "close": [1.5, 2.5], "volume": [0.0, 7.0]}, index=idx)
    pfad = tmp_path / "x" / "bars" / "A_5m.csv"
    data.save_archive(df, pfad)                               # legt Ordner an
    neu = data.load_archive(pfad)
    pd.testing.assert_frame_equal(df, neu, check_freq=False, check_dtype=False, check_exact=False, rtol=1e-7)
    assert str(neu.index.tz) == "UTC"
    assert data.load_archive(tmp_path / "gibt_es_nicht.csv") is None
