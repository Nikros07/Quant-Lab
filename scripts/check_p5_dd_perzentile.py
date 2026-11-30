"""P5: Perzentile des maximalen Drawdowns (base1x, Vergleich B&H) per stationaerem Block-Bootstrap.

Umsetzung genau nach results/PREREG_p5_dd_perzentile_2026-11-30.md. Keine Auswahl, alle Zellen werden berichtet.
Erzeugt results/P5_dd_perzentile.csv und results/SUMMARY_p5_dd_perzentile.md.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import numpy as np
import pandas as pd

OUT_DIR = ROOT / "results"
IN_RET = OUT_DIR / "P2_basket_returns.csv"
OUT_CSV = OUT_DIR / "P5_dd_perzentile.csv"
OUT_MD = OUT_DIR / "SUMMARY_p5_dd_perzentile.md"

HOLDOUT = pd.Timestamp("2023-01-01")
VARIANTEN = ("A", "B", "C", "D")
SERIEN = ("base1x", "bh")
BLOCKLAENGEN = (21, 63)
N_PFADE = 10_000
SEED = 50
CHECK_SEEDS = (51, 52)
N_PFADE_CHECK = 2000
HORIZONT_10J = 2520
QUANTILE = (50, 95, 99)
SPALTEN = ["variante", "serie", "blocklaenge", "horizont_tage", "n_pfade", "seed", "p50", "p95", "p99",
           "anteil_unter_minus20", "anteil_unter_minus30", "maxdd_historisch", "n_zeilen", "n_entfernt"]


def stationary_indices(n_src: int, n_out: int, mean_block: float, rng: np.random.Generator) -> np.ndarray:
    """Wie H15 `stationary_indices`: Indexvektor der Laenge n_out aus einer Quellreihe der Laenge n_src, zyklisch."""
    if n_src < 1 or n_out < 1:
        raise ValueError("n_src und n_out muessen >= 1 sein")
    if mean_block < 1:
        raise ValueError("mean_block muss >= 1 sein")
    p = 1.0 / mean_block
    pos = np.arange(n_out)
    neu = rng.random(n_out) < p
    neu[0] = True
    starts = rng.integers(0, n_src, n_out)
    block_pos = np.maximum.accumulate(np.where(neu, pos, 0))
    return (starts[block_pos] + (pos - block_pos)) % n_src


def max_drawdown(ret: np.ndarray) -> float:
    """MaxDD (negativ): nav = cumprod(1+r) ohne Anfangswert, dd = nav / Maximum - 1, min(dd)."""
    ret = np.asarray(ret, float)
    nav = np.cumprod(1.0 + ret)
    dd = nav / np.maximum.accumulate(nav) - 1.0
    return float(dd.min())


def lade(path: Path = IN_RET) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    if (df["date"] >= HOLDOUT).any():
        raise SystemExit("ABBRUCH: Datei enthaelt Daten ab 2023-01-01 (Holdout gesperrt).")
    return df


def variante_serien(df: pd.DataFrame, v: str):
    """Gepaarte Bereinigung: Zeilen mit NaN in base1x oder bh entfernen. Rueckgabe (base1x, bh, n_zeilen, n_entfernt)."""
    sub = df[[f"{v}_base1x", f"{v}_bh"]]
    ok = sub.notna().all(axis=1)
    sub = sub[ok]
    b = sub[f"{v}_base1x"].to_numpy(float)
    h = sub[f"{v}_bh"].to_numpy(float)
    if (b <= -1).any() or (h <= -1).any():
        raise SystemExit("ABBRUCH: Rendite <= -100 % gefunden.")
    return b, h, len(sub), int((~ok).sum())


def bootstrap_maxdd(base: np.ndarray, bh: np.ndarray, L: int, horizont: int, n_pfade: int, seed: int):
    """MaxDD je Pfad (negativ) fuer base1x und bh, gleicher Indexvektor je Pfad; Pfad b: default_rng([seed, L, b])."""
    n = len(base)
    out_b = np.empty(n_pfade)
    out_h = np.empty(n_pfade)
    for b in range(n_pfade):
        rng = np.random.default_rng([seed, L, b])
        idx = stationary_indices(n, horizont, L, rng)
        out_b[b] = max_drawdown(base[idx])
        out_h[b] = max_drawdown(bh[idx])
    return out_b, out_h


def kennzahlen(maxdd: np.ndarray) -> dict:
    s = -np.asarray(maxdd, float) * 100.0
    p50, p95, p99 = (float(np.percentile(s, q)) for q in QUANTILE)
    return {"p50": p50, "p95": p95, "p99": p99,
            "anteil_unter_minus20": float(np.mean(maxdd < -0.20)),
            "anteil_unter_minus30": float(np.mean(maxdd < -0.30))}


def rechne(df: pd.DataFrame, n_pfade: int = N_PFADE, seed: int = SEED, varianten=VARIANTEN, blocklaengen=BLOCKLAENGEN):
    rows = []
    for v in varianten:
        base, bh, n_zeilen, n_entf = variante_serien(df, v)
        hist = {"base1x": max_drawdown(base) * 100.0, "bh": max_drawdown(bh) * 100.0}
        for L in blocklaengen:
            for hz in (n_zeilen, HORIZONT_10J):
                mb, mh = bootstrap_maxdd(base, bh, L, hz, n_pfade, seed)
                for serie, arr in (("base1x", mb), ("bh", mh)):
                    k = kennzahlen(arr)
                    rows.append({"variante": v, "serie": serie, "blocklaenge": L, "horizont_tage": hz,
                                 "n_pfade": n_pfade, "seed": seed, **k,
                                 "maxdd_historisch": -hist[serie], "n_zeilen": n_zeilen, "n_entfernt": n_entf})
    return pd.DataFrame(rows, columns=SPALTEN)


def seed_check(df: pd.DataFrame):
    rows = []
    base, bh, n_zeilen, _ = variante_serien(df, "B")
    for s in CHECK_SEEDS:
        for L in BLOCKLAENGEN:
            for hz in (n_zeilen, HORIZONT_10J):
                mb, _ = bootstrap_maxdd(base, bh, L, hz, N_PFADE_CHECK, s)
                k = kennzahlen(mb)
                rows.append({"seed": s, "blocklaenge": L, "horizont_tage": hz, "p95": k["p95"], "p99": k["p99"]})
    return pd.DataFrame(rows)


def lage(x: float) -> str:
    return "ueber 20 %" if x > 20.0 else ("genau 20 %" if x == 20.0 else "unter 20 %")


def tab(d: pd.DataFrame) -> str:
    z = ["| Var | Serie | L | Horizont | p50 % | p95 % | p99 % | Anteil < -20 % | Anteil < -30 % | MaxDD hist. % |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in d.itertuples():
        z.append(f"| {r.variante} | {r.serie} | {r.blocklaenge} | {r.horizont_tage} | {r.p50:.2f} | {r.p95:.2f} | {r.p99:.2f} | "
                 f"{r.anteil_unter_minus20:.4f} | {r.anteil_unter_minus30:.4f} | {r.maxdd_historisch:.2f} |")
    return "\n".join(z)


def schreibe_summary(res: pd.DataFrame, chk: pd.DataFrame) -> None:
    bb = res[(res.variante == "B") & (res.serie == "base1x")]
    k = ["# P5: Perzentile des maximalen Drawdowns (Block-Bootstrap)", "",
         "Nach `results/PREREG_p5_dd_perzentile_2026-11-30.md`, unveraendert umgesetzt. Keine Anlageberatung; die Einordnung trifft Nick. "
         "Schaden S = -MaxDD in %, p95 = Schaden, den 95 % der Pfade nicht ueberschreiten. 10 000 Pfade je Zelle, Seed 50, Daten bis 2022-12-30.", "",
         "## Kurzfassung: Haupt-Variante B, base1x (Grenze 20 %, nur beschreibend)", "",
         "| L | Horizont (Tage) | p50 % | p95 % | p95 vs 20 % | p99 % | p99 vs 20 % | Anteil < -20 % | Anteil < -30 % | MaxDD hist. % |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in bb.itertuples():
        k.append(f"| {r.blocklaenge} | {r.horizont_tage} | {r.p50:.2f} | {r.p95:.2f} | {lage(r.p95)} | {r.p99:.2f} | {lage(r.p99)} | "
                 f"{r.anteil_unter_minus20:.4f} | {r.anteil_unter_minus30:.4f} | {r.maxdd_historisch:.2f} |")
    richt = {(lage(r.p95), lage(r.p99)) for r in bb.itertuples()}
    k += ["", "Zeigen Blocklaengen oder Horizonte in verschiedene Richtungen, steht das oben in den Zeilen; es gibt keine Bestehen-Schwelle "
          "und keine Auswahl der guenstigsten Zelle." + (" Hier liegen die Zellen nicht alle gleich." if len(richt) > 1 else " Hier liegen alle vier Zellen gleich."),
          "", "## Alle Zellen", "", tab(res), "",
          "Je Variante: n_zeilen und n_entfernt (gepaart entfernte Zeilen mit fehlendem Wert):", ""]
    for v, g in res.groupby("variante"):
        k.append(f"- {v}: {int(g.n_zeilen.iloc[0])} Zeilen, {int(g.n_entfernt.iloc[0])} entfernt")
    k += ["", "## Seed-Empfindlichkeit (nur informativ, Variante B, base1x, 2000 Pfade, Seeds 51 und 52)", "",
          "| Seed | L | Horizont | p95 % | p99 % |", "|---|---|---|---|---|"]
    for r in chk.itertuples():
        k.append(f"| {r.seed} | {r.blocklaenge} | {r.horizont_tage} | {r.p95:.2f} | {r.p99:.2f} |")
    k += ["", "## Lesarten bei Unklarem (woertlichste Lesart)", "",
          "- Quellreihe fuer den Bootstrap ist die bereinigte Reihe der Variante (n_zeilen); der Indexvektor hat Laenge Horizont, Startstellen aus der ganzen Quellreihe, Modulo n_zeilen.",
          "- Je Pfad `rng = default_rng([50, L, b])`, daraus zuerst `random(Horizont)` fuer Blockstarts, dann `integers(0, n, Horizont)` (wie H15); beide Horizonte nutzen denselben Pfadseed.",
          "- Der historische MaxDD steht in der CSV als positiver Schaden in % (wie p50/p95/p99), Perzentile und Anteile aus dem Bootstrap in % bzw. Anteil.",
          "- Seed-Empfindlichkeit steht nur hier, nicht in der CSV.", "",
          "## Einschraenkungen (aus der Festlegung)", "",
          "- Der Bootstrap bewahrt Abhaengigkeit nur innerhalb der Bloecke (Volatilitaetscluster, Trendphasen laenger als L gehen teilweise verloren).",
          "- Er zeigt keine Pfade, die in der Historie nicht vorkamen.",
          "- Der historische MaxDD ist nur eine Realisierung; der Bootstrap-Median liegt bei base1x ueber ihm (Beschreibung, keine Deutung).",
          "- Die Perzentile des vollen Horizonts sind keine Prognose.",
          "- Kosten sind in den Tagesrenditen enthalten (Annahme wie H12/P2); es wird nichts neu gewichtet.",
          "- Nachrechnung durch DAT-N siehe LOGBUCH 2026-11-30 (Runde 4); Abweichungen ueber 0,1 Pp werden dort gemeldet."]
    OUT_MD.write_text("\n".join(k) + "\n", encoding="utf-8")


def main() -> None:
    df = lade()
    res = rechne(df)
    res.to_csv(OUT_CSV, index=False)
    chk = seed_check(df)
    schreibe_summary(res, chk)
    print(res.to_string())
    print(chk.to_string())


if __name__ == "__main__":
    main()
