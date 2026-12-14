"""Vorab-Test H-NS3, H-NS19, H-NS25, H-NS34, H-NS39, H-NS45 (Regeln: docs/HYPOTHESEN.md Block "H-NS", 2026-12-02;
Ideen: research/neue_strategien/ideen_*.md). Keine Parameteranpassung. Daten hart bei 2022-12-31 abgeschnitten.

Engine: exec_mode="open" (Signal Schluss t, Handel Eroeffnung t+1), 5 bp je Seite, Cash zum Fama-French-RF.
BIL wird durchgehend durch die RF-Reihe ersetzt (BIL ab 2007-05, RF liefert den ganzen Zeitraum; BIL ~ RF minus Gebuehr).
Steuer nicht enthalten (Vorab-Test). Ergebnis: results/H-NS_vortest.csv; Versuche -> results/trials_ledger.csv.

Festgelegte Lesarten (einfachste Lesart, danach nicht mehr geaendert):
 NS3  : Cum-RSI2 = Wilder-RSI(2)[t] + RSI(2)[t-1] < 35 und Close > SMA200 -> Long; Exit am ersten Tag u > t mit Close > SMA5
        oder u - t >= 10. Instrumente einzeln gerechnet (je 100 %), Idee-Urteil auf dem Korb mit gleichen Schlitzen (1/N je
        verfuegbarem Instrument, taeglich gleich gewichtet). DAX-ETF = EXS1.DE (EUR, ab 2008).
 NS19 : Ratio HYG/IEF; Ausloeser Ratio_t < Minimum der 100 Vortage UND Ratio_t/Ratio_{t-5}-1 < -2 %; Rueckkehr, sobald
        Ratio_t > SMA50(Ratio)_t (geprueft ab dem Tag nach dem Ausloeser). Gegenprobe LQD/IEF statt HYG/IEF.
 NS25 : 6M-ohne-letzten-Monat = Monatsend-Kurs[m-1]/Monatsend-Kurs[m-6]-1 (wie "12-1" im Repo: shift(1)/shift(12)).
 NS34 : Ereignis = SPY-Tagesrendite <= -3 % UND ^VIX-Schluss > 30; Cluster-Start = Ereignis ohne Ereignis in den 10 Vortagen
        (Kette); Einstieg nur beim Cluster-Start und nur, wenn flach; Exit nach N Handelstagen. Nur SPY/VIX (2 Trials).
 NS39 : ZigZag auf Schlusskursen, Schwelle 3 x ATR(20) (einfacher Mittelwert der True Range) am Bestaetigungstag; Setup
        P0(Tief)->P1(Hoch)->P2(Tief), P2 > P0, Retracement im Fensterbereich, P1-P0 >= 3 x ATR; Einstieg am ersten Tag nach
        Bestaetigung mit Close > Close des Bestaetigungstags (Setup verfaellt, wenn Close < P2); Exit Close < P2 oder 60 Tage.
 NS45 : DFA-1 (Skalen 8/16/32/64) auf Log-Renditen von ^GSPC, 252 Tage, am Monatsende; Schwelle = Median aller frueheren
        Monats-H (mind. 12); MA12-Signal gilt nur bei H_t >= Schwelle, sonst Cash.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from qlab import controls, metrics, stats, trials  # noqa: E402
from qlab.calendar import month_end_flags  # noqa: E402
from qlab.data import Panel, load_panel, load_ticker, risk_free_daily  # noqa: E402
from qlab.engine import CostModel, run_backtest  # noqa: E402
from qlab.holdout import assert_before_holdout  # noqa: E402
from strategies import country_etf_xsmom_12_1 as xsmom  # noqa: E402
from strategies import trend_ma12_us_equity_cash_etf as ma12  # noqa: E402
from strategies.index_etf_ibs_rsi2_longonly import _wilder_rsi  # noqa: E402

IS_END = "2022-12-31"
SOURCE = "check_hns_vortest"
N_CTRL = 100
COST = CostModel(default_bps=5.0)
OUT = ROOT / "results" / "H-NS_vortest.csv"


# ======================================================================================
# Signalfunktionen (rein rueckwaertsgerichtet; Rueckgabe = Zielgewichte nur an Wechseltagen)
# ======================================================================================

def sig_ns3(close: pd.Series, cum_thr: float = 35.0, sma_n: int = 200, exit_sma: int = 5, max_hold: int = 10) -> pd.Series:
    c = close.astype(float)
    rsi = _wilder_rsi(c, 2)
    cum = (rsi + rsi.shift(1)).to_numpy()
    trend = (c > c.rolling(sma_n).mean()).to_numpy(bool)
    out_ok = (c > c.rolling(exit_sma).mean()).to_numpy(bool)
    enter = trend & (cum < cum_thr)                       # NaN-Vergleich -> False
    rows, held, t0 = {}, False, -1
    for i in range(len(c)):
        if not held:
            if enter[i]:
                rows[c.index[i]] = 1.0
                held, t0 = True, i
        elif i > t0 and (out_ok[i] or i - t0 >= max_hold):
            rows[c.index[i]] = 0.0
            held = False
    return pd.Series(rows, dtype=float)


def sig_ns19(spy: pd.Series, num: pd.Series, den: pd.Series, lb: int = 100, drop5: float = -0.02, sma_n: int = 50) -> pd.Series:
    d = pd.concat([spy.rename("spy"), num.rename("num"), den.rename("den")], axis=1).dropna()
    ratio = d["num"] / d["den"]
    low_prev = ratio.shift(1).rolling(lb).min()
    trig = ((ratio < low_prev) & (ratio / ratio.shift(5) - 1.0 < drop5)).to_numpy(bool)
    back = (ratio > ratio.rolling(sma_n).mean()).to_numpy(bool)
    valid = low_prev.notna().to_numpy(bool)
    rows, off, t0 = {}, False, -1
    first = None
    for i in range(len(d)):
        if not valid[i]:
            continue
        if first is None:
            first = i
            rows[d.index[i]] = 1.0                        # Start im SPY (Zustand "an")
        if not off:
            if trig[i]:
                rows[d.index[i]] = 0.0
                off, t0 = True, i
        elif i > t0 and back[i]:
            rows[d.index[i]] = 1.0
            off = False
    return pd.Series(rows, dtype=float)


def sig_ns25(close: pd.DataFrame, top: int = 2, lag: int = 1, look: int = 6) -> pd.DataFrame:
    """Monatsende: Rang nach Me[m-1]/Me[m-6]-1; Top-2 je 50 %, nur bei Score > 0, sonst Cash (Gewicht 0)."""
    flags = month_end_flags(close.index).to_numpy()
    me = close[flags]
    me = me.where(me > 0)
    score = me.shift(lag) / me.shift(look) - 1.0
    cols = list(close.columns)
    sc = score.to_numpy(float)
    out = np.zeros_like(sc)
    keep = np.zeros(len(me), dtype=bool)
    names = np.array(cols)
    for r in range(len(me)):
        ok = np.isfinite(sc[r]) & np.isfinite(me.to_numpy(float)[r])
        if ok.sum() < 3:
            continue
        keep[r] = True
        idx = np.flatnonzero(ok)
        order = idx[np.lexsort((names[idx], sc[r, idx]))]          # aufsteigend, Gleichstand alphabetisch
        for j in order[-top:]:
            if sc[r, j] > 0:
                out[r, j] = 1.0 / top
    return pd.DataFrame(out[keep], index=me.index[keep], columns=cols)


def sig_ns34(spy: pd.Series, vix: pd.Series, hold: int, ret_thr: float = -0.03, vix_thr: float = 30.0, gap: int = 10) -> pd.Series:
    d = pd.concat([spy.rename("spy"), vix.rename("vix")], axis=1).dropna()
    ev = ((d["spy"].pct_change() <= ret_thr) & (d["vix"] > vix_thr)).to_numpy(bool)
    prior = pd.Series(ev.astype(float)).shift(1).rolling(gap, min_periods=1).max().fillna(0.0).to_numpy(bool)
    start = ev & ~prior                                            # Cluster-Start
    rows, held, t0 = {}, False, -1
    for i in range(len(d)):
        if held and i - t0 >= hold:
            rows[d.index[i]] = 0.0
            held = False
        if not held and start[i]:
            rows[d.index[i]] = 1.0
            held, t0 = True, i
    return pd.Series(rows, dtype=float)


def atr20(high: pd.Series, low: pd.Series, close: pd.Series, n: int = 20) -> pd.Series:
    pc = close.shift(1)
    tr = pd.concat([high - low, (high - pc).abs(), (low - pc).abs()], axis=1).max(axis=1, skipna=False)
    return tr.rolling(n).mean()


def causal_zigzag(close: np.ndarray, thr: np.ndarray):
    """Gibt Pivots als Liste (pos_extrem, pos_bekannt, preis, art 'H'/'L') zurueck, nur bestaetigte; Schwelle thr[i] am Tag i."""
    piv, state = [], None
    hi = lo = np.nan
    hi_i = lo_i = -1
    for i in range(len(close)):
        c, th = close[i], thr[i]
        if not (np.isfinite(c) and np.isfinite(th)):
            continue
        if state is None:
            if not np.isfinite(hi):
                hi = lo = c
                hi_i = lo_i = i
            if c > hi:
                hi, hi_i = c, i
            if c < lo:
                lo, lo_i = c, i
            if c - lo >= th:
                piv.append((lo_i, i, lo, "L"))
                state, hi, hi_i = "up", c, i
            elif hi - c >= th:
                piv.append((hi_i, i, hi, "H"))
                state, lo, lo_i = "down", c, i
        elif state == "up":
            if c > hi:
                hi, hi_i = c, i
            elif hi - c >= th:
                piv.append((hi_i, i, hi, "H"))
                state, lo, lo_i = "down", c, i
        else:
            if c < lo:
                lo, lo_i = c, i
            elif c - lo >= th:
                piv.append((lo_i, i, lo, "L"))
                state, hi, hi_i = "up", c, i
    return piv


def sig_ns39(close: pd.Series, high: pd.Series, low: pd.Series, fib: tuple = (0.382, 0.618), k: float = 3.0,
             max_hold: int = 60) -> pd.Series:
    """Tag-fuer-Tag-Zustandsautomat; Pivots werden erst am Bestaetigungstag benutzt (kausal)."""
    c = close.to_numpy(float)
    atr = atr20(high, low, close).to_numpy(float)
    thr = k * atr
    n = len(c)
    # Zigzag inkrementell, damit am Tag i nur Pivots mit pos_bekannt <= i vorliegen (Ergebnis identisch zum Gesamtlauf)
    piv_all = causal_zigzag(c, thr)
    by_day: dict[int, list] = {}
    for p in piv_all:
        by_day.setdefault(p[1], []).append(p)
    known: list = []
    rows, held, entry_i, p2_hold, setup = {}, False, -1, np.nan, None
    for i in range(n):
        new = by_day.get(i, [])
        known.extend(new)
        exited = False
        if held:
            if i > entry_i and (c[i] < p2_hold or i - entry_i >= max_hold):
                rows[close.index[i]] = 0.0
                held, exited = False, True
        elif setup is not None and i > setup["tk"]:
            if c[i] < setup["p2"]:
                setup = None
            elif c[i] > setup["ctk"]:
                rows[close.index[i]] = 1.0
                held, entry_i, p2_hold, setup = True, i, setup["p2"], None
        if not held and not exited and new and known[-1][3] == "L" and len(known) >= 3:
            p0, p1, p2 = known[-3], known[-2], known[-1]
            if p0[3] == "L" and p1[3] == "H" and p2[2] > p0[2] and (p1[2] - p0[2]) >= k * atr[i]:
                ret_ = (p1[2] - p2[2]) / (p1[2] - p0[2])
                if fib[0] <= ret_ <= fib[1]:
                    setup = {"tk": i, "p2": p2[2], "ctk": c[i]}
    return pd.Series(rows, dtype=float)


def dfa_hurst(x: np.ndarray, scales=(8, 16, 32, 64)) -> float:
    y = np.cumsum(x - np.mean(x))
    logs, logf = [], []
    for s in scales:
        m = len(y) // s
        if m < 2:
            continue
        b = y[-m * s:].reshape(m, s)
        t = np.arange(s, dtype=float)
        tm = t.mean()
        slope = ((b - b.mean(axis=1, keepdims=True)) * (t - tm)).sum(axis=1) / ((t - tm) ** 2).sum()
        res = b - b.mean(axis=1, keepdims=True) - slope[:, None] * (t - tm)
        f = np.sqrt((res ** 2).mean())
        if f > 0:
            logs.append(np.log(s))
            logf.append(np.log(f))
    return float(np.polyfit(logs, logf, 1)[0]) if len(logs) >= 3 else float("nan")


def hurst_month_end(px: pd.Series, win: int = 252) -> pd.Series:
    lr = np.log(px.astype(float)).diff().to_numpy()
    flags = month_end_flags(px.index).to_numpy()
    out = {}
    for i in np.flatnonzero(flags):
        if i >= win:
            seg = lr[i - win + 1:i + 1]
            if np.isfinite(seg).all():
                out[px.index[i]] = dfa_hurst(seg)
    return pd.Series(out, dtype=float)


def sig_ns45(close: pd.DataFrame, min_hist: int = 12) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    """close: Spalten SPY und ^GSPC. Rueckgabe: (reines MA12, Overlay, H je Monatsende)."""
    base = ma12.weights(Panel(close, close))
    h = hurst_month_end(close["^GSPC"].ffill(limit=5))
    thr = h.expanding().median().shift(1)                                    # nur fruehere Monate
    cnt = h.expanding().count().shift(1)
    ok = (h >= thr) & (cnt >= min_hist)
    known = (cnt >= min_hist).reindex(base.index).fillna(False).astype(bool)
    flt = ok.reindex(base.index).fillna(False).astype(float)
    ov = base.copy()
    ov["SPY"] = ov["SPY"] * flt
    return base, ov[known], h


def ma12_own(close: pd.DataFrame) -> pd.DataFrame:
    """MA12-Korb: je Titel Monatsend-Close >= Mittel der letzten 12 Monatsenden -> 1/N, sonst Cash."""
    flags = month_end_flags(close.index).to_numpy()
    me = close[flags]
    on = (me >= me.rolling(12).mean()) & me.rolling(12).count().ge(12)
    return on.astype(float) / close.shape[1]


# ======================================================================================
# Kennzahlen, Tests
# ======================================================================================

_RF_ALL = None


def rf_on(idx: pd.DatetimeIndex) -> pd.Series:
    global _RF_ALL
    if _RF_ALL is None:
        _RF_ALL = risk_free_daily(pd.bdate_range("1989-12-01", IS_END))
    return _RF_ALL.reindex(idx).ffill().fillna(0.0)


def sharpe_ann(ret: pd.Series, rf: pd.Series) -> float:
    ex = ret - rf.reindex(ret.index).fillna(0.0)
    sd = float(ex.std(ddof=1))
    return float(ex.mean()) / sd * float(np.sqrt(metrics.periods_per_year(ret.index))) if sd > 0 else float("nan")


def cagr(ret: pd.Series) -> float:
    yrs = (ret.index[-1] - ret.index[0]).days / 365.25
    return float((1 + ret).prod() ** (1 / yrs) - 1)


def maxdd(ret: pd.Series) -> float:
    return float(metrics.drawdown((1 + ret).cumprod()).min())


def kpis(ret: pd.Series, gross: pd.Series | None = None, trades: float = np.nan) -> dict:
    rf = rf_on(ret.index)
    d = {"start": str(ret.index[0].date()), "end": str(ret.index[-1].date()), "n_days": len(ret),
         "cagr": cagr(ret), "sharpe": sharpe_ann(ret, rf), "maxdd": maxdd(ret), "trades": trades}
    if gross is not None:
        g = gross.reindex(ret.index).fillna(0.0)
        d["markt_tage"] = float((g > 0.01).mean())
        d["quote"] = float(g.mean())
    return d


def halves(ret: pd.Series, bench: pd.Series) -> dict:
    mid = ret.index[0] + (ret.index[-1] - ret.index[0]) / 2
    out = {"mid": str(mid.date())}
    for h, sl in (("h1", slice(None, mid)), ("h2", slice(mid + pd.Timedelta(days=1), None))):
        r, b = ret.loc[sl], bench.reindex(ret.index).loc[sl]
        rf = rf_on(r.index)
        out[f"sharpe_{h}"], out[f"sharpe_b_{h}"] = sharpe_ann(r, rf), sharpe_ann(b, rf)
        out[f"cagr_{h}"], out[f"cagr_b_{h}"] = cagr(r), cagr(b)
        out[f"maxdd_{h}"], out[f"maxdd_b_{h}"] = maxdd(r), maxdd(b)
    return out


def crit1(r: pd.Series, b: pd.Series, dd_idea: bool) -> bool:
    rf = rf_on(r.index)
    if sharpe_ann(r, rf) > sharpe_ann(b, rf):
        return True
    return bool(dd_idea and (maxdd(r) - maxdd(b) >= 0.10) and (cagr(b) - cagr(r) <= 0.015))


def half_ok(h: dict, dd_idea: bool) -> bool:
    ok = []
    for k in ("h1", "h2"):
        s = h[f"sharpe_{k}"] >= h[f"sharpe_b_{k}"]
        if dd_idea:
            s = s or ((h[f"maxdd_{k}"] - h[f"maxdd_b_{k}"] >= 0.10) and (h[f"cagr_b_{k}"] - h[f"cagr_{k}"] <= 0.015))
        ok.append(bool(s))
    return all(ok)


class Idea:
    """Sammelt je Idee: Strategie-Rendite, Benchmark(s), Kontroll-Renditen; rechnet Tests und Zeilen."""

    def __init__(self, name: str, dd_idea: bool = False):
        self.name, self.dd_idea = name, dd_idea
        self.rows: list[dict] = []

    def add_line(self, label: str, ret: pd.Series, gross=None, trades=np.nan, **extra) -> None:
        self.rows.append({"idee": self.name, "zeile": label, **kpis(ret, gross, trades), **extra})


def combine(parts: dict[str, pd.Series]) -> pd.Series:
    """Taeglicher Gleichgewichts-Korb ueber die Sleeves, die schon gestartet sind (1/N je verfuegbarem Instrument)."""
    starts = {k: v.index[0] for k, v in parts.items()}
    u = sorted(set().union(*[set(v.index) for v in parts.values()]))
    u = pd.DatetimeIndex(u)
    cols, mask = {}, {}
    for k, v in parts.items():
        r = v.reindex(u)
        st = u >= starts[k]
        cols[k] = r.where(~st | r.notna(), 0.0).fillna(0.0)
        mask[k] = st
    df, m = pd.DataFrame(cols, index=u), pd.DataFrame(mask, index=u)
    return (df.where(m, 0.0).sum(axis=1) / m.sum(axis=1)).rename("ret")


def run_one(df: pd.DataFrame, t: str, w, rf=None):
    panel = Panel(df[["Open"]].rename(columns={"Open": t}), df[["Close"]].rename(columns={"Close": t}))
    tgt = w.to_frame(t) if isinstance(w, pd.Series) else w
    return run_backtest(panel, tgt, cost=COST, exec_mode="open", rf=rf_on(panel.close.index))


def load_df(t: str) -> pd.DataFrame:
    df = load_ticker(t, start="1990-01-01").loc[:IS_END]
    assert_before_holdout(df, t)
    return df


def trial(hyp: str, strategy: str, variant: str, ret: pd.Series) -> float:
    s = metrics.sharpe_daily(ret, rf_on(ret.index))
    trials.record_trial(hyp, strategy, variant, s, len(ret), SOURCE)
    return s


# ======================================================================================
# Auswertung je Idee
# ======================================================================================

def evaluate(idea: Idea, label: str, ret: pd.Series, gross, trades, benches: dict, ctrl_rets: list[pd.Series],
             cond_extra: dict | None = None, ctrl2: list[pd.Series] | None = None, loco: dict | None = None) -> dict:
    """Zentrale Tests. benches: {name: Serie}; die ERSTE ist die Referenz fuer Sharpe/Bootstrap/Hälften,
    weitere muessen ebenfalls geschlagen werden (crit1 fuer alle)."""
    rf = rf_on(ret.index)
    names = list(benches)
    b0 = benches[names[0]].reindex(ret.index)
    row = {"idee": idea.name, "zeile": label, **kpis(ret, gross, trades)}
    for nm, b in benches.items():
        bb = b.reindex(ret.index)
        row[f"sharpe_{nm}"], row[f"cagr_{nm}"], row[f"maxdd_{nm}"] = sharpe_ann(bb, rf), cagr(bb), maxdd(bb)
    row["ref"] = names[0]
    bs = stats.bootstrap_sharpe_diff(ret, b0, rf, n_boot=2000, seed=0)
    row["sharpe_diff"], row["p_boot"] = bs["sharpe_diff"], bs["p_value"]
    s_str = row["sharpe"]
    cs = np.array([sharpe_ann(c.reindex(ret.index).dropna(), rf) for c in ctrl_rets])
    row["frac_ctrl_beaten"] = float((cs < s_str).mean())
    row["ctrl_sharpe_med"], row["ctrl_sharpe_p95"] = float(np.nanmedian(cs)), float(np.nanpercentile(cs, 95))
    if ctrl2:
        cs2 = np.array([sharpe_ann(c.reindex(ret.index).dropna(), rf) for c in ctrl2])
        row["frac_ctrl2_beaten"] = float((cs2 < s_str).mean())
    row["c1"] = all(crit1(ret, benches[n].reindex(ret.index), idea.dd_idea) for n in names)
    row["c2"] = bool(bs["p_value"] < 0.10)
    row["c3"] = bool(row["frac_ctrl_beaten"] >= 0.90 and row.get("frac_ctrl2_beaten", 1.0) >= 0.90)
    h = halves(ret, b0)
    row.update(h)
    hk = all(half_ok(halves(ret, benches[n].reindex(ret.index)), idea.dd_idea) for n in names)
    row["c5_halves"] = hk
    row["c5"] = hk if loco is None else bool(loco["ok"])
    if loco is not None:
        row.update({k: v for k, v in loco.items() if k != "ok"})
    row.update(cond_extra or {})
    return row


def finalize(rows: list[dict], cap_obs: bool = False) -> None:
    n, var = trials.n_trials(), trials.sharpe_variance()
    for r in rows:
        if "ret" not in r:
            continue
        ret = r.pop("ret")
        d = stats.deflated_sharpe(ret, n, var, rf_on(ret.index))
        r["dsr"], r["n_trials_ledger"], r["sr0_annual"] = d["dsr"], n, d["sr0_annual"]
        r["c4"] = bool(d["dsr"] >= 0.90)
        full = r["c1"] and r["c2"] and r["c3"] and r["c4"] and r["c5"]
        obs = r["c1"] and r["c2"] and r["c3"]
        r["urteil"] = ("bestanden" if full else "beobachten" if obs else "verworfen")
        if cap_obs and r["urteil"] == "bestanden":
            r["urteil"] = "beobachten"


# ======================================================================================
# Ideen
# ======================================================================================

def run_basket(idea: Idea, hyp: str, tickers: list[str], sig_fn, warm: int, tag: str, bench_label: str = "bh_korb"):
    """Sleeve-Korb (Instrumente einzeln, je Sleeve 100 %): Strategie, B&H-Korb, Kontrollen. Gibt Zeile (ohne DSR) zurueck."""
    dfs, strat_parts, bh_parts, gross_parts, ctrl_w, ntr = {}, {}, {}, {}, {}, 0
    for t in tickers:
        df = load_df(t)
        dfs[t] = df
        w = sig_fn(df)
        start = df.index[warm]
        res = run_one(df, t, w)
        bh = run_one(df, t, pd.Series({df.index[warm - 1]: 1.0}))
        strat_parts[t], bh_parts[t] = res.ret.loc[start:], bh.ret.loc[start:]
        gross_parts[t] = res.weights.abs().sum(axis=1).loc[start:]
        ntr += res.n_trades
        ctrl_w[t] = (w.reindex(df.index).to_frame(t), start)
        k = kpis(strat_parts[t], gross_parts[t], res.n_trades)
        kb = kpis(bh_parts[t])
        idea.add_line(f"einzeln:{t}", strat_parts[t], gross_parts[t], res.n_trades,
                      sharpe_bh=kb["sharpe"], cagr_bh=kb["cagr"], maxdd_bh=kb["maxdd"], n_signal_rows=len(w))
        trial(hyp, tag, f"einzeln_{t}", strat_parts[t])
    ret = combine(strat_parts)
    bench = combine(bh_parts)
    g = combine(gross_parts)
    trial(hyp, tag, "korb", ret)
    ctrl = []
    for s in range(N_CTRL):
        parts = {}
        for i, t in enumerate(tickers):
            wdf, start = ctrl_w[t]
            cw = controls.random_exposure_matched(wdf, seed=s * 17 + i)
            parts[t] = run_one(dfs[t], t, cw).ret.loc[start:]
        ctrl.append(combine(parts))
    return ret, g, ntr, bench, ctrl


def idea_ns3() -> list[dict]:
    idea = Idea("H-NS3")
    tick = ["SPY", "QQQ", "IWM", "EFA", "GLD", "EXS1.DE"]
    ret, g, ntr, bench, ctrl = run_basket(idea, "H-NS3", tick, lambda df: sig_ns3(df["Close"]), 200, "connors_cumrsi2")
    row = evaluate(idea, "KORB (Urteil)", ret, g, ntr, {"bh_korb": bench}, ctrl)
    row["ret"] = ret
    return idea.rows + [row]


def idea_ns39() -> list[dict]:
    idea = Idea("H-NS39", dd_idea=False)
    tick = ["SPY", "QQQ", "EFA", "GLD"]
    ret, g, ntr, bench, ctrl = run_basket(idea, "H-NS39", tick,
                                          lambda df: sig_ns39(df["Close"], df["High"], df["Low"]), 21, "elliott_w3_fib")
    row = evaluate(idea, "KORB (Urteil, Kontrolltest)", ret, g, ntr, {"bh_korb": bench}, ctrl)
    row["ret"] = ret
    # Kontrolle: Fib-Fenster [0,15; 0,35] statt [0,382; 0,618] (ein Lauf)
    parts, gp, nt = {}, {}, 0
    for t in tick:
        df = load_df(t)
        w = sig_ns39(df["Close"], df["High"], df["Low"], fib=(0.15, 0.35))
        res = run_one(df, t, w)
        parts[t], gp[t] = res.ret.loc[df.index[21]:], res.weights.abs().sum(axis=1).loc[df.index[21]:]
        nt += res.n_trades
    cret = combine(parts)
    cret = cret.reindex(ret.index).fillna(0.0)
    trial("H-NS39", "elliott_w3_fib", "kontrolle_fenster_015_035", cret)
    rf = rf_on(ret.index)
    cg = combine(gp).reindex(ret.index).fillna(0.0)
    idea.add_line("Kontrolle Fenster 0,15-0,35", cret, cg, nt, sharpe_vs_fib=sharpe_ann(cret, rf) - sharpe_ann(ret, rf))
    row["sharpe_kontrollfenster"] = sharpe_ann(cret, rf)
    row["ret_pro_investiertem_tag_fib"] = float(ret.sub(rf).sum() / max((g > 0.01).sum(), 1))
    row["ret_pro_investiertem_tag_kontrollfenster"] = float(cret.sub(rf).sum() / max((cg > 0.01).sum(), 1))
    return idea.rows + [row]


def idea_ns19() -> list[dict]:
    idea = Idea("H-NS19", dd_idea=True)
    spy, hyg, ief, lqd = (load_df(t) for t in ("SPY", "HYG", "IEF", "LQD"))
    out = []
    for lab, num, hyp_var in (("HYG/IEF", hyg, "hyg_ief"), ("Gegenprobe LQD/IEF", lqd, "lqd_ief_gegenprobe")):
        w = sig_ns19(spy["Close"], num["Close"], ief["Close"])
        first = w.index[0]
        # SPY-Tage ohne Kurs der anderen Reihen entfallen; Handel im SPY-Panel
        res = run_one(spy, "SPY", w)
        pos = spy.index.get_loc(first)
        start = spy.index[pos + 1]
        bh = run_one(spy, "SPY", pd.Series({first: 1.0})).ret.loc[start:]
        ret = res.ret.loc[start:]
        gross = res.weights.abs().sum(axis=1).loc[start:]
        trial("H-NS19", hyp_var, "base", ret)
        yrs = (ret.index[-1] - ret.index[0]).days / 365.25
        n_off = int((w == 0.0).sum())
        if lab == "HYG/IEF":
            wf = w.reindex(spy.index).to_frame("SPY")
            ctrl = []
            for s in range(N_CTRL):
                cw = controls.random_exposure_matched(wf, seed=s)
                ctrl.append(run_one(spy, "SPY", cw).ret.loc[start:])
            row = evaluate(idea, lab, ret, gross, res.n_trades, {"bh_spy": bh}, ctrl,
                           cond_extra={"ausstiege_pro_jahr": n_off / yrs, "ausstiege": n_off})
            row["ret"] = ret
            out.append(row)
        else:
            idea.add_line(lab, ret, gross, res.n_trades, sharpe_bh=sharpe_ann(bh, rf_on(bh.index)), ausstiege=n_off,
                          ausstiege_pro_jahr=n_off / yrs, cagr_bh=cagr(bh), maxdd_bh=maxdd(bh))
    return idea.rows + out


def idea_ns34() -> list[dict]:
    idea = Idea("H-NS34")
    spy, vix = load_df("SPY"), load_df("^VIX")
    out = []
    for hold in (5, 20):
        w = sig_ns34(spy["Close"], vix["Close"], hold)
        res = run_one(spy, "SPY", w)
        start = spy.index[0]
        # Zeitraum: ab erstem Handelstag mit VIX-Kurs (SPY ab 1993-01-29)
        ret = res.ret.loc[start:].iloc[1:]
        gross = res.weights.abs().sum(axis=1).loc[ret.index]
        bh = run_one(spy, "SPY", pd.Series({spy.index[0]: 1.0})).ret.loc[ret.index]
        trial("H-NS34", f"panik_kauf_spy_vix", f"hold_{hold}", ret)
        wf = w.reindex(spy.index).to_frame("SPY")
        ctrl = [run_one(spy, "SPY", controls.random_exposure_matched(wf, seed=s)).ret.loc[ret.index] for s in range(N_CTRL)]
        # Cluster-Auswertung: jede zusammenhaengende investierte Strecke = ein Cluster-Trade
        inv = (res.weights["SPY"].loc[ret.index].abs() > 0.01).to_numpy()
        inv = inv | np.concatenate(([False], inv[:-1]))                # Tag des Verkaufs: Ueber-Nacht-Teil gehoert zum Trade
        seg = np.cumsum(np.diff(np.concatenate(([0], inv.astype(int)))) == 1) * inv
        rf = rf_on(ret.index)
        tr = []
        for c in sorted(set(seg) - {0}):
            m = seg == c
            tr.append({"c": c, "start": ret.index[m][0], "ret": float((1 + ret[m]).prod() - 1),
                       "exc": float((1 + ret[m]).prod() - (1 + rf[m]).prod())})
        tr = pd.DataFrame(tr)
        loco_ok, sh_min, sh_top2 = False, np.nan, np.nan
        sbench = sharpe_ann(bh, rf)
        if len(tr):
            shs = []
            for c in tr["c"]:
                r2 = ret.copy()
                r2[seg == c] = rf[seg == c]
                shs.append(sharpe_ann(r2, rf))
            sh_min = float(np.min(shs))
            best2 = tr.sort_values("exc", ascending=False)["c"].iloc[:2]
            r3 = ret.copy()
            for c in best2:
                r3[seg == c] = rf[seg == c]
            sh_top2 = sharpe_ann(r3, rf)
            loco_ok = bool(sh_min > sbench and sh_top2 > sbench)
            rng = np.random.default_rng(0)
            bm = [rng.choice(tr["exc"].to_numpy(), size=len(tr)).mean() for _ in range(10000)]
            ci = (float(np.percentile(bm, 5)), float(np.percentile(bm, 95)))
        else:
            ci = (np.nan, np.nan)
        n_ev = int(((pd.concat([spy["Close"], vix["Close"]], axis=1).dropna().iloc[:, 0].pct_change() <= -0.03)
                    & (pd.concat([spy["Close"], vix["Close"]], axis=1).dropna().iloc[:, 1] > 30)).sum())
        row = evaluate(idea, f"hold_{hold}", ret, gross, res.n_trades, {"bh_spy": bh}, ctrl,
                       cond_extra={"ereignis_tage": n_ev, "cluster_trades": len(tr), "trade_exc_mean": float(tr["exc"].mean()) if len(tr) else np.nan,
                                   "cluster_ci90_lo": ci[0], "cluster_ci90_hi": ci[1],
                                   "ci_enthaelt_null": bool(ci[0] <= 0 <= ci[1])},
                       loco={"ok": loco_ok, "loco_sharpe_min": sh_min, "loco_sharpe_ohne_top2": sh_top2})
        row["ret"] = ret
        out.append(row)
    return idea.rows + out


def idea_ns25() -> list[dict]:
    idea = Idea("H-NS25")
    u = ["EWG", "EWJ", "EWC", "EWA", "EWZ", "EWH", "EWU", "SPY"]
    panel = load_panel(u, start="1990-01-01").truncate(IS_END)
    assert_before_holdout(panel.close, "NS25-Panel")
    w = sig_ns25(panel.close)
    first = w.index[0]
    res = run_backtest(panel, w, cost=COST, exec_mode="open", rf=rf_on(panel.close.index))
    pos = panel.close.index.get_loc(first)
    start = panel.close.index[pos + 1]
    ret = res.ret.loc[start:]
    gross = res.weights.abs().sum(axis=1).loc[start:]
    trial("H-NS25", "laender_rotation_6m_top2", "base", ret)

    def bt(weights, p=panel):
        return run_backtest(p, weights, cost=COST, exec_mode="open", rf=rf_on(p.close.index)).ret.loc[start:]

    spy_bh = bt(pd.DataFrame({"SPY": [1.0]}, index=[first]))
    mix = bt(pd.DataFrame({"SPY": [0.5]}, index=w.index))
    mk = ma12_own(panel.close)
    mk = mk[mk.index >= first]
    ma_korb = bt(mk)
    xp = load_panel(xsmom.UNIVERSE + xsmom.EXTENSION, start="1996-03-18").truncate(IS_END)
    assert_before_holdout(xp.close, "xsmom-Panel")
    xw = xsmom.weights(xp, mode="long_top")
    xr = run_backtest(xp, xw, cost=COST, exec_mode="open", rf=rf_on(xp.close.index)).ret
    xr = xr.reindex(ret.index).dropna()
    # Kontrollen: (1) Zeitpunkt der Cash-Anteile (random_exposure_matched), (2) Zufallsauswahl 2 aus 8 (random_monthly)
    wfull = w.reindex(panel.close.index)
    c1 = [bt(controls.random_exposure_matched(wfull, seed=s)) for s in range(N_CTRL)]
    c2 = [bt(controls.random_monthly(panel, 2, s, tickers=u)) for s in range(N_CTRL)]
    spy_share = float(res.weights["SPY"].loc[start:].mean() / max(gross.mean(), 1e-9))
    rf = rf_on(ret.index)
    # Zusatz: Anteil Monate, in denen SPY unter den Top-2 ist
    bsorted = dict(sorted({"spy_bh": spy_bh, "spy_bil_50_50": mix}.items(), key=lambda kv: -sharpe_ann(kv[1], rf)))
    row = evaluate(idea, "Top2-6M", ret, gross, res.n_trades, bsorted, c1, ctrl2=c2,
                   cond_extra={"spy_anteil_am_investierten": spy_share,
                               "monate_spy_in_top2": float((w["SPY"] > 0).reindex(w.index).mean())})
    row["ret"] = ret
    for lab, r in (("MA12-Korb (8 Titel, 1/8)", ma_korb), ("xsmom_12_1 long_top5 (17 Laender)", xr), ("SPY/BIL(RF) 50/50", mix), ("SPY B&H", spy_bh)):
        idea.add_line(lab, r, None, np.nan)
    row["sharpe_ma12_korb"], row["cagr_ma12_korb"], row["maxdd_ma12_korb"] = sharpe_ann(ma_korb, rf), cagr(ma_korb), maxdd(ma_korb)
    row["sharpe_xsmom"], row["cagr_xsmom"], row["maxdd_xsmom"] = sharpe_ann(xr, rf_on(xr.index)), cagr(xr), maxdd(xr)
    return idea.rows + [row]


def idea_ns45() -> list[dict]:
    idea = Idea("H-NS45", dd_idea=True)
    panel = load_panel(["SPY", "^GSPC"], start="1990-01-01").truncate(IS_END)
    assert_before_holdout(panel.close, "NS45-Panel")
    base, ov, h = sig_ns45(panel.close)
    first = ov.index[0]
    pos = panel.close.index.get_loc(first)
    start = panel.close.index[pos + 1]

    def bt(weights):
        return run_backtest(panel, weights, cost=COST, exec_mode="open", rf=rf_on(panel.close.index))

    r_ov = bt(ov)
    ret, gross = r_ov.ret.loc[start:], r_ov.weights["SPY"].abs().loc[start:]
    res_ma = bt(base[base.index >= first])
    r_ma = res_ma.ret.loc[start:]
    bh = bt(pd.DataFrame({"SPY": [1.0]}, index=[first])).ret.loc[start:]
    trial("H-NS45", "hurst_dfa_ma12_overlay", "base", ret)
    ctrl = [bt(controls.random_exposure_matched(ov, seed=s)).ret.loc[start:] for s in range(N_CTRL)]
    rf = rf_on(ret.index)
    cs_ma = sharpe_ann(r_ma, rf)
    row = evaluate(idea, "Overlay", ret, gross, r_ov.n_trades, {"ma12": r_ma, "spy_bh": bh}, ctrl,
                   cond_extra={"h_mean": float(h.mean()), "h_std": float(h.std()), "h_min": float(h.min()), "h_max": float(h.max()),
                               "anteil_H_ueber_Schwelle": float((h >= h.expanding().median().shift(1)).mean())})
    row["ret"] = ret
    idea.add_line("reines MA12 (SPY)", r_ma, res_ma.weights["SPY"].abs().loc[start:], res_ma.n_trades)
    idea.add_line("B&H SPY", bh, None, np.nan)
    return idea.rows + [row]


def main() -> None:
    all_rows: list[dict] = []
    for fn, cap in ((idea_ns3, False), (idea_ns19, False), (idea_ns25, False), (idea_ns34, False), (idea_ns39, True), (idea_ns45, False)):
        rows = fn()
        print(fn.__name__, "fertig", flush=True)
        all_rows += [(r, cap) for r in rows]
    # DSR nach Eintrag ALLER Versuche (Register enthaelt jetzt alle H-NS-Laeufe)
    for cap in (False, True):
        finalize([r for r, c in all_rows if c == cap], cap_obs=cap)
    df = pd.DataFrame([r for r, _ in all_rows])
    df.to_csv(OUT, index=False)
    show = df[df["urteil"].notna()][["idee", "zeile", "start", "cagr", "sharpe", "maxdd", "markt_tage", "trades", "p_boot",
                                    "frac_ctrl_beaten", "dsr", "c1", "c2", "c3", "c4", "c5", "urteil"]]
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.float_format", "{:.3f}".format):
        print(show.to_string(index=False))
    print("Register:", trials.n_trials(), "Versuche; H-NS:", sum(trials.n_trials(hypothesis=h) for h in
          ("H-NS3", "H-NS19", "H-NS25", "H-NS34", "H-NS39", "H-NS45")))


if __name__ == "__main__":
    main()
