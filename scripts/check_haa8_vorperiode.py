"""H-AA8: Kauf-Seite des Monatsend-Rebalancings, Test A auf der Vorperiode 1986-06 bis 1993-02.

Vorab-Festlegung: results/PREREG_aa_anti_algo_2026-11-30.md, Abschnitt H-AA8 (gepusht vor dieser Rechnung).
Aktie = VFINX (Fonds, nur Schlusskurse), Anleihe = VUSTX, Ausführung close_next (Kauf zum Schluss s+1,
Verkauf zum Schluss des ersten Handelstags des Folgemonats), 10 bp je Seite, Cash = Ken-French-RF.
Verbleibende Handelstage im Monat kommen aus den Datentagen von VFINX (die NYSE schloss am MLK-Tag erst ab
1998, der Kalender in qlab.calendar führt ihn früher als Feiertag). Rückblickender Test, kein Live-Signal.

A1: Welch-t einseitig (Fensterrendite | G<=0) > (Fensterrendite | G>0), p <= 0,10.
A2: CAGR der Long-only-Regel (Engine) > CAGR des Cash (RF) im Testfenster.
Beschreibend (kein Beleg): dieselbe Regel 1993-03 bis 2022-12 mit SPY (open) und Zufalls-Timing (200 Seeds).
Holdout ab 2023 wird nicht geladen/ausgewertet.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from qlab import antialgo as aa  # noqa: E402
from qlab import controls, metrics, stats, trials  # noqa: E402
from qlab.data import Panel, load_panel, load_ticker, risk_free_daily  # noqa: E402
from qlab.engine import CostModel, run_backtest  # noqa: E402

TEST_START, TEST_END = "1986-06-01", "1993-02-28"
HOLDOUT = pd.Timestamp("2023-01-01")


def windows(eq: pd.Series, bond: pd.Series, left: pd.Series) -> pd.DataFrame:
    """Je Monat: G am Tag s (5 Handelstage übrig) und Fensterrendite Schluss s+1 -> Schluss erster Tag Folgemonat."""
    idx = eq.index
    month = pd.Series(idx.to_period("M"), index=idx)
    pe = eq.groupby(month).last().shift(1)
    pb = bond.reindex(idx).ffill().groupby(month).last().shift(1)
    b = bond.reindex(idx).ffill()
    rows = []
    for i, d in enumerate(idx):
        if left.iloc[i] != 5 or i + 6 >= len(idx):
            continue
        p = month.iloc[i]
        if not (np.isfinite(pe.get(p, np.nan)) and np.isfinite(pb.get(p, np.nan))):
            continue
        g = (eq.iloc[i] / pe[p] - 1.0) - (b.iloc[i] / pb[p] - 1.0)
        rows.append((d, g, eq.iloc[i + 6] / eq.iloc[i + 1] - 1.0))
    return pd.DataFrame(rows, columns=["d", "g", "r"]).set_index("d")


def sharpe_ann(ret, rf):
    r = ret.dropna()
    ex = r - rf.reindex(r.index).fillna(0.0)
    return float(ex.mean() / ex.std(ddof=1) * np.sqrt(metrics.periods_per_year(r.index)))


def main():
    vf = load_ticker("VFINX", start="1980-01-01")["Close"].loc[:TEST_END]
    vu = load_ticker("VUSTX", start="1986-01-01")["Close"].loc[:TEST_END]
    if vf.index.max() >= HOLDOUT:
        raise RuntimeError("Holdout")
    idx = vf.loc["1986-05-01":].index              # Vorlauf für den Vormonatsschluss
    vf = vf.reindex(idx)
    month = pd.Series(idx.to_period("M"), index=idx)
    last_of = month.groupby(month).transform("size")
    pos_in_month = month.groupby(month).cumcount()
    left = (last_of - 1 - pos_in_month)            # Datentage nach dem Tag im selben Monat
    w = windows(vf, vu, left).loc[TEST_START:TEST_END]
    # Letzter Monat der Daten ist ggf. unvollständig: Fenster nur, wenn s+6 existiert (oben geprüft)
    lo, hi = w.r[w.g <= 0], w.r[w.g > 0]
    t, p2 = sps.ttest_ind(lo, hi, equal_var=False)
    p1 = p2 / 2 if t > 0 else 1 - p2 / 2
    print(f"A1: n(G<=0)={len(lo)} mittel={100*lo.mean():.3f}% | n(G>0)={len(hi)} mittel={100*hi.mean():.3f}% | "
          f"Spread={100*(lo.mean()-hi.mean()):.3f}% | Welch t={t:.2f} p einseitig={p1:.3f}")
    a1 = bool(p1 <= 0.10 and lo.mean() > hi.mean())

    tgt = aa.aa1_targets(vf, vu, "lo", left=left).loc[TEST_START:TEST_END]
    panel = Panel(vf.to_frame("SPY").loc["1986-05-01":TEST_END], vf.to_frame("SPY").loc["1986-05-01":TEST_END])
    rf = risk_free_daily(panel.close.index)
    r = run_backtest(panel, tgt, cost=CostModel(default_bps=10.0), exec_mode="close_next", rf=rf)
    ret = r.ret.loc[TEST_START:TEST_END]
    cash = rf.loc[TEST_START:TEST_END]
    cagr = lambda x: float((1 + x).prod() ** (252 / len(x)) - 1)
    bh = vf.pct_change().loc[TEST_START:TEST_END]
    print(f"A2: CAGR Regel={100*cagr(ret):.2f}% | Cash={100*cagr(cash):.2f}% | Buy&Hold VFINX={100*cagr(bh):.2f}% | "
          f"Marktzeit={100*float(r.gross_exposure.loc[TEST_START:TEST_END].mean()):.1f}% | Trades={r.n_trades} | "
          f"Sharpe Regel={sharpe_ann(ret, rf):.2f} B&H={sharpe_ann(bh, rf):.2f} | MaxDD Regel={100*float((((1+ret).cumprod())/((1+ret).cumprod()).cummax()-1).min()):.1f}%")
    a2 = bool(cagr(ret) > cagr(cash))
    verdict = "auf Vorperiode bestätigt" if (a1 and a2) else "widerlegt"
    print(f"Urteil Test A: A1={a1} A2={a2} -> {verdict}")

    # Beschreibend: dieselbe Regel 1993-03 bis 2022-12 mit SPY (open), Zufalls-Timing
    sp = load_panel(["SPY"], start="1993-01-01").truncate("2022-12-30")
    rf2 = risk_free_daily(sp.close.index)
    tg = aa.aa1_targets(sp.close["SPY"], load_ticker("VUSTX")["Close"].loc[:"2022-12-30"], "lo").loc["1993-03-01":]
    r2 = run_backtest(sp, tg, cost=CostModel(default_bps=10.0), rf=rf2)
    first = tg.index[0]
    ret2 = r2.ret.loc[first:]
    b2 = run_backtest(sp, controls.buy_and_hold(sp, "SPY"), cost=CostModel(default_bps=10.0), rf=rf2).ret.loc[first:]
    at = stats.alpha_tstat(ret2, b2, rf2)
    wd = tg.reindex(sp.close.index)
    srs = []
    for s in range(1, 201):
        b = run_backtest(sp.slice(first), controls.random_exposure_matched(wd, s), cost=CostModel(default_bps=10.0), rf=rf2)
        srs.append(sharpe_ann(b.ret.loc[first:], rf2))
    sr2 = sharpe_ann(ret2, rf2)
    p_rand = float(np.mean(np.array(srs) >= sr2 - 1e-12))
    s2 = metrics.summarize(ret2, rf=rf2)
    print(f"Beschreibend 1993-2022 SPY: CAGR={100*s2['cagr']:.2f}% Sharpe={sr2:.2f} MaxDD={100*s2['max_dd']:.1f}% "
          f"Marktzeit={100*float(r2.gross_exposure.loc[first:].mean()):.1f}% | B&H Sharpe={sharpe_ann(b2, rf2):.2f} | "
          f"Alpha-t NW={at['t_nw']:.2f} alpha={100*at['alpha_ann']:.2f}% | p_random={p_rand:.3f}")
    out = pd.DataFrame([{"test": "A_1986_1993", "n_lo": len(lo), "n_hi": len(hi), "mean_lo": lo.mean(), "mean_hi": hi.mean(),
                         "welch_t": t, "p_einseitig": p1, "A1": a1, "cagr_regel": cagr(ret), "cagr_cash": cagr(cash),
                         "cagr_bh": cagr(bh), "A2": a2, "urteil": verdict,
                         "is_cagr": s2["cagr"], "is_sharpe": sr2, "is_alpha_t": at["t_nw"], "is_p_random": p_rand}])
    out.to_csv(ROOT / "results" / "H-AA8_vorperiode.csv", index=False)
    trials.record_trial("H-AA8", "anti_algo_battery", "H-AA8-PRE", metrics.sharpe_daily(ret, rf.loc[ret.index]), len(ret),
                        "check_haa8_vorperiode 2026-12-01")
    trials.record_trial("H-AA8", "anti_algo_battery", "H-AA8-IS", metrics.sharpe_daily(ret2, rf2.loc[ret2.index]), len(ret2),
                        "check_haa8_vorperiode 2026-12-01")


if __name__ == "__main__":
    main()
