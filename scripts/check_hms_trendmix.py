"""H-MS1/H-MS2: Multi-Symbol-Trend-Mix mit genetischer Optimierung im Walk-forward (docs/HYPOTHESEN.md, Block H-MS).

Vorab-Festlegung: results/PREREG_hms_2026-11-30.md. Holdout ab 2023-01-01 bleibt zu: alle Daten werden beim Laden
hart auf 2022-12-31 gekürzt.

Aufruf:  python scripts/check_hms_trendmix.py [ms1|ms2|beide]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import numpy as np
import pandas as pd

from qlab import montecarlo, stats
from qlab import trendmix as tm
from qlab.data import load_ticker, risk_free_daily
from qlab.genetic import decode, run_ga

END = pd.Timestamp("2022-12-31")  # Holdout-Grenze, nicht ändern
START = pd.Timestamp("1995-01-01")
DEV_START = pd.Timestamp("2000-01-01")
FOLDS = [("2000-01-01", "2010-12-31", "2011-01-01", "2014-12-31"),
         ("2000-01-01", "2014-12-31", "2015-01-01", "2018-12-31"),
         ("2000-01-01", "2018-12-31", "2019-01-01", "2022-12-31")]
SEED = 20261130
PRIOR_TRIALS = 144
EQ_DIV = 0.02
OUT = ROOT / "results"

CLASSES = {
    **{t: "equity" for t in ["^GSPC", "^NDX", "^DJI", "^GDAXI", "^FTSE", "^FCHI", "^N225", "^HSI", "^AXJO", "^STOXX50E"]},
    **{t: "bond" for t in ["IEF", "TLT"]},
    **{t: "fx" for t in ["EURUSD=X", "GBPUSD=X", "JPY=X", "AUDUSD=X", "CAD=X", "CHF=X", "NZDUSD=X"]},
    **{t: "commodity" for t in ["GLD", "SLV", "USO", "UNG", "DBA", "DBB", "DBC"]},
}


def load_universe():
    closes = {}
    for t in CLASSES:
        df = load_ticker(t, start="1995-01-01", max_age_days=30)
        closes[t] = df["Close"]
    close = pd.DataFrame(closes).sort_index()
    close = close.loc[START:END]
    assert close.index.max() <= END, "Holdout-Daten im Panel"
    # Vereinigung der Handelstage, nur Werktage; vorwärts füllen (Feiertag = Rendite 0), nie rückwärts
    close = close[close.index.day_of_week < 5].ffill()
    rf = risk_free_daily(close.index)
    raw = close.pct_change(fill_method=None)
    ex = pd.DataFrame(index=close.index, columns=close.columns, dtype=float)
    for t, c in CLASSES.items():
        if c == "equity":
            ex[t] = raw[t] + EQ_DIV / 252 - rf
        elif c == "fx":
            ex[t] = raw[t]
        else:
            ex[t] = raw[t] - rf
    return close, ex, rf


def sl(s: pd.Series, a, b) -> pd.Series:
    return s.loc[pd.Timestamp(a):pd.Timestamp(b)]


class Evaluator:
    def __init__(self, u: tm.Universe, costs: tm.Costs, long_only: bool, gross_cap: float | None):
        self.u, self.costs, self.long_only, self.gross_cap = u, costs, long_only, gross_cap
        self.cache: dict[tuple, pd.Series] = {}

    def series(self, p: tm.Params) -> pd.Series:
        k = p.key()
        if k not in self.cache:
            self.cache[k] = tm.run(self.u, p, self.costs, self.long_only, self.gross_cap)["excess"]
        return self.cache[k]

    def sharpe(self, p: tm.Params, a, b) -> float:
        return tm.sharpe_ann(sl(self.series(p), a, b))


def ga_fold(ev: Evaluator, a, b, fixed: dict, seed: int):
    rng = np.random.default_rng(seed + 7)

    def fitness(d: dict) -> float:
        p = tm.Params(**d)
        own = ev.sharpe(p, a, b)
        nb = [ev.sharpe(q, a, b) for q in tm.neighbours(p, rng, 2, fixed)]
        nb = [x for x in nb if np.isfinite(x)]
        return 0.5 * own + 0.5 * (np.mean(nb) if nb else own)

    res = run_ga(tm.GENES, fitness, pop=40, gens=25, seed=seed, fixed=fixed)
    return tm.Params(**decode(tm.GENES, res.best)), res


def bh_equal(u: tm.Universe, costs: tm.Costs) -> pd.Series:
    """Gleichgewichteter Buy&Hold-Korb aller gültigen Symbole (täglich gleichgewichtet, ohne Kosten)."""
    v = u.valid.astype(float)
    w = v / np.maximum(v.sum(axis=1, keepdims=True), 1)
    w = pd.DataFrame(w).shift(2).fillna(0.0).to_numpy()
    return pd.Series((w * u.x).sum(axis=1) - w.sum(axis=1) * costs.carry_pa / 252, index=u.index)


def ma12_basket(u: tm.Universe, costs: tm.Costs) -> pd.Series:
    """MA12-Filter je Symbol (Schluss >= Mittel der letzten 12 Monatsschlüsse, 21-Tage-Raster), gleichgewichtet."""
    n, k = u.close.shape
    W = np.full((n, k), np.nan)
    for t in range(252, n, 21):
        pts = u.close[t - 21 * np.arange(12)]
        ma = np.nanmean(pts, axis=0)
        ok = u.valid[t] & np.isfinite(ma) & np.isfinite(u.close[t])
        s = np.where(ok & (u.close[t] >= ma), 1.0, 0.0)
        W[t] = s / max(ok.sum(), 1)
    dec = pd.DataFrame(W).shift(2).ffill().fillna(0.0).to_numpy()
    prev = np.vstack([np.zeros((1, k)), dec[:-1]])
    cost = (np.abs(dec - prev) * costs.per_symbol(u.classes)).sum(axis=1) + dec.sum(axis=1) * costs.carry_pa / 252
    return pd.Series((dec * u.x).sum(axis=1) - cost, index=u.index)


def summarize(ex: pd.Series, rf: pd.Series, add_rf: bool) -> dict:
    ex = ex.dropna()
    ret = ex + (rf.reindex(ex.index).fillna(0.0) if add_rf else 0.0)
    nav = (1 + ret).cumprod()
    yrs = len(ret) / 252
    dd = float((nav / nav.cummax() - 1).min())
    return {"cagr": float(nav.iloc[-1] ** (1 / yrs) - 1), "vol": float(ret.std() * np.sqrt(252)),
            "sharpe": tm.sharpe_ann(ex), "max_dd": dd}


def after_tax_cagr(ret: pd.Series, rate: float = 0.26375) -> float:
    """Jährliche Abgeltungsteuer auf den Jahresgewinn, Verlustvortrag (vereinfacht, wie Depot-Pauschale ohne Freibetrag)."""
    nav, carry = 1.0, 0.0
    for _, r in ret.groupby(ret.index.year):
        start = nav
        nav = nav * float((1 + r).prod())
        gain = nav - start
        taxable = gain + carry
        if taxable > 0:
            nav -= taxable * rate
            carry = 0.0
        else:
            carry = taxable
    yrs = len(ret) / 252
    return nav ** (1 / yrs) - 1


def run_hypothesis(name: str, u: tm.Universe, rf: pd.Series, close: pd.DataFrame, ex_df: pd.DataFrame) -> dict:
    ms2 = name == "ms2"
    costs = tm.COSTS_MS2 if ms2 else tm.COSTS_MS1
    fixed = {"max_gross": 1.0, "short_eq": 0} if ms2 else {}
    default = tm.DEFAULT_MS2 if ms2 else tm.DEFAULT_MS1
    ev = Evaluator(u, costs, long_only=ms2, gross_cap=1.0 if ms2 else None)
    print(f"\n===== H-{name.upper()} =====", flush=True)

    picks, oos_parts, def_parts, fold_rows = [], [], [], []
    for i, (a, b, c, d) in enumerate(FOLDS):
        p, res = ga_fold(ev, a, b, fixed, SEED + i)
        picks.append(p)
        tr, te = ev.sharpe(p, a, b), ev.sharpe(p, c, d)
        dtr, dte = ev.sharpe(default, a, b), ev.sharpe(default, c, d)
        fold_rows.append({"fold": i + 1, "train": f"{a[:4]}-{b[:4]}", "test": f"{c[:4]}-{d[:4]}", "pick": p.__dict__,
                          "train_sharpe": tr, "test_sharpe": te, "default_train": dtr, "default_test": dte,
                          "ga_evals": len(res.history)})
        print(f"Fold {i+1}: Pick {p.key()} Train {tr:.2f} Test {te:.2f} | Default Train {dtr:.2f} Test {dte:.2f}"
              f" | GA-Genome {len(res.history)}", flush=True)
        oos_parts.append(sl(ev.series(p), c, d))
        def_parts.append(sl(ev.series(default), c, d))
    oos = pd.concat(oos_parts)
    oos_def = pd.concat(def_parts)

    # Endlauf auf dem ganzen Entwicklungsfenster (Parameter für EA/Depot)
    p_final, res_final = ga_fold(ev, "2000-01-01", "2022-12-31", fixed, SEED + 99)
    n_distinct = len(ev.cache)
    print(f"Endparameter 2000-2022: {p_final.key()}  (unterschiedliche Varianten gesamt: {n_distinct})", flush=True)

    # Welche Reihe wird bewertet? GA nur, wenn er den Default im Test schlägt (Vorab-Regel)
    use_ga = tm.sharpe_ann(oos) > tm.sharpe_ann(oos_def)
    cand = oos if use_ga else oos_def
    cand_label = "GA-Walk-forward" if use_ga else "Lehrbuch-Default"

    # Zufallsvorzeichen-Kontrolle (200 Seeds, gleiche Parameter je Fold wie die bewertete Reihe)
    rnd = []
    for s in range(200):
        g = np.random.default_rng(SEED + 1000 + s)
        parts = []
        for i, (a, b, c, d) in enumerate(FOLDS):
            p = picks[i] if use_ga else default
            parts.append(sl(tm.run(u, p, costs, ms2, 1.0 if ms2 else None, sign_rng=g)["excess"], c, d))
        rnd.append(tm.sharpe_ann(pd.concat(parts)))
    rnd = np.array(rnd)

    # Vergleiche
    comps = {}
    if not ms2:
        lo = pd.concat([sl(tm.run(u, picks[i] if use_ga else default, costs, False, None, force_long=True)["excess"],
                           c, d) for i, (a, b, c, d) in enumerate(FOLDS)])
        comps["long_only_risikoparitaet"] = summarize(lo, rf, False)
    spx = sl(ex_df["^GSPC"], FOLDS[0][2], FOLDS[-1][3])
    comps["sp500_buyhold_tr_naeherung"] = summarize(spx, rf, True)
    sixty = 0.6 * ex_df["^GSPC"] + 0.4 * ex_df["IEF"]
    comps["60_40"] = summarize(sl(sixty, FOLDS[0][2], FOLDS[-1][3]), rf, True)
    comps["bh_gleichgewichtet_27"] = summarize(sl(bh_equal(u, costs), FOLDS[0][2], FOLDS[-1][3]), rf, ms2)
    comps["ma12_korb_27"] = summarize(sl(ma12_basket(u, costs), FOLDS[0][2], FOLDS[-1][3]), rf, ms2)

    # DSR: Versuchszahl = alle unterschiedlichen Varianten + 144 frühere; Varianz der Tages-Sharpe im Endlauf-Fenster
    sr_d = np.array([s.loc[DEV_START:END].mean() / s.loc[DEV_START:END].std() for s in ev.cache.values()])
    sr_d = sr_d[np.isfinite(sr_d)]
    n_trials = n_distinct + PRIOR_TRIALS
    dsr = stats.deflated_sharpe(cand, n_trials, float(np.var(sr_d, ddof=1)))

    # PBO: 100 zufällig gezogene unterschiedliche Varianten des Endlaufs, 2001-2022
    keys = sorted(res_final.history)
    rng = np.random.default_rng(SEED + 5)
    sel = [keys[j] for j in rng.choice(len(keys), size=min(100, len(keys)), replace=False)]
    mat = pd.DataFrame({str(g): ev.series(tm.Params(**decode(tm.GENES, g))).loc["2001-01-01":END] for g in sel})
    pbo = stats.pbo_cscv(mat, n_slices=16)

    # Bootstrap-MaxDD
    ret_for_dd = cand + (rf.reindex(cand.index).fillna(0.0) if ms2 else 0.0)
    mc = montecarlo.analyse_returns(ret_for_dd, horizon=2520, n_paths=2000, mean_block=21.0, seed=SEED)
    p95 = abs(mc["maxdd_p95"])

    s_cand = summarize(cand, rf, ms2)
    s_ga, s_def = summarize(oos, rf, ms2), summarize(oos_def, rf, ms2)
    full_final = summarize(ev.series(p_final).loc[DEV_START:END], rf, ms2)
    k = {}
    if ms2:
        k["K1_sharpe_ge_60_40"] = s_cand["sharpe"] >= comps["60_40"]["sharpe"]
    else:
        k["K1_sharpe_ge_0.30"] = s_cand["sharpe"] >= 0.30
    k["K2_ueber_p95_zufall"] = s_cand["sharpe"] > float(np.percentile(rnd, 95))
    k["K3_dsr_ge_0.95"] = dsr["dsr"] >= 0.95
    k["K4_pbo_le_0.30"] = pbo["pbo"] <= 0.30
    k["K5_p95_maxdd_lt_25"] = p95 < 0.25
    passed = all(k.values())

    out = {
        "hypothese": f"H-{name.upper()}", "bewertet": cand_label, "bestanden": bool(passed),
        "kriterien": {kk: bool(v) for kk, v in k.items()},
        "oos_2011_2022": s_cand, "oos_ga": s_ga, "oos_default": s_def,
        "zufall_sharpe_p50_p95": [float(np.percentile(rnd, 50)), float(np.percentile(rnd, 95))],
        "vergleiche_2011_2022": comps, "dsr": dsr, "pbo": pbo,
        "bootstrap_maxdd": {"p50": abs(mc["maxdd_p50"]), "p95": p95, "p99": abs(mc["maxdd_p99"])},
        "folds": fold_rows, "endparameter": p_final.__dict__, "endparameter_insample_2000_2022": full_final,
        "n_varianten": n_distinct, "n_trials_dsr": n_trials,
    }
    if ms2:
        out["cagr_nach_steuer_oos"] = after_tax_cagr(cand + rf.reindex(cand.index).fillna(0.0))
        out["cagr_nach_steuer_60_40"] = after_tax_cagr(sl(sixty, FOLDS[0][2], FOLDS[-1][3]) +
                                                       sl(rf, FOLDS[0][2], FOLDS[-1][3]))
    # Gewichte der Endparameter am letzten Tag (für EA-Plausibilität)
    W = tm.target_weights(u, p_final, ms2, 1.0 if ms2 else None)
    last = pd.Series(pd.DataFrame(W, columns=u.symbols).ffill().iloc[-1]).round(3)
    out["gewichte_2022_12"] = last.to_dict()
    pd.DataFrame({"oos_bewertet": cand, "oos_default": oos_def.reindex(cand.index)}).to_csv(
        OUT / f"HMS_{name}_oos_returns.csv")
    return out


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "beide"
    close, ex, rf = load_universe()
    u = tm.Universe(close, ex, CLASSES, rf)
    print(f"Panel {close.index[0].date()}..{close.index[-1].date()}, {close.shape[1]} Symbole", flush=True)
    res = {}
    for name in (["ms1", "ms2"] if which == "beide" else [which]):
        res[name] = run_hypothesis(name, u, rf, close, ex)
        (OUT / f"HMS_{name}_result.json").write_text(json.dumps(res[name], indent=2, default=float), encoding="utf-8")
        print(json.dumps({kk: res[name][kk] for kk in ["bewertet", "bestanden", "kriterien", "oos_2011_2022",
                                                       "zufall_sharpe_p50_p95", "dsr", "pbo", "bootstrap_maxdd",
                                                       "endparameter"]}, indent=1, default=float), flush=True)


if __name__ == "__main__":
    main()
