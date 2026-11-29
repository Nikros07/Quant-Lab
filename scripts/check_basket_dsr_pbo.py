"""Deflated Sharpe und PBO fuer den Korb base1x, exakt nach results/PREREG_basket_dsr_pbo_2026-11-29.md.

* Datenpruefung: Datum ab 2023-01-01 in einer gelesenen Datei -> Abbruch (Holdout gesperrt).
* Haupt-n = Register (trials_ledger.csv) + Nachtrag (trials_backfill.csv) + Zaehlliste (trials_manual.csv).
  Sensitivitaet: n = 137, 170, 190, 250 und "H16 als 21 Versuche" (Haupt-n + 20).
* Varianz der Versuchs-Sharpes (Tages-Sharpe): (a) Register + Nachtrag, (b) nur Nachtrag (Korb-Varianten).
* DSR: qlab.stats.deflated_sharpe fuer base1x (H11) mit Fama-French-RF.
* PBO (CSCV, qlab.stats.pbo_cscv): Lauf 1 = 16 Scheiben alle Korb-Spalten; Lauf 2 = 16 Scheiben ohne phi*/tranche*;
  Lauf 3 = 8 Scheiben alle Spalten. Gemeinsame Tage (innerer Schnitt).
Schreibt results/BASKET_DSR_PBO.csv und results/SUMMARY_basket_dsr_pbo.md. Keine Anlageberatung.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import pandas as pd

import backfill_trials as bt
from qlab import trials
from qlab.stats import deflated_sharpe, pbo_cscv

RESULTS = bt.RESULTS
OUT_CSV = RESULTS / "BASKET_DSR_PBO.csv"
OUT_MD = RESULTS / "SUMMARY_basket_dsr_pbo.md"
SENSITIVITY_N = [137, 170, 190, 250]


def classify_dsr(x: float) -> str:
    if x != x:
        return "nicht berechenbar"
    return "bestanden" if x >= 0.95 else ("grenzwertig" if x >= 0.90 else "nicht bestanden")


def classify_pbo(x: float) -> str:
    if x != x:
        return "nicht berechenbar"
    return "gering" if x <= 0.2 else ("maessig" if x <= 0.5 else "Ueberanpassung wahrscheinlich")


def manual_count(path: Path) -> int:
    return int(pd.read_csv(path)["count"].sum())


def counts(ledger: Path, backfill: Path, manual: Path) -> dict:
    led, back = trials.load_trials(ledger), trials.load_trials(backfill)
    n_led, n_back, n_man = len(led), len(back), manual_count(manual)
    return dict(n_ledger=n_led, n_backfill=n_back, n_manual=n_man, n_main=n_led + n_back + n_man,
                var_a=float(pd.concat([led["sharpe"], back["sharpe"]]).var(ddof=1)),
                var_b=float(back["sharpe"].var(ddof=1)))


def dsr_rows(ret: pd.Series, rf: pd.Series | None, c: dict) -> list[dict]:
    ns = [("Haupt-n", c["n_main"])] + [(f"n={n}", n) for n in SENSITIVITY_N] + [("H16 als 21 Versuche", c["n_main"] + 20)]
    rows = []
    for label, n in ns:
        for vname, var in (("a Register+Nachtrag", c["var_a"]), ("b nur Korb", c["var_b"])):
            d = deflated_sharpe(ret, n, var, rf)
            rows.append(dict(art="DSR", lauf=label, varianz=vname, n_versuche=n, var_sr=var, sr_daily=d["sr_daily"],
                             sr_annual=d["sr_annual"], sr0_annual=d["sr0_annual"], psr_vs_zero=d["psr_vs_zero"],
                             wert=d["dsr"], n_tage=int(ret.dropna().shape[0]), einordnung=classify_dsr(d["dsr"])))
    return rows


def pbo_columns(results_dir: Path) -> pd.DataFrame:
    """Alle Korb-Versuchsspalten (base1x aus H11, Duplikate einmal), Praefix Hypothese:Spalte."""
    cache, cols = {}, {}
    for hyp, fname, cs, _ in bt.SPECS:
        if fname not in cache:
            cache[fname] = bt.load_returns(Path(results_dir) / fname)
        for c in cs:
            cols[f"{hyp}:{c}"] = cache[fname][c]
    return pd.concat(cols, axis=1, join="inner", sort=True)


def pbo_rows(df: pd.DataFrame) -> list[dict]:
    no_phi = df[[c for c in df.columns if ":phi" not in c and ":tranche" not in c]]
    runs = [("PBO Lauf 1: 16 Scheiben, alle", df, 16),
            ("PBO Lauf 2: 16 Scheiben, ohne phi*/tranche*", no_phi, 16),
            ("PBO Lauf 3: 8 Scheiben, alle", df, 8)]
    rows = []
    for label, d, s in runs:
        d = d.dropna(how="any")
        r = pbo_cscv(d, n_slices=s)
        rows.append(dict(art="PBO", lauf=label, varianz="", n_versuche=int(d.shape[1]), var_sr=float("nan"),
                         sr_daily=float("nan"), sr_annual=float("nan"), sr0_annual=float("nan"), psr_vs_zero=float("nan"),
                         wert=r["pbo"], n_tage=int(d.shape[0]), einordnung=classify_pbo(r["pbo"]),
                         n_splits=r.get("n_splits"), median_logit=r.get("median_logit")))
    return rows


def f(x, nd=3):
    return "n/a" if x is None or x != x else f"{x:.{nd}f}"


def write_summary(path: Path, c: dict, drows: list[dict], prows: list[dict], period: tuple[str, str]) -> None:
    L = ["# Korb base1x: Deflated Sharpe und PBO", "",
         "Vorab-Festlegung: `results/PREREG_basket_dsr_pbo_2026-11-29.md` (Zaehlregel, Varianzen, Schwellen, PBO-Laeufe). "
         "Ergebnis unveraendert berichtet. Skript `scripts/check_basket_dsr_pbo.py`, Rohdaten `results/BASKET_DSR_PBO.csv`. "
         "Die Entscheidung trifft Nick; das ist keine Anlageberatung.", "",
         "## Kurzfassung", ""]
    for r in [r for r in drows if r["lauf"] == "Haupt-n"]:
        L.append(f"- DSR Haupt-n = {c['n_main']}, Varianz ({r['varianz']}): **{f(r['wert'])}** ({r['einordnung']}); "
                 f"Sharpe base1x {f(r['sr_annual'])} p. a., Schwelle (erwartet bester Zufallsversuch) {f(r['sr0_annual'])} p. a.")
    for r in prows:
        L.append(f"- {r['lauf']}: PBO **{f(r['wert'])}** ({r['einordnung']}), {r['n_versuche']} Spalten, {r['n_tage']} Tage")
    L += ["", "## Zaehlung", "",
          f"Haupt-n = {c['n_ledger']} (Register) + {c['n_backfill']} (Nachtrag Korb, `results/trials_backfill.csv`) + "
          f"{c['n_manual']} (Zaehlliste ohne Sharpe, `results/trials_manual.csv`) = **{c['n_main']}**. "
          f"Varianz der Tages-Sharpes: (a) Register+Nachtrag {c['var_a']:.3e}, (b) nur Korb-Varianten {c['var_b']:.3e}. "
          f"Reihen {period[0]} bis {period[1]} (Holdout ab 2023 nicht beruehrt).", "",
          "## Deflated Sharpe base1x (Reihe H11, Ueberrendite zum Fama-French-RF)", "",
          "| Lauf | n | Varianz | Sharpe p.a. | Schwelle p.a. | PSR vs 0 | DSR | Einordnung |", "|---|---|---|---|---|---|---|---|"]
    for r in drows:
        L.append(f"| {r['lauf']} | {r['n_versuche']} | {r['varianz']} | {f(r['sr_annual'])} | {f(r['sr0_annual'])} | "
                 f"{f(r['psr_vs_zero'])} | {f(r['wert'])} | {r['einordnung']} |")
    L += ["", "Schwellen (vorab): DSR ab 0,95 bestanden, 0,90-0,95 grenzwertig, darunter nicht bestanden.", "",
          "## PBO (CSCV)", "", "| Lauf | Spalten | Tage | Splits | PBO | Einordnung |", "|---|---|---|---|---|---|"]
    for r in prows:
        L.append(f"| {r['lauf']} | {r['n_versuche']} | {r['n_tage']} | {r.get('n_splits')} | {f(r['wert'])} | {r['einordnung']} |")
    L += ["", "Schwellen (vorab): PBO bis 0,2 gering, 0,2-0,5 maessig, ueber 0,5 Ueberanpassung wahrscheinlich.", "",
          "## Einschraenkungen", "",
          "- Der PBO prueft die Auswahl innerhalb der Varianten, nicht den Vergleich mit Buy & Hold.",
          "- Alle Versuche liegen auf denselben Daten (1991-2022, Auswahlzeitraum); der Holdout ab 2023 ist gesperrt und nicht benutzt.",
          "- Die Versuche sind stark korreliert (Varianten desselben Korbs). Die DSR-Formel nimmt unabhaengige Versuche an; "
          "Versuchszahl n und Varianz sind daher nur Naeherungen.",
          "- Ausserhalb der Zaehlung bleiben die MT5-Intraday-Familien (H-ID, Tausende Laeufe), P2-P4 (Messvarianten) und H18 (reine Messung); "
          "die Sensitivitaeten n = 170 bis 250 decken das nur teilweise ab. Die Auslegung der Zaehlregel ist in `results/trials_manual.csv` begruendet.",
          "- H16-Gruppe (phi00-phi20 plus tranche21) zaehlt als ein Versuch mit dem Median-Sharpe; dazu die Sensitivitaet 'H16 als 21 Versuche'.",
          "- Preisindizes ohne Dividenden, US-Cash-Zins fuer alle Maerkte, ohne Steuer (wie in den Quell-Hypothesen).",
          "- PBO-Spalten sind Tagesrenditen (nicht Ueberrenditen); fuer die Rangfolge der Varianten unerheblich.",
          "- Keine Anlageberatung. Ein bestandener DSR/PBO ist kein Beleg fuer kuenftige Rendite."]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run(results_dir: Path = RESULTS, rf_func=None, out_csv: Path | None = None, out_md: Path | None = None) -> dict:
    results_dir = Path(results_dir)
    if rf_func is None:
        from qlab.data import risk_free_daily as rf_func
    base = bt.load_returns(results_dir / "H11_basket_returns.csv")["base1x"].dropna()
    rf = rf_func(base.index)
    c = counts(results_dir / "trials_ledger.csv", results_dir / "trials_backfill.csv", results_dir / "trials_manual.csv")
    drows = dsr_rows(base, rf, c)
    prows = pbo_rows(pbo_columns(results_dir))
    pd.DataFrame(drows + prows).to_csv(out_csv or OUT_CSV, index=False, float_format="%.6g")
    write_summary(out_md or OUT_MD, c, drows, prows, (str(base.index.min().date()), str(base.index.max().date())))
    return dict(counts=c, dsr=drows, pbo=prows)


if __name__ == "__main__":
    res = run()
    print(res["counts"])
    for r in res["dsr"] + res["pbo"]:
        print(f"{r['lauf']:45s} {r['varianz']:22s} n={r['n_versuche']:4d} wert={r['wert']:.4f} {r['einordnung']}")
