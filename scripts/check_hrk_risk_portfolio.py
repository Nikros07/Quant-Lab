"""H-RK: Risikosteuerung des MA12-Korbs (Kelly, CVaR, Cluster, DD-Bremse) gegen Gewicht 0,7.

Umsetzung genau nach results/PREREG_hrk_risk_portfolio_2026-11-30.md. Alle Varianten werden berichtet, keine Auswahl.
Holdout ab 2023-01-01 bleibt zu. Erzeugt results/HRK_risk_portfolio.csv, results/HRK_basket_returns.csv und
results/SUMMARY_hrk_risk_portfolio.md. Mit --register werden die 5 Varianten unter H-RK ins Versuchs-Register
eingetragen. --quick: 200 Pfade, 20 Zufallsportfolios, schreibt nichts.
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
from qlab import risk_portfolio as rp
from qlab import trials

OUT_DIR = ROOT / "results"
OUT_CSV = OUT_DIR / "HRK_risk_portfolio.csv"
OUT_RET = OUT_DIR / "HRK_basket_returns.csv"
OUT_MD = OUT_DIR / "SUMMARY_hrk_risk_portfolio.md"
H12_RET = OUT_DIR / "H12_basket_returns.csv"

HOLDOUT = pd.Timestamp("2023-01-01")
HALF_SPLIT = pd.Timestamp("2007-01-01")
ZIEL_EXPO = 0.70
L_BLOCK = 63
HORIZONT = 2520
N_PFADE = 2000
SEED = 77
N_ZUFALL = 200
GRENZE = 25.0

VARIANTEN = {
    "rk_kelly": rp.RiskConfig(kelly=True),
    "rk_cvar": rp.RiskConfig(cvar=True),
    "rk_cluster": rp.RiskConfig(cluster=True),
    "rk_dd": rp.RiskConfig(dd=True),
    "rk_alle": rp.RiskConfig(kelly=True, cvar=True, cluster=True, dd=True),
}


def lade_sleeves():
    """17 Sleeves base1x (H12) und Marktrenditen auf dem Korbkalender, bis 2022. Bricht bei Daten ab 2023 ab."""
    import check_h12_robust_basket as h12
    import check_trend_portfolio as tp
    import check_trend_vt_basket as vt
    from qlab.data import risk_free_daily

    S, M = {}, {}
    for t in vt.MARKETS:
        try:
            c = vt.load_market(t)
        except Exception as exc:  # wie H12: Markt ohne Daten wird gemeldet und übersprungen
            print(f"[{t}] uebersprungen: {exc}")
            continue
        s = h12.sleeve2(c, risk_free_daily(c.index), lengths=(12,), target=None)
        S[t] = s["ret"]
        M[t] = c.pct_change(fill_method=None).loc[s.index[0]:]
    S, M = pd.DataFrame(S), pd.DataFrame(M)
    base, _ = tp.basket(S, vt.MIN_MARKETS)
    idx = base.index
    if (idx >= HOLDOUT).any():
        raise SystemExit("ABBRUCH: Daten ab 2023-01-01 (Holdout gesperrt).")
    S, M = S.reindex(idx), M.reindex(idx).reindex(columns=S.columns)
    M = M.where(S.notna())
    rf = risk_free_daily(idx)
    return S, M, rf, base


def kennzahlen(ret: pd.Series) -> dict:
    """Wie H22: CAGR, Sharpe (ohne RF-Abzug), historischer MaxDD, Ulcer, alles in % bzw. Zahl."""
    nav = (1 + ret).cumprod()
    jahre = (ret.index[-1] - ret.index[0]).days / 365.25
    sd = ret.std()
    dd = nav / nav.cummax() - 1
    return {"cagr": (nav.iloc[-1] ** (1 / jahre) - 1) * 100, "sharpe": ret.mean() / sd * np.sqrt(252) if sd > 0 else np.nan,
            "maxdd_hist": -dd.min() * 100, "ulcer": float(np.sqrt((dd ** 2).mean()) * 100)}


def boot_p95(pre: dict, mask: np.ndarray, n_pfade: int) -> dict:
    """p95 des MaxDD (%) je Variante: stationärer Bootstrap der Reihe vor der DD-Bremse, Bremse je Pfad neu, gepaart."""
    out = {}
    n_src = int(mask.sum())
    rng = np.random.default_rng([SEED, n_src])
    IDX = np.stack([stationary_indices(n_src, HORIZONT, L_BLOCK, rng) for _ in range(n_pfade)], axis=1)
    for name, (r_pre, gross, cfg) in pre.items():
        R = r_pre[mask][IDX]
        if cfg is not None and cfg.dd:
            G = gross[mask][IDX]
            R, _ = rp.apply_dd_layer(R, G, levels=cfg.dd_levels, floor=cfg.dd_floor, lag=cfg.lag, cost_bp=cfg.cost_bp)
        nav = np.cumprod(1 + R, axis=0)
        mdd = (nav / np.maximum.accumulate(nav, axis=0) - 1).min(axis=0)
        out[name] = float(np.percentile(-mdd * 100, 95))
    return out


def zufall(S, M, rf, n: int, seed: int = SEED) -> list:
    """Zufalls-Konkurrent: je Monat Dirichlet(1)-Gewichte über die gültigen Sleeves, Summe 0,70."""
    cfg = rp.RiskConfig()
    base_prep = rp.prepare(S, M, rf, cfg)
    reihen = []
    for k in range(n):
        rng = np.random.default_rng([seed, 999, k])
        kel = [rng.dirichlet(np.ones(len(V))) * len(V) if len(V) else np.array([]) for V in base_prep.valid]
        prep = rp.Prepared(base_prep.rows, base_prep.valid, kel, base_prep.labels)
        reihen.append(rp.run(S, M, rf, cfg, ZIEL_EXPO, prep)["ret"])
    return reihen


def cluster_bild(S, M, rf, datum: str) -> str:
    cfg = VARIANTEN["rk_cluster"]
    prep = rp.prepare(S, M, rf, cfg)
    i = int(np.searchsorted(S.index[prep.rows], pd.Timestamp(datum), side="right")) - 1
    V, lab = prep.valid[i], prep.labels[i]
    gruppen = {}
    for j, l in zip(V, lab):
        gruppen.setdefault(int(l), []).append(S.columns[j])
    return f"{S.index[prep.rows[i]].date()}: " + " | ".join(", ".join(g) for g in gruppen.values())


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    quick = "--quick" in argv
    n_pfade = 200 if quick else N_PFADE
    n_zufall = 20 if quick else N_ZUFALL

    S, M, rf, base = lade_sleeves()
    idx = S.index
    h1 = np.asarray(idx < HALF_SPLIT)
    h2 = ~h1
    print(f"Korb {idx[0].date()} bis {idx[-1].date()}, {len(idx)} Tage, {S.shape[1]} Sleeves")

    ret, pre, calib = {}, {}, {}
    # Referenzen im selben Rahmen: base1x (c=1, ohne Steuerung) und scale70 (c=0,7)
    for name, c in (("base1x", 1.0), ("scale70", ZIEL_EXPO)):
        r = rp.run(S, M, rf, rp.RiskConfig(), c)
        ret[name], pre[name], calib[name] = r["ret"], (r["ret_pre"].to_numpy(), r["gross_pre"].to_numpy(), None), (c, r["exposure"][h1].mean())
    for name, cfg in VARIANTEN.items():
        c, got = rp.calibrate(S, M, rf, cfg, h1, ZIEL_EXPO)
        r = rp.run(S, M, rf, cfg, c)
        ret[name], pre[name], calib[name] = r["ret"], (r["ret_pre"].to_numpy(), r["gross_pre"].to_numpy(), cfg), (c, got)
        print(f"{name}: c = {c:.4f}, Investitionsgrad H1 {got:.4f}, H2 {r['exposure'][h2].mean():.4f}")
    R = pd.DataFrame(ret)

    # Gegenprobe Rahmen: base1x == H12-Datei, scale70 ~ H22 mit_gewicht(base, 0,7)
    h12 = pd.read_csv(H12_RET, parse_dates=["date"]).set_index("date")["base1x"]
    abw = float((R["base1x"] - h12.reindex(idx)).abs().max())
    print(f"Gegenprobe base1x vs H12-Datei: max |Abweichung| {abw:.2e}")

    p95_h2 = boot_p95(pre, h2, n_pfade)
    p95_voll = boot_p95(pre, np.ones(len(idx), bool), n_pfade)
    Z = zufall(S, M, rf, n_zufall)
    z_sh = np.array([kennzahlen(z[h2])["sharpe"] for z in Z])
    z95 = float(np.percentile(z_sh, 95))

    rows = []
    for name in R.columns:
        kv, k1, k2 = kennzahlen(R[name]), kennzahlen(R[name][h1]), kennzahlen(R[name][h2])
        rows.append({"variante": name, "c": calib[name][0], "expo_h1": calib[name][1],
                     "expo_h2": float(rp.run(S, M, rf, VARIANTEN.get(name, rp.RiskConfig()), calib[name][0])["exposure"][h2].mean()),
                     **{f"{k}_voll": v for k, v in kv.items()}, **{f"{k}_h1": v for k, v in k1.items()},
                     **{f"{k}_h2": v for k, v in k2.items()},
                     "p95_h2": p95_h2[name], "p95_voll": p95_voll[name]})
    T = pd.DataFrame(rows).set_index("variante")
    ref = T.loc["scale70"]
    for v in VARIANTEN:
        t = T.loc[v]
        T.loc[v, "a"] = t.p95_h2 <= ref.p95_h2 - 1.0
        T.loc[v, "b"] = t.cagr_h2 >= ref.cagr_h2 - 0.3
        T.loc[v, "c_"] = t.sharpe_h2 >= ref.sharpe_h2
        T.loc[v, "d"] = t.p95_voll < GRENZE
        T.loc[v, "e"] = t.sharpe_h2 > z95
        T.loc[v, "alle"] = bool(T.loc[v, ["a", "b", "c_", "d", "e"]].all())

    ja = lambda x: "–" if pd.isna(x) else ("ja" if bool(x) else "nein")
    z = ["| Variante | c | Invest. H1 / H2 | CAGR H2 % | Sharpe H2 | MaxDD H2 hist. % | p95 MaxDD H2 | CAGR gesamt % | "
         "Sharpe gesamt | p95 MaxDD gesamt | (a) | (b) | (c) | (d) | (e) | alle |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for v, t in T.iterrows():
        z.append(f"| {v} | {t.c:.3f} | {t.expo_h1:.2f} / {t.expo_h2:.2f} | {t.cagr_h2:.2f} | {t.sharpe_h2:.2f} | "
                 f"{t.maxdd_hist_h2:.1f} | {t.p95_h2:.1f} | {t.cagr_voll:.2f} | {t.sharpe_voll:.2f} | {t.p95_voll:.1f} | "
                 f"{ja(t.get('a'))} | {ja(t.get('b'))} | {ja(t.get('c_'))} | {ja(t.get('d'))} | {ja(t.get('e'))} | {ja(t.get('alle'))} |")
    tab = "\n".join(z)
    gewinner = [v for v in VARIANTEN if bool(T.loc[v, "alle"])]
    print(tab)
    print(f"Zufall p95 Sharpe H2: {z95:.3f} (Median {np.median(z_sh):.3f}, n={len(z_sh)})")
    print("Gewinner:", gewinner or "keiner")
    if quick:
        return T

    T.to_csv(OUT_CSV)
    R.to_csv(OUT_RET, index_label="date", float_format="%.10f")
    md = [
        "# H-RK: Risikosteuerung des MA12-Korbs, Ergebnis\n",
        f"Vorab-Festlegung: `results/PREREG_hrk_risk_portfolio_2026-11-30.md`. Daten {idx[0].date()} bis {idx[-1].date()} "
        f"(Holdout zu), {S.shape[1]} Sleeves. Kalibrierung: mittlerer Investitionsgrad 0,70 auf 1991–2006, bewertet 2007–2022. "
        f"Bootstrap: stationär, L = {L_BLOCK}, {HORIZONT} Tage, {n_pfade} Pfade, Seed {SEED}, DD-Bremse je Pfad neu. "
        f"Kosten der Steuerung 5 bp je Seite, Cash 0, ohne Steuer.\n",
        tab, "",
        f"Zufalls-Konkurrent ({len(z_sh)} Dirichlet-Portfolios, Summe 0,70): Sharpe H2 Median {np.median(z_sh):.2f}, "
        f"95-%-Perzentil {z95:.2f}.",
        f"Gegenprobe Rahmen: `base1x` gleich H12-Datei bis {abw:.1e} je Tag.",
        f"Cluster (Beispiel): {cluster_bild(S, M, rf, '2006-12-31')}",
        f"Cluster (Beispiel): {cluster_bild(S, M, rf, '2022-12-31')}", "",
        f"**Ergebnis: {'bestanden: ' + ', '.join(gewinner) if gewinner else 'verworfen, keine Variante erfüllt alle Regeln. Gewicht 0,7 bleibt.'}**\n",
        "Regeln: (a) p95 MaxDD H2 ≥ 1 Pp unter scale70, (b) CAGR H2 ≥ scale70 − 0,3 Pp, (c) Sharpe H2 ≥ scale70, "
        "(d) p95 MaxDD gesamt < 25 %, (e) Sharpe H2 über 95-%-Perzentil Zufall.",
    ]
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"geschrieben: {OUT_MD}")
    if "--register" in argv:
        n = 0
        for v in VARIANTEN:
            r = R[v]
            n += trials.record_trial("H-RK", "risk_portfolio_ma12", v, float(r.mean() / r.std()), len(r),
                                     "check_hrk_risk_portfolio 2026-11-30")
        print("Register: neu eingetragen:", n)
    return T


if __name__ == "__main__":
    main()
