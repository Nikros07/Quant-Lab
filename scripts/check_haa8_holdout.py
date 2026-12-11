"""H-AA8 Test B: Holdout ab 2023-01-01, EINMAL (Vorab-Festlegung: results/PREREG_aa_anti_algo_2026-11-30.md, Abschnitt
„H-AA8 Test B“, gepusht vor dieser Rechnung; Freigabe Evelin 2026-12-02).

Das Skript trägt die Öffnung vor der Rechnung in results/holdout_log.json ein und verweigert einen zweiten Lauf.
"""
from __future__ import annotations

import json
import sys
import time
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
from qlab.data import load_panel, load_ticker, risk_free_daily  # noqa: E402
from qlab.engine import CostModel, run_backtest  # noqa: E402

START = pd.Timestamp("2023-01-01")
LOG = ROOT / "results" / "holdout_log.json"
ID = "H-AA8-holdout"


def main():
    entries = json.loads(LOG.read_text()) if LOG.exists() else []
    if any(e.get("ids") == ID for e in entries):
        raise SystemExit("H-AA8-Holdout wurde schon geöffnet; kein zweiter Lauf (Vorab-Festlegung: einmalig).")
    entries.append({"opened_at": time.strftime("%Y-%m-%d %H:%M:%S"), "ids": ID, "exec": "open"})
    LOG.write_text(json.dumps(entries, indent=2))
    print(f"[holdout] Öffnung #{len(entries)} protokolliert")

    p = load_panel(["SPY"], start="2021-06-01")
    bond = load_ticker("VUSTX", start="2021-06-01")["Close"]
    cl, op = p.close["SPY"], p.open["SPY"]
    idx = cl.index
    month = pd.Series(idx.to_period("M"), index=idx)
    left = month.groupby(month).transform("size") - 1 - month.groupby(month).cumcount()
    pe = cl.groupby(month).last().shift(1)
    b = bond.reindex(idx).ffill()
    pb = b.groupby(month).last().shift(1)
    rows = []
    for i, d in enumerate(idx):
        if left.iloc[i] != 5 or i + 6 >= len(idx) or d < START:
            continue
        m = month.iloc[i]
        g = (cl.iloc[i] / pe[m] - 1) - (b.iloc[i] / pb[m] - 1)
        rows.append((d, g, op.iloc[i + 6] / op.iloc[i + 1] - 1))
    w = pd.DataFrame(rows, columns=["d", "g", "r"]).set_index("d")
    lo, hi = w.r[w.g <= 0], w.r[w.g > 0]
    t, p2 = sps.ttest_ind(lo, hi, equal_var=False)
    p1 = p2 / 2 if t > 0 else 1 - p2 / 2
    spread = lo.mean() - hi.mean()
    print(f"B1: Fenster {w.index[0].date()} .. {w.index[-1].date()} n={len(w)} | G<=0 n={len(lo)} mittel={100*lo.mean():.3f}% | "
          f"G>0 n={len(hi)} mittel={100*hi.mean():.3f}% | Spread={100*spread:.3f}% | Welch t={t:.2f} p einseitig={p1:.3f}")
    b1 = bool(spread > 0 and p1 <= 0.10)

    last_full = w.index[-1] + pd.Timedelta(days=45)
    tgt = aa.aa1_targets(cl, bond, "lo", left=left).loc[START:]
    rf = risk_free_daily(idx)
    r = run_backtest(p, tgt, cost=CostModel(default_bps=10.0), exec_mode="open", rf=rf)
    ret = r.ret.loc[START:]
    cash = rf.loc[START:]
    bh = run_backtest(p, controls.buy_and_hold(p, "SPY"), cost=CostModel(default_bps=10.0), exec_mode="open", rf=rf).ret.loc[START:]
    cagr = lambda x: float((1 + x).prod() ** (252 / len(x)) - 1)
    ex = ret - cash
    sr = float(ex.mean() / ex.std(ddof=1) * np.sqrt(252))
    at = stats.alpha_tstat(ret, bh, rf)
    nav = (1 + ret).cumprod()
    print(f"B2: Zeitraum {ret.index[0].date()} .. {ret.index[-1].date()} | CAGR Regel={100*cagr(ret):.2f}% Cash={100*cagr(cash):.2f}% "
          f"B&H SPY={100*cagr(bh):.2f}% | Sharpe Regel={sr:.2f} | MaxDD={100*float((nav/nav.cummax()-1).min()):.1f}% | "
          f"Marktzeit={100*float(r.gross_exposure.loc[START:].mean()):.1f}% | Trades={r.n_trades} | Alpha-t NW={at['t_nw']:.2f} alpha={100*at['alpha_ann']:.2f}%")
    b2 = bool(cagr(ret) > cagr(cash) and sr >= 0)
    verdict = "im Holdout bestätigt" if (b1 and b2) else "im Holdout nicht bestätigt"
    print(f"Urteil Test B: B1={b1} B2={b2} -> {verdict}")
    pd.DataFrame([{"test": "B_holdout", "von": str(w.index[0].date()), "bis": str(w.index[-1].date()), "n": len(w),
                   "n_lo": len(lo), "n_hi": len(hi), "mean_lo": lo.mean(), "mean_hi": hi.mean(), "spread": spread,
                   "welch_t": t, "p_einseitig": p1, "B1": b1, "cagr_regel": cagr(ret), "cagr_cash": cagr(cash),
                   "cagr_bh": cagr(bh), "sharpe": sr, "alpha_t_nw": at["t_nw"], "B2": b2, "urteil": verdict}]
                 ).to_csv(ROOT / "results" / "H-AA8_holdout.csv", index=False)
    trials.record_trial("H-AA8", "anti_algo_battery", "H-AA8-HOLDOUT", metrics.sharpe_daily(ret, cash), len(ret),
                        "check_haa8_holdout 2026-12-02")


if __name__ == "__main__":
    main()
