"""P6: Exposure-Anteil f gegen MaxDD-Perzentile (base1x, Variante B), Block-Bootstrap wie P5.

Umsetzung genau nach results/PREREG_p6_exposure_dd_2026-12-12.md. Keine Auswahl, alle Zellen werden berichtet.
Erzeugt results/P6_exposure_dd.csv und results/SUMMARY_p6_exposure_dd.md.
Skalierung: r_f = f * r (Rest Cash mit 0 % Zins). f = 1,0 muss P5 (Variante B, base1x, Seed 50) exakt reproduzieren.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import numpy as np
import pandas as pd

import check_p5_dd_perzentile as p5

OUT_DIR = ROOT / "results"
OUT_CSV = OUT_DIR / "P6_exposure_dd.csv"
OUT_MD = OUT_DIR / "SUMMARY_p6_exposure_dd.md"
P5_CSV = OUT_DIR / "P5_dd_perzentile.csv"

FRAKTIONEN = (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3)
BLOCKLAENGEN = (21, 63)
N_PFADE = 10_000
SEED = 50
GRENZE = 20.0
SPALTEN = ["f", "blocklaenge", "horizont_tage", "n_pfade", "seed", "p50", "p95", "p99", "anteil_unter_minus20",
           "median_cagr_bootstrap", "maxdd_historisch", "cagr_historisch", "n_zeilen"]


def cagr(ret: np.ndarray, tage_pro_jahr: float = 252.0) -> float:
    """Annualisierte Rendite aus Tagesrenditen: nav[-1]^(252/n) - 1 (wie P5-Konvention, n = Anzahl Tage)."""
    ret = np.asarray(ret, float)
    nav = float(np.prod(1.0 + ret))
    return nav ** (tage_pro_jahr / len(ret)) - 1.0


def bootstrap_skaliert(base: np.ndarray, fraktionen, L: int, horizont: int, n_pfade: int, seed: int):
    """MaxDD (negativ) und CAGR je Pfad und je f; Pfad b nutzt default_rng([seed, L, b]) und denselben Indexvektor fuer alle f."""
    dd = {f: np.empty(n_pfade) for f in fraktionen}
    cg = {f: np.empty(n_pfade) for f in fraktionen}
    n = len(base)
    for b in range(n_pfade):
        rng = np.random.default_rng([seed, L, b])
        idx = p5.stationary_indices(n, horizont, L, rng)
        r = base[idx]
        for f in fraktionen:
            rf = f * r
            dd[f][b] = p5.max_drawdown(rf)
            cg[f][b] = cagr(rf)
    return dd, cg


def lade_basis(df: pd.DataFrame):
    """Variante B, base1x; gepaarte Bereinigung wie P5 (Zeilen mit NaN in base1x oder bh entfernt)."""
    base, _bh, n_zeilen, _n_entf = p5.variante_serien(df, "B")
    return base, n_zeilen


def rechne(df: pd.DataFrame, n_pfade: int = N_PFADE, seed: int = SEED, fraktionen=FRAKTIONEN,
           blocklaengen=BLOCKLAENGEN) -> pd.DataFrame:
    base, n_zeilen = lade_basis(df)
    rows = []
    for L in blocklaengen:
        for hz in (n_zeilen, p5.HORIZONT_10J):
            dd, cg = bootstrap_skaliert(base, fraktionen, L, hz, n_pfade, seed)
            for f in fraktionen:
                k = p5.kennzahlen(dd[f])
                rows.append({"f": f, "blocklaenge": L, "horizont_tage": hz, "n_pfade": n_pfade, "seed": seed,
                             "p50": k["p50"], "p95": k["p95"], "p99": k["p99"],
                             "anteil_unter_minus20": k["anteil_unter_minus20"],
                             "median_cagr_bootstrap": float(np.median(cg[f])) * 100.0,
                             "maxdd_historisch": -p5.max_drawdown(f * base) * 100.0,
                             "cagr_historisch": cagr(f * base) * 100.0,
                             "n_zeilen": n_zeilen})
    return pd.DataFrame(rows, columns=SPALTEN)


def groesstes_f(res: pd.DataFrame, grenze: float = GRENZE) -> pd.DataFrame:
    """Je (L, Horizont) das groesste f des Rasters mit p95 <= Grenze (NaN, wenn keines)."""
    out = []
    for (L, hz), g in res.groupby(["blocklaenge", "horizont_tage"], sort=False):
        ok = g[g.p95 <= grenze]
        out.append({"blocklaenge": L, "horizont_tage": hz, "f_max": float(ok.f.max()) if len(ok) else float("nan")})
    return pd.DataFrame(out)


def pruefe_regression(res: pd.DataFrame, p5_csv: Path = P5_CSV, tol: float = 1e-9) -> None:
    """f = 1,0 muss die P5-Zahlen (Variante B, base1x) fuer p50/p95/p99, Anteil < -20 % und historischen MaxDD reproduzieren."""
    ref = pd.read_csv(p5_csv)
    ref = ref[(ref.variante == "B") & (ref.serie == "base1x") & (ref.seed == SEED)]
    eins = res[res.f == 1.0]
    if len(eins) != len(ref):
        raise SystemExit(f"ABBRUCH: {len(eins)} Zeilen mit f=1,0, erwartet {len(ref)} (P5-Referenz)")
    for r in eins.itertuples():
        m = ref[(ref.blocklaenge == r.blocklaenge) & (ref.horizont_tage == r.horizont_tage)]
        if len(m) != 1:
            raise SystemExit(f"ABBRUCH: keine eindeutige P5-Referenz fuer L={r.blocklaenge}, Horizont={r.horizont_tage}")
        m = m.iloc[0]
        for spalte in ("p50", "p95", "p99", "anteil_unter_minus20", "maxdd_historisch"):
            if abs(getattr(r, spalte) - float(m[spalte])) > tol:
                raise SystemExit(f"ABBRUCH: f=1,0 weicht von P5 ab ({spalte}, L={r.blocklaenge}, "
                                 f"Horizont={r.horizont_tage}): {getattr(r, spalte)} vs {m[spalte]}")


def tab(d: pd.DataFrame) -> str:
    z = ["| f | L | Horizont | p50 % | p95 % | p99 % | Anteil < -20 % | Median-CAGR Bootstrap % | MaxDD hist. % | CAGR hist. % |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in d.itertuples():
        z.append(f"| {r.f:.1f} | {r.blocklaenge} | {r.horizont_tage} | {r.p50:.2f} | {r.p95:.2f} | {r.p99:.2f} | "
                 f"{r.anteil_unter_minus20:.4f} | {r.median_cagr_bootstrap:.2f} | {r.maxdd_historisch:.2f} | {r.cagr_historisch:.2f} |")
    return "\n".join(z)


def schreibe_summary(res: pd.DataFrame) -> None:
    gf = groesstes_f(res)
    k = ["# P6: Exposure-Anteil gegen MaxDD-Perzentile (base1x, Variante B)", "",
         "Nach `results/PREREG_p6_exposure_dd_2026-12-12.md`, unveraendert umgesetzt. Keine Anlageberatung; die Einordnung trifft Nick. "
         "Schaden S = -MaxDD in %, p95 = Schaden, den 95 % der Pfade nicht ueberschreiten. 10 000 Pfade je Zelle, Seed 50, Daten bis 2022-12-30. "
         "Skalierung r_f = f * r, Rest Cash mit 0 % Zins (vorsichtig). f = 1,0 reproduziert P5 exakt (Regressionspruefung bestanden).", "",
         "## Kurzfassung: groesstes f des Rasters mit p95 <= 20 %", "",
         "| L | Horizont (Tage) | groesstes f |", "|---|---|---|"]
    for r in gf.itertuples():
        k.append(f"| {r.blocklaenge} | {r.horizont_tage} | {'keines im Raster' if np.isnan(r.f_max) else f'{r.f_max:.1f}'} |")
    k += ["", "Beschreibung, keine Bestehen-Schwelle: ein p95 von 20 % heisst, dass in etwa 5 von 100 Pfaden die Grenze trotzdem ueberschritten wird; "
          "p99 steht in der Tabelle darunter.", "", "## Alle Zellen", "", tab(res), "",
          "## Lesarten und Einschraenkungen", "",
          "- Skalierte Tagesrendite r_f = f * r, taeglich auf den Anteil f nachgefuehrt, Rest Cash mit 0 % Zins; ein echter Cash-Zins haette die Rendite etwas angehoben.",
          "- Keine Zusatzkosten fuers Nachfuehren, keine Steuer, kein Hebel.",
          "- Median-CAGR Bootstrap = Median von nav[-1]^(252/Horizont) - 1 ueber die 10 000 Pfade; CAGR hist. = dieselbe Formel auf der Originalreihe.",
          "- Block-Bootstrap bewahrt Abhaengigkeit nur innerhalb der Bloecke, zeigt keine Pfade ausserhalb der Historie; die Perzentile sind keine Prognose.",
          "- Gleiche Indexvektoren je Pfad fuer alle f (gepaart), Seed 50, Pfad b mit default_rng([50, L, b]) wie P5."]
    OUT_MD.write_text("\n".join(k) + "\n", encoding="utf-8")


def main() -> None:
    df = p5.lade()
    res = rechne(df)
    pruefe_regression(res)
    res.to_csv(OUT_CSV, index=False)
    schreibe_summary(res)
    print(res.to_string())
    print(groesstes_f(res).to_string())


if __name__ == "__main__":
    main()
