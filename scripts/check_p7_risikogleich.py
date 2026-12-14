"""P7 (beschreibend, mit Gegenfall): Korb B_base1x gegen Marktindizes bei gleichem historischem MaxDD.

Festlegung: results/PREREG_p7_risikogleich_2026-12-12.md und docs/HYPOTHESEN.md, Abschnitt P7 (vor dem Lauf).
Skalierung mit Cash zu US-RF: r_w = w*r + (1-w)*rf, taeglich gleicher Anteil.
Fuer jeden Korb-Anteil f wird der Benchmark-Anteil w per Bisektion so gesucht, dass beide denselben MaxDD haben.
Daten nur bis 2022-12-30 (Holdout bleibt zu).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np
import pandas as pd

from qlab import metrics

END = pd.Timestamp("2022-12-30")
START = pd.Timestamp("1991-02-28")
RES = ROOT / "results"
IN_RET = RES / "P2_basket_returns.csv"
OUT_CSV = RES / "P7_risikogleich.csv"
OUT_MD = RES / "SUMMARY_p7_risikogleich.md"

F_GRID = (1.0, 0.7, 0.5)
TOL = 1e-6
BENCH = ("S&P 500 Preis", "MSCI World Preis", "US-Markt mit Dividenden")
HAUPT = "US-Markt mit Dividenden"
PERIODS = (("1991-2022", None, None), ("1991-2006", "1991-01-01", "2006-12-31"), ("2007-2022", "2007-01-01", "2022-12-31"))


def mix(r: np.ndarray, rf: np.ndarray, w: float) -> np.ndarray:
    """Taeglich gleicher Anteil w im Risiko, Rest Cash zu rf."""
    return w * np.asarray(r, float) + (1.0 - w) * np.asarray(rf, float)


def max_dd(ret: np.ndarray) -> float:
    """MaxDD (negativ), gleiche Definition wie qlab.metrics.drawdown: nav / Maximum - 1 ohne Anfangswert."""
    nav = np.cumprod(1.0 + np.asarray(ret, float))
    return float((nav / np.maximum.accumulate(nav) - 1.0).min())


def match_w(r: np.ndarray, rf: np.ndarray, target_dd: float, tol: float = TOL) -> tuple[float, bool]:
    """Anteil w in [0, 1] mit max_dd(mix(r, rf, w)) == target_dd (beide negativ).

    Rueckgabe (w, gedeckelt). gedeckelt = True, wenn der Benchmark bei w = 1 schon flacher ist als das Ziel.
    Bisektion setzt voraus, dass |MaxDD| in w steigt; das prueft check_monoton.
    """
    if max_dd(mix(r, rf, 1.0)) >= target_dd:
        return 1.0, True
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if max_dd(mix(r, rf, mid)) > target_dd:  # noch zu flach -> mehr Risiko
            lo = mid
        else:
            hi = mid
        if hi - lo < tol * 1e-3:
            break
    w = 0.5 * (lo + hi)
    if abs(max_dd(mix(r, rf, w)) - target_dd) > tol:
        raise ValueError("Bisektion hat den Ziel-MaxDD nicht getroffen")
    return w, False


def check_monoton(r: np.ndarray, rf: np.ndarray, n: int = 101) -> bool:
    """True, wenn MaxDD auf einem Raster von w in [0, 1] nicht flacher wird (Voraussetzung der Bisektion)."""
    dds = [max_dd(mix(r, rf, w)) for w in np.linspace(0.0, 1.0, n)]
    return bool(np.all(np.diff(dds) <= 1e-12))


def returns_on(level: pd.Series, common: pd.DatetimeIndex) -> pd.Series:
    """Renditen einer Niveau-Reihe auf den gemeinsamen Tagen; mehrtaegige Luecken werden aufgezinst (wie P3)."""
    s = level.reindex(common)
    if s.isna().any():
        raise ValueError("Niveau-Reihe hat auf gemeinsamen Tagen Luecken")
    return s.pct_change().dropna()


def kennzahlen(ret: pd.Series, rf: pd.Series) -> dict:
    d = metrics.summarize(ret, rf)
    return {"cagr": d["cagr"], "sharpe": d["sharpe"], "max_dd": d["max_dd"], "calmar": d["calmar"]}


def lade_reihen() -> tuple[pd.DataFrame, pd.Series]:
    """Gemeinsame Tagesrenditen (Spalten Korb + BENCH) und RF auf denselben Tagen, START bis END."""
    from qlab.data import french, load_ticker, risk_free_daily
    from strategies.trend_ma12_us_equity_cash import _load_gspc_long
    from check_p3_benchmarks import MSCI_TICKER

    korb = pd.read_csv(IN_RET, index_col="date", parse_dates=True)["B_base1x"].dropna().loc[:END]
    levels = {
        "Korb": (1.0 + korb).cumprod(),
        BENCH[0]: _load_gspc_long().astype(float).dropna().loc[:END],
        BENCH[1]: load_ticker(MSCI_TICKER, start="1969-01-01")["Close"].astype(float).dropna().loc[:END],
    }
    ff = french("F-F_Research_Data_Factors", daily=True)
    levels[BENCH[2]] = (1.0 + (ff["Mkt-RF"] + ff["RF"]).loc[:END]).cumprod()
    common = None
    for lv in levels.values():
        common = lv.index if common is None else common.intersection(lv.index)
    common = common[(common >= max(START, levels["Korb"].index[0])) & (common <= END)]
    R = pd.DataFrame({k: returns_on(lv, common) for k, lv in levels.items()})
    pruefe_fenster(R.index)
    rf = risk_free_daily(R.index)
    return R, rf


def pruefe_fenster(idx: pd.DatetimeIndex) -> None:
    """Holdout-Waechter: kein Tag nach END, keiner vor START."""
    if len(idx) == 0 or idx[-1] > END or idx[0] < START:
        raise AssertionError("Zeitfenster verletzt (Holdout ab 2023 gesperrt)")


def rechne(R: pd.DataFrame, rf: pd.Series) -> pd.DataFrame:
    rows = []
    for pname, a, b in PERIODS:
        sub = R.loc[a:b] if a else R
        rfs = rf.reindex(sub.index).fillna(0.0)
        rfv = rfs.to_numpy()
        for f in F_GRID:
            korb_f = pd.Series(mix(sub["Korb"].to_numpy(), rfv, f), index=sub.index)
            kk = kennzahlen(korb_f, rfs)
            for bname in BENCH:
                rb = sub[bname].to_numpy()
                mono = check_monoton(rb, rfv)
                w, capped = match_w(rb, rfv, kk["max_dd"])
                bk = kennzahlen(pd.Series(mix(rb, rfv, w), index=sub.index), rfs)
                rows.append({
                    "zeitraum": pname, "f": f, "vergleich": bname, "w": w, "gedeckelt": capped, "monoton": mono,
                    "maxdd_korb": kk["max_dd"], "maxdd_vergleich": bk["max_dd"],
                    "cagr_korb": kk["cagr"], "cagr_vergleich": bk["cagr"], "d_cagr": kk["cagr"] - bk["cagr"],
                    "sharpe_korb": kk["sharpe"], "sharpe_vergleich": bk["sharpe"],
                    "calmar_korb": kk["calmar"], "calmar_vergleich": bk["calmar"],
                    "start": sub.index[0].date().isoformat(), "ende": sub.index[-1].date().isoformat(),
                    "n_tage": int(len(sub)),
                })
    return pd.DataFrame(rows)


def gegenfall(df: pd.DataFrame) -> tuple[float, str]:
    """Hauptsicht laut Festlegung: US-Markt mit Dividenden, f = 1,0, voller Zeitraum."""
    z = df[(df["zeitraum"] == "1991-2022") & (df["f"] == 1.0) & (df["vergleich"] == HAUPT)]
    if len(z) != 1:
        raise ValueError("Hauptsicht nicht eindeutig")
    d = float(z["d_cagr"].iloc[0])
    return d, ("beschreibend vorn (kein Beleg)" if d > 0 else "Erfolgsfall 2 nach Risiko NICHT belegt")


def _p(v: float) -> str:
    return f"{v * 100:.2f} %".replace(".", ",")


def _pp(v: float) -> str:
    return f"{v * 100:+.2f} Pp".replace(".", ",")


def _z(v: float) -> str:
    return f"{v:.2f}".replace(".", ",")


def schreibe_summary(df: pd.DataFrame) -> str:
    d, urteil = gegenfall(df)
    full = df[df["zeitraum"] == "1991-2022"].iloc[0]
    lines = [
        "# P7: Korb gegen Markt bei gleichem Drawdown (Ergebnis)", "",
        f"Festlegung: `results/PREREG_p7_risikogleich_2026-12-12.md`. Zeitraum {full['start']} bis {full['ende']} "
        f"({int(full['n_tage'])} gemeinsame Handelstage). Cash zu US-RF.", "",
        f"**Hauptsicht** (US-Markt mit Dividenden, f = 1,0): CAGR-Differenz {_pp(d)} pro Jahr, Urteil: **{urteil}**.", "",
        "| Zeitraum | f | Vergleich | w | MaxDD | CAGR Korb | CAGR Vergl. | Diff. | Sharpe Korb | Sharpe Vergl. "
        "| Calmar Korb | Calmar Vergl. |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for _, r in df.iterrows():
        w = f"{r['w']:.3f}".replace(".", ",") + (" (Deckel)" if r["gedeckelt"] else "")
        lines.append(f"| {r['zeitraum']} | {_z(r['f'])[:3]} | {r['vergleich']} | {w} | {_p(r['maxdd_korb'])} | "
                     f"{_p(r['cagr_korb'])} | {_p(r['cagr_vergleich'])} | {_pp(r['d_cagr'])} | "
                     f"{_z(r['sharpe_korb'])} | {_z(r['sharpe_vergleich'])} | "
                     f"{_z(r['calmar_korb'])} | {_z(r['calmar_vergleich'])} |")
    if not df["monoton"].all():
        lines += ["", "Achtung: MaxDD war nicht in allen Zellen monoton in w (Bisektion dort nur näherungsweise)."]
    lines += ["", "Grenzen: Der MaxDD ist je ein Einzelereignis. Beim Korb liegt er im Gesamtzeitraum 2018–2020 "
              "(Corona), bei den Vergleichen 2008; deren Anteil w wird also von 2008 bestimmt, das begünstigt "
              "den Trendfilter. Die 27 Zellen hängen an denselben Daten und sind keine unabhängigen Bestätigungen. "
              "In-Sample (base1x auf diesen Daten gewählt). Korb-Märkte großteils ohne Dividenden. "
              "Cash-Mischung der Vergleiche kostenfrei. Keine Steuer, keine CFD-Kosten (siehe H18). "
              "Sharpe ist nur die zweite Sicht."]
    return "\n".join(lines) + "\n"


def main() -> None:
    R, rf = lade_reihen()
    print(f"Gemeinsam: {R.index[0].date()} bis {R.index[-1].date()}, {len(R)} Tage")
    df = rechne(R, rf)
    df.to_csv(OUT_CSV, index=False)
    OUT_MD.write_text(schreibe_summary(df), encoding="utf-8")
    d, urteil = gegenfall(df)
    print(df[["zeitraum", "f", "vergleich", "w", "maxdd_korb", "cagr_korb", "cagr_vergleich", "d_cagr",
              "sharpe_korb", "sharpe_vergleich"]].round(4).to_string(index=False))
    print(f"\nHauptsicht: {d * 100:.2f} Pp -> {urteil}")


if __name__ == "__main__":
    main()
