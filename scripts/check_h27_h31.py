"""Zusatzprüfungen H27–H31 (vorab festgelegt in docs/HYPOTHESEN.md, Block 2026-11-30), nur bis 2022-12-31.

Je Basislauf:
  * Kriterium 3: Sharpe minus Sharpe des beta-gematchten Mix in beiden Hälften des Testzeitraums
    (Hälften nach Kalenderzeit, ab erstem Signal; β je Hälfte neu geschätzt).
  * beschreibend: Korrelation der Investitionsquote am Monatsende mit dem MA12-Trendfilter auf demselben Markt
    (Preis > Mittel der letzten 12 Monatsend-Preise), MaxDD von Strategie und Markt im selben Fenster.
Benchmark: SPY (H27) bzw. French-Gesamtmarkt (H28–H31). Ergebnis: results/H27_H31_checks.csv.
Der Holdout wird nie geladen (Daten werden vor jeder Rechnung bei IS_END abgeschnitten).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from qlab import metrics, stats  # noqa: E402
from qlab.calendar import month_end_flags  # noqa: E402
from qlab.data import french, load_panel, risk_free_daily  # noqa: E402
from qlab.engine import CostModel, run_backtest  # noqa: E402
from strategies._registry import discover  # noqa: E402

IS_END = "2022-12-31"
IDS = ["vrp_timing_btz", "industry_seasonality_klm", "absorption_ratio_kritzman",
       "avg_correlation_pollet_wilson", "industry_lead_combo_htv"]


def sharpe(ret: pd.Series, rf: pd.Series) -> float:
    ex = ret - rf.reindex(ret.index).fillna(0.0)
    sd = float(ex.std(ddof=1))
    return float(ex.mean()) / sd * float(np.sqrt(metrics.periods_per_year(ret.index))) if sd > 0 else float("nan")


def ma12_state(px: pd.Series) -> pd.Series:
    px = px.dropna()
    me = px[month_end_flags(px.index).to_numpy()]
    return (me > me.rolling(12, min_periods=12).mean()).astype(float).where(me.rolling(12).count() >= 12)


def main() -> None:
    mods = discover()
    ff = french("F-F_Research_Data_Factors", daily=True).loc[:IS_END]
    mkt_ret = ff["Mkt-RF"] + ff["RF"]
    rows = []
    for sid in IDS:
        mod = mods[sid]
        spec = mod.SPEC
        panel = (mod.load() if hasattr(mod, "load") else load_panel(spec["tickers"], start=spec["start"])).truncate(IS_END)
        cost = CostModel(per_ticker_bps=dict(spec.get("cost_bps") or {}))
        rf = risk_free_daily(panel.close.index)
        w = mod.weights(panel, **spec["params"])
        res = run_backtest(panel, w, cost=cost, exec_mode="open", rf=rf)
        first = w.dropna(how="all").index.min()
        ret, rfs = res.ret.loc[first:], res.rf.loc[first:]
        if sid == "vrp_timing_btz":
            bench = panel.close["SPY"].pct_change().reindex(ret.index).fillna(0.0)
            bench_px = panel.close["SPY"]
        else:
            bench = mkt_ret.reindex(ret.index).fillna(0.0)
            bench_px = (1 + mkt_ret).cumprod()
        mid = ret.index[0] + (ret.index[-1] - ret.index[0]) / 2
        row = {"id": sid, "start": str(ret.index[0].date()), "mid": str(mid.date())}
        for half, sl in (("h1", slice(None, mid)), ("h2", slice(mid + pd.Timedelta(days=1), None))):
            r, b, f = ret.loc[sl], bench.loc[sl], rfs.loc[sl]
            mix = stats.beta_matched_mix(r, b, rf=f)
            row[f"sharpe_{half}"] = sharpe(r, f)
            row[f"sharpe_mix_{half}"] = sharpe(mix, f)
            row[f"diff_{half}"] = row[f"sharpe_{half}"] - row[f"sharpe_mix_{half}"]
            row[f"alpha_t_{half}"] = stats.alpha_tstat(r, b, rf=f)["t_nw"]
        row["crit3_both_halves"] = bool(row["diff_h1"] > 0 and row["diff_h2"] > 0)
        expo = res.weights.loc[first:].abs().sum(axis=1)
        me = expo[month_end_flags(expo.index).to_numpy()]
        trend = ma12_state(bench_px.loc[:IS_END]).reindex(me.index)
        ok = trend.notna()
        row["corr_expo_ma12"] = float(np.corrcoef(me[ok], trend[ok])[0, 1]) if ok.sum() > 12 and me[ok].std() > 0 else float("nan")
        row["avg_exposure"] = float(expo.mean())
        row["maxdd"] = float(metrics.drawdown((1 + ret).cumprod()).min())
        row["maxdd_bench"] = float(metrics.drawdown((1 + bench).cumprod()).min())
        rows.append(row)
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()})
    pd.DataFrame(rows).to_csv(ROOT / "results" / "H27_H31_checks.csv", index=False)


if __name__ == "__main__":
    main()
