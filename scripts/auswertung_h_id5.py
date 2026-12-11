"""Auswertung H-ID5 (Cloud-Papierlauf: Variante B gegen Hauptlinie A), Kriterien wie in docs/HYPOTHESEN.md vorab festgelegt.

Aufruf:  python scripts/auswertung_h_id5.py [pfad/trades.csv]      (Standard: der Log-Zweig papier-ig-log wird per git show gelesen)
Nur Auswertung, keine Aenderung der Konten. Keine Zahl hier waehlt eine Variante nach: die Kriterien stehen vorher fest.

Festlegung der Rechengroessen (vor dem ersten B-Trade, hier fixiert):
- R je Trade nach Kosten = pnl_netto / Risikobetrag (Konto 10 000 x 0,5 % = 50 USD). Nur Trades mit Entscheidung FOLGEN und Status geschlossen.
- A = Konto Cloud-Full (B ist ebenfalls Full), B = Cloud-Full-B. Nur Trades ab Start von B (2026-12-11).
- (a) mittleres R je Trade von B >= +0,10.
- (b) Differenz B minus A je Handelstag (Tagesmittel R je Trade; nur Tage, an denen beide mindestens einen Trade haben), gepaarter t >= 2
      und mittlere Differenz >= +0,10.
- (c) beide Haelften der Laufzeit (nach Kalendermitte der B-Trades): mittleres R von B >= 0.
- Mindestmenge: 60 abgeschlossene Trades von B; vorher nur "noch keine Aussage".
"""
from __future__ import annotations

import io
import subprocess
import sys

import numpy as np
import pandas as pd

RISK_USD = 50.0
START_B = pd.Timestamp("2026-12-11T00:00:00+01:00")
MIN_TRADES = 60


def load_trades(path: str | None) -> pd.DataFrame:
    if path:
        return pd.read_csv(path)
    out = subprocess.run(["git", "show", "origin/papier-ig-log:deploy/papier-ig/log/trades.csv"], capture_output=True, text=True, check=True)
    return pd.read_csv(io.StringIO(out.stdout))


def closed(df: pd.DataFrame, konto: str) -> pd.DataFrame:
    d = df[(df["konto"] == konto) & (df["entscheidung"] == "FOLGEN") & (df["status"] == "geschlossen")].copy()
    d["einstieg_zeit"] = pd.to_datetime(d["einstieg_zeit"], utc=True)
    d = d[d["einstieg_zeit"] >= START_B.tz_convert("UTC")]
    d["R"] = d["pnl_netto"].astype(float) / RISK_USD
    d["tag"] = d["einstieg_zeit"].dt.tz_convert("Europe/Berlin").dt.date
    return d


def evaluate(df: pd.DataFrame, a_name: str = "Cloud-Full", b_name: str = "Cloud-Full-B") -> dict:
    a, b = closed(df, a_name), closed(df, b_name)
    res = {"n_b": len(b), "n_a": len(a)}
    if len(b) < MIN_TRADES:
        res["urteil"] = f"noch keine Aussage ({len(b)} von {MIN_TRADES} Trades)"
        res["mean_R_b"] = float(b["R"].mean()) if len(b) else float("nan")
        res["mean_R_a"] = float(a["R"].mean()) if len(a) else float("nan")
        return res
    res["mean_R_b"], res["mean_R_a"] = float(b["R"].mean()), float(a["R"].mean())
    da, db = a.groupby("tag")["R"].mean(), b.groupby("tag")["R"].mean()
    both = da.index.intersection(db.index)
    diff = (db.loc[both] - da.loc[both]).to_numpy()
    res["n_tage_paar"] = int(len(both))
    if len(diff) >= 3 and diff.std(ddof=1) > 0:
        res["diff_mean"] = float(diff.mean())
        res["t"] = float(diff.mean() / (diff.std(ddof=1) / np.sqrt(len(diff))))
    else:
        res["diff_mean"], res["t"] = (float(diff.mean()) if len(diff) else float("nan")), float("nan")
    mid = b["einstieg_zeit"].min() + (b["einstieg_zeit"].max() - b["einstieg_zeit"].min()) / 2
    res["mean_R_b_h1"] = float(b.loc[b["einstieg_zeit"] <= mid, "R"].mean())
    res["mean_R_b_h2"] = float(b.loc[b["einstieg_zeit"] > mid, "R"].mean())
    ca = res["mean_R_b"] >= 0.10
    cb = res["diff_mean"] >= 0.10 and res["t"] >= 2
    cc = res["mean_R_b_h1"] >= 0 and res["mean_R_b_h2"] >= 0
    res.update({"a": ca, "b": cb, "c": cc, "urteil": "bestanden" if (ca and cb and cc) else "verworfen"})
    return res


def main() -> None:
    df = load_trades(sys.argv[1] if len(sys.argv) > 1 else None)
    for k, v in evaluate(df).items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
