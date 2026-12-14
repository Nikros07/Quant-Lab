"""H22: Haelt eine Variante die 20-%-Drawdown-Grenze (p95 des Bootstrap-MaxDD)?

Umsetzung genau nach results/PREREG_h22_dd20_2026-11-30.md. Alle Varianten werden berichtet, keine Auswahl.
Holdout ab 2023-01-01 bleibt zu. Erzeugt results/H22_dd20.csv und results/SUMMARY_h22_dd20.md,
traegt die 7 neuen Varianten ins Versuchs-Register ein (nur mit --register).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import numpy as np
import pandas as pd

from check_p5_dd_perzentile import stationary_indices
from qlab import trials

OUT_DIR = ROOT / "results"
IN_RET = OUT_DIR / "H12_basket_returns.csv"
OUT_CSV = OUT_DIR / "H22_dd20.csv"
OUT_MD = OUT_DIR / "SUMMARY_h22_dd20.md"

HOLDOUT = pd.Timestamp("2023-01-01")
HALF_SPLIT = pd.Timestamp("2007-01-01")
BLOCKLAENGEN = (21, 63)
N_PFADE = 10_000
SEED = 50
HORIZONT_10J = 2520
GRENZE = 20.0
KOSTEN_BP = 5.0
HALBWERTSZEIT = 20
BEKANNT = ["base1x", "vt15_cap10", "vt20_cap10", "vt25_cap10", "ens3", "ens3_vt20"]
NEU = ["scale80", "scale70", "scale60", "bvt6", "bvt8", "bvt10", "ens3_bvt8"]
SPALTEN = ["variante", "bereich", "blocklaenge", "horizont_tage", "n_pfade", "seed", "p50", "p95", "p99"]


def lade(path: Path = IN_RET) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"]).set_index("date")
    if (df.index >= HOLDOUT).any():
        raise SystemExit("ABBRUCH: Datei enthaelt Daten ab 2023-01-01 (Holdout gesperrt).")
    return df


def vol_gewicht(ret: pd.Series, ziel: float) -> pd.Series:
    """Gewicht_t = min(1, ziel / sigma_t), sigma_t = EWMA-Vol (HWZ 20 Tage, x sqrt(252)) der Renditen bis t-1.
    Aufwaermphase (weniger als 20 Werte): Gewicht 1,0."""
    sig = ret.ewm(halflife=HALBWERTSZEIT, min_periods=HALBWERTSZEIT).std().shift(1) * np.sqrt(252)
    w = (ziel / sig).clip(upper=1.0)
    return w.fillna(1.0)


def mit_gewicht(ret: pd.Series, w: pd.Series, kosten_bp: float = KOSTEN_BP) -> pd.Series:
    """Rendite = w * r - Kosten auf |Delta w| (Rest Cash, Rendite 0). Startgewicht = erstes Gewicht (kein Kauf-Kostenblock)."""
    dw = w.diff().abs().fillna(0.0)
    return w * ret - dw * kosten_bp / 1e4


def baue_varianten(df: pd.DataFrame) -> pd.DataFrame:
    base = df["base1x"]
    out = pd.DataFrame(index=df.index)
    for c in BEKANNT:
        out[c] = df[c]
    for k in (80, 70, 60):
        out[f"scale{k}"] = mit_gewicht(base, pd.Series(k / 100.0, index=df.index))
    for z in (6, 8, 10):
        out[f"bvt{z}"] = mit_gewicht(base, vol_gewicht(base, z / 100.0))
    e = df["ens3"]
    out["ens3_bvt8"] = mit_gewicht(e, vol_gewicht(e, 0.08))
    return out


def max_drawdown_matrix(R: np.ndarray) -> np.ndarray:
    nav = np.cumprod(1.0 + R, axis=0)
    dd = nav / np.maximum.accumulate(nav, axis=0) - 1.0
    return dd.min(axis=0)


def bootstrap(R: np.ndarray, L: int, horizont: int, n_pfade: int = N_PFADE, seed: int = SEED) -> np.ndarray:
    """MaxDD (negativ), Form (n_pfade, n_varianten); gleicher Indexvektor fuer alle Varianten (gepaart)."""
    n = R.shape[0]
    out = np.empty((n_pfade, R.shape[1]))
    for b in range(n_pfade):
        rng = np.random.default_rng([seed, L, b])
        idx = stationary_indices(n, horizont, L, rng)
        out[b] = max_drawdown_matrix(R[idx])
    return out


def kennzahlen(ret: pd.Series) -> dict:
    nav = (1 + ret).cumprod()
    jahre = (ret.index[-1] - ret.index[0]).days / 365.25
    cagr = nav.iloc[-1] ** (1 / jahre) - 1
    sd = ret.std()
    sharpe = ret.mean() / sd * np.sqrt(252) if sd > 0 else float("nan")
    dd = nav / nav.cummax() - 1
    return {"cagr": cagr * 100, "sharpe": sharpe, "maxdd_hist": -dd.min() * 100,
            "ulcer": float(np.sqrt((dd ** 2).mean()) * 100)}


def rechne(V: pd.DataFrame, n_pfade: int = N_PFADE) -> pd.DataFrame:
    namen = list(V.columns)
    bereiche = {"voll": V, "h1_1991_2006": V[V.index < HALF_SPLIT], "h2_2007_2022": V[V.index >= HALF_SPLIT]}
    rows = []
    for bereich, X in bereiche.items():
        R = X.to_numpy(float)
        if (R <= -1).any():
            raise SystemExit("ABBRUCH: Rendite <= -100 % gefunden.")
        horizonte = (len(X), HORIZONT_10J) if bereich == "voll" else (HORIZONT_10J,)
        for L in BLOCKLAENGEN:
            for hz in horizonte:
                mdd = bootstrap(R, L, hz, n_pfade)
                S = -mdd * 100.0
                for j, n in enumerate(namen):
                    p50, p95, p99 = np.percentile(S[:, j], [50, 95, 99])
                    rows.append({"variante": n, "bereich": bereich, "blocklaenge": L, "horizont_tage": hz,
                                 "n_pfade": n_pfade, "seed": SEED, "p50": p50, "p95": p95, "p99": p99})
    return pd.DataFrame(rows, columns=SPALTEN)


def urteile(res: pd.DataFrame, K: pd.DataFrame) -> pd.DataFrame:
    """Kriterien (a)-(d) je Variante nach Vorab-Festlegung."""
    rows = []
    base = K.loc["base1x"]
    for v in K.index:
        r = res[res["variante"] == v]
        voll = r[(r["bereich"] == "voll") & (r["horizont_tage"] > HORIZONT_10J)]
        a = bool((voll["p95"] < GRENZE).all()) and len(voll) == len(BLOCKLAENGEN)
        hh = r[r["bereich"].isin(["h1_1991_2006", "h2_2007_2022"])]
        b = bool((hh["p95"] < GRENZE).all()) and len(hh) == 2 * len(BLOCKLAENGEN)
        c = bool(K.loc[v, "cagr"] >= base["cagr"] - 2.0)
        d = bool(K.loc[v, "sharpe"] >= 0.9 * base["sharpe"])
        rows.append({"variante": v, "a_vollhorizont": a, "b_haelften": b, "c_cagr": c, "d_sharpe": d,
                     "alle": a and b and c and d,
                     "p95_voll_L21": float(voll[voll["blocklaenge"] == 21]["p95"].iloc[0]),
                     "p95_voll_L63": float(voll[voll["blocklaenge"] == 63]["p95"].iloc[0])})
    return pd.DataFrame(rows).set_index("variante")


def register(K: pd.DataFrame, V: pd.DataFrame) -> int:
    n = 0
    for v in NEU:
        if trials.record_trial("H22", "dd20_basket_overlay", v, float(V[v].mean() / V[v].std()), len(V),
                               "check_h22_dd20 2026-11-30"):
            n += 1
    return n


def md_tabelle(res: pd.DataFrame, K: pd.DataFrame, U: pd.DataFrame) -> str:
    z = ["| Variante | CAGR % | Sharpe | MaxDD hist. % | Ulcer % | p95 voll L21 | p95 voll L63 | p95 10J L63 | p95 H1 L63 | p95 H2 L63 | (a) | (b) | (c) | (d) | alle |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def g(v, ber, L, hz_voll):
        r = res[(res.variante == v) & (res.bereich == ber) & (res.blocklaenge == L)]
        r = r[r.horizont_tage > HORIZONT_10J] if hz_voll else r[r.horizont_tage == HORIZONT_10J]
        return r["p95"].iloc[0]

    ja = lambda x: "ja" if x else "nein"
    for v in K.index:
        k = K.loc[v]
        u = U.loc[v]
        z.append(f"| {v} | {k.cagr:.2f} | {k.sharpe:.2f} | {k.maxdd_hist:.2f} | {k.ulcer:.2f} | {g(v,'voll',21,True):.1f} | "
                 f"{g(v,'voll',63,True):.1f} | {g(v,'voll',63,False):.1f} | {g(v,'h1_1991_2006',63,False):.1f} | "
                 f"{g(v,'h2_2007_2022',63,False):.1f} | {ja(u.a_vollhorizont)} | {ja(u.b_haelften)} | {ja(u.c_cagr)} | "
                 f"{ja(u.d_sharpe)} | {ja(u.alle)} |")
    return "\n".join(z)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    n_pfade = N_PFADE
    if "--quick" in argv:
        n_pfade = 300
    df = lade()
    V = baue_varianten(df)
    K = pd.DataFrame({c: kennzahlen(V[c]) for c in V.columns}).T
    K.loc["bh"] = kennzahlen(df["bh"])
    res = rechne(V, n_pfade)
    U = urteile(res, K.drop(index="bh"))
    if "--quick" in argv:
        print(md_tabelle(res, K.drop(index="bh"), U))
        return
    res.to_csv(OUT_CSV, index=False)
    kopf = (f"# H22: 20-%-Drawdown-Grenze, Ergebnis\n\nVorab-Festlegung: `results/PREREG_h22_dd20_2026-11-30.md`. "
            f"Daten 1991-02-28 bis 2022-12-30 (Holdout zu), {n_pfade} Pfade je Zelle, Seed {SEED}. "
            f"Zusatzkosten Gewichtswechsel {KOSTEN_BP:.0f} bp je Seite, Cash-Rendite 0 (Annahmen).\n\n")
    ref = K.loc["bh"]
    tail = (f"\n\nReferenz Buy&Hold-Korb: CAGR {ref.cagr:.2f} %, Sharpe {ref.sharpe:.2f}, MaxDD hist. {ref.maxdd_hist:.2f} %.\n"
            f"Gewinner nach Kriterien (a)-(d): "
            f"{', '.join(U.index[U['alle']]) if U['alle'].any() else 'keiner'}.\n")
    OUT_MD.write_text(kopf + md_tabelle(res, K.drop(index="bh"), U) + tail, encoding="utf-8")
    print(OUT_MD.read_text(encoding="utf-8"))
    if "--register" in argv:
        print("Register: neu eingetragen:", register(K, V))


if __name__ == "__main__":
    main()
