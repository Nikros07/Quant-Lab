"""Diagnose der Cloud-Papierkonten (Intraday Guide): woran liegt das Ergebnis, und wie viel davon ist Zufall?

Rein beschreibend (kein Test einer Hypothese). Liest `trades.csv` vom Zweig `papier-ig-log`.
Aufruf: python scripts/diagnose_cloud_bots.py <pfad/zu/trades.csv> [ausgabe.md]

Gerechnet wird:
- je Konto: Trades, Brutto, Gebühren, Netto, Mittel-R (R = Netto / 50 USD), Standardfehler, t-Wert, 95-%-Band (Bootstrap)
- Kostenanteil: wie viel vom Brutto-Ergebnis frisst die Gebühr (Spread ist im Brutto-Preis schon drin)
- Aufschlüsselung der Hauptlinie nach Symbol, Art, Richtung, Ausstiegsgrund (nur beschreibend!)
- Trennschärfe: wie viele Trades braucht man, um einen Vorteil von +0,10 R von Null zu trennen
- Überlappung: wie viele Trades der Varianten sind identisch mit der Hauptlinie (Varianten sind keine unabhängigen Tests)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RISK = 50.0


def lade(pfad: Path) -> pd.DataFrame:
    t = pd.read_csv(pfad)
    c = t[(t.status == "geschlossen") & (t.entscheidung == "FOLGEN")].copy()
    c["R"] = c.pnl_netto / RISK
    c["R_brutto"] = c.pnl_brutto / RISK
    c["ausstieg_zeit"] = pd.to_datetime(c.ausstieg_zeit, utc=True)
    return c


def boot_band(x: np.ndarray, n: int = 10000, seed: int = 7) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    m = rng.choice(x, size=(n, len(x)), replace=True).mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def je_konto(c: pd.DataFrame) -> pd.DataFrame:
    z = []
    for k, g in c.groupby("konto"):
        r = g.R.to_numpy()
        n = len(r)
        sd = r.std(ddof=1) if n > 1 else float("nan")
        se = sd / np.sqrt(n) if n > 1 else float("nan")
        lo, hi = boot_band(r) if n > 2 else (float("nan"), float("nan"))
        z.append(dict(konto=k, n=n, brutto=g.pnl_brutto.sum(), gebuehr=g.gebuehr.sum(), netto=g.pnl_netto.sum(),
                      mittel_R=r.mean(), sd_R=sd, se_R=se, t=r.mean() / se if se and se > 0 else float("nan"),
                      band_lo=lo, band_hi=hi, treffer=(r > 0).mean()))
    return pd.DataFrame(z)


def ohne_gebuehr(c: pd.DataFrame) -> pd.DataFrame:
    """Was-wäre-wenn: Ergebnis ohne die 5-USD-je-Lot-Gebühr (der Spread steckt weiter im Kurs, wie live)."""
    z = []
    for k, g in c.groupby("konto"):
        r = g.R_brutto.to_numpy()
        n = len(r)
        sd = r.std(ddof=1) if n > 1 else float("nan")
        se = sd / np.sqrt(n) if n > 1 else float("nan")
        lo, hi = boot_band(r) if n > 2 else (float("nan"), float("nan"))
        z.append(dict(konto=k, n=n, ergebnis_usd=g.pnl_brutto.sum(), mittel_R=r.mean(), t=r.mean() / se if se and se > 0 else float("nan"),
                      band_lo=lo, band_hi=hi))
    return pd.DataFrame(z)


def trennschaerfe(sd: float, edge: float = 0.10, z_alpha: float = 1.96, z_power: float = 0.84) -> int:
    """Trades, damit ein wahrer Vorteil `edge` (in R) mit 80 % Macht bei 5 % Fehlalarm erkannt wird."""
    return int(np.ceil(((z_alpha + z_power) * sd / edge) ** 2))


def haupt_detail(c: pd.DataFrame, konto: str = "Cloud-Full") -> dict[str, pd.DataFrame]:
    g = c[c.konto == konto]
    out = {}
    for spalte in ("symbol", "art", "richtung", "grund"):
        out[spalte] = g.groupby(spalte).agg(n=("R", "size"), mittel_R=("R", "mean"), brutto_R=("R_brutto", "mean"),
                                            netto_usd=("pnl_netto", "sum"))
    return out


def ueberlappung(c: pd.DataFrame, haupt: str = "Cloud-Full") -> pd.DataFrame:
    schl = ["symbol", "richtung", "einstieg_zeit"]
    h = set(map(tuple, c[c.konto == haupt][schl].to_numpy()))
    z = []
    for k, g in c.groupby("konto"):
        if k == haupt:
            continue
        s = set(map(tuple, g[schl].to_numpy()))
        z.append(dict(konto=k, n=len(s), gleich_wie_haupt=len(s & h), anteil=len(s & h) / len(s) if s else float("nan")))
    return pd.DataFrame(z)


def fmt(df: pd.DataFrame, nd: int = 2) -> str:
    return df.round(nd).to_markdown(index=False) if hasattr(df, "to_markdown") else df.round(nd).to_string(index=False)


def main(pfad: Path, ziel: Path | None) -> str:
    c = lade(pfad)
    k = je_konto(c)
    zeilen = ["# Diagnose Cloud-Papierkonten", "", f"Datei: {pfad}  ·  Trades (FOLGEN, geschlossen): {len(c)}", "",
              "## Je Konto (R = Netto / 50 USD)", "", fmt(k), ""]
    h = k[k.konto == "Cloud-Full"].iloc[0]
    zeilen += [f"Kosten: Brutto {h.brutto:.1f} USD, Gebühr {h.gebuehr:.1f} USD → Gebühr frisst {h.gebuehr / h.brutto * 100:.0f} % des Brutto "
               f"(Cloud-Full). Brutto je Trade {h.brutto / RISK / h.n:+.3f} R, Gebühr je Trade {h.gebuehr / RISK / h.n:.3f} R.", ""]
    zeilen += ["## Was-wäre-wenn: ohne Gebühr (Spread bleibt drin)", "", fmt(ohne_gebuehr(c)), ""]
    sd = h.sd_R
    zeilen += [f"Trennschärfe: Streuung je Trade {sd:.2f} R. Um einen echten Vorteil von +0,10 R je Trade zu erkennen "
               f"(80 % Macht, 5 % Fehlalarm), braucht man **{trennschaerfe(sd)} Trades** pro Konto; für +0,20 R {trennschaerfe(sd, 0.20)}. "
               f"Aktuell: {int(h.n)}.", ""]
    zeilen += ["## Hauptlinie nach Gruppen (nur beschreibend, kleine Zahlen, nicht zum Auswählen verwenden)", ""]
    for name, df in haupt_detail(c).items():
        zeilen += [f"**{name}**", "", fmt(df.reset_index()), ""]
    zeilen += ["## Überlappung der Varianten mit der Hauptlinie (gleicher Einstieg)", "", fmt(ueberlappung(c)), ""]
    text = "\n".join(zeilen)
    if ziel:
        ziel.write_text(text, encoding="utf-8")
    return text


if __name__ == "__main__":
    p = Path(sys.argv[1])
    z = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    print(main(p, z))
