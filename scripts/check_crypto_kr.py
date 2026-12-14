"""Prüfblock KR (H-KR1 bis H-KR5): langfristige Krypto-Regeln auf Coin-Metrics-Daten bis 2022-12-31.

Vorab festgelegt in docs/HYPOTHESEN.md (Commit c3fb985), bevor dieses Skript lief.

Daten: Coin Metrics Community-CSV (github.com/coinmetrics/data, raw.githubusercontent.com), Spalten
PriceUSD (Referenzkurs Tagesende UTC), CapMVRVCur, CapMrktCurUSD. Alles nach HOLDOUT_END wird beim Laden
hart abgeschnitten (Holdout ab 2023 bleibt zu).

Ausführung: Panel mit open == close, Engine `close_next` -> Signal mit Kurs t, Handel zum Kurs t+1.
On-Chain-Werte (MVRV, Marktkapitalisierung) zusätzlich einen Tag verzögert.

Aufruf:  .venv/bin/python scripts/check_crypto_kr.py [--no-record] [--n-ctrl 100]
"""
from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from qlab import controls, engine, metrics, stats, trials  # noqa: E402
from qlab.data import Panel, risk_free_daily  # noqa: E402

HOLDOUT_END = pd.Timestamp("2022-12-31")
CACHE = ROOT / "data_cache" / "coinmetrics"
CM_URL = "https://raw.githubusercontent.com/coinmetrics/data/master/csv/{coin}.csv"
COLS = ("PriceUSD", "CapMVRVCur", "CapMrktCurUSD")
UNIVERSE = ("btc", "eth", "xrp", "ltc", "bch", "ada", "xlm", "neo", "xem", "dash", "eos", "etc", "xmr",
            "trx", "bnb", "doge", "link")
LOOKBACKS = (20, 50, 100, 200)
HALVINGS = (pd.Timestamp("2012-11-28"), pd.Timestamp("2016-07-09"), pd.Timestamp("2020-05-11"),
            pd.Timestamp("2024-04-20"))   # 2024: aus Blockhöhe Monate vorher absehbar; im Fenster ohne Wirkung
WIN_A = ("2016-06-01", "2022-12-31")
WIN_B = ("2011-06-01", "2022-12-31")
BASE_BPS, STRESS_BPS = 20.0, 50.0


# ----------------------------------------------------------------------------------------------- Daten
class KRPanel(Panel):
    """Panel (open == close) plus On-Chain-Matrizen; truncate schneidet alles mit ab (Kausalitätstest)."""

    def __init__(self, close: pd.DataFrame, mvrv: pd.DataFrame, cap: pd.DataFrame):
        super().__init__(close.copy(), close)
        self.mvrv = mvrv
        self.cap = cap

    def truncate(self, end) -> "KRPanel":
        end = pd.Timestamp(end)
        return KRPanel(self.close.loc[:end], self.mvrv.loc[:end], self.cap.loc[:end])


def load_coin(coin: str, refresh: bool = False) -> pd.DataFrame:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{coin}.csv"
    if refresh or not path.exists():
        import requests
        r = requests.get(CM_URL.format(coin=coin), timeout=120)
        r.raise_for_status()
        path.write_bytes(r.content)
    df = pd.read_csv(path, usecols=lambda c: c == "time" or c in COLS)
    df["time"] = pd.to_datetime(df["time"])
    df = df.set_index("time").sort_index()
    for c in COLS:
        if c not in df:
            df[c] = np.nan
    return cut_holdout(df[list(COLS)])


def cut_holdout(df: pd.DataFrame) -> pd.DataFrame:
    return df.loc[:HOLDOUT_END]


def load_kr_panel(coins=UNIVERSE) -> KRPanel:
    raw = {c: load_coin(c) for c in coins}
    idx = pd.date_range(min(d.index.min() for d in raw.values()), HOLDOUT_END, freq="D")
    close = pd.DataFrame({c: raw[c]["PriceUSD"].reindex(idx) for c in coins})
    close = close.where(close > 0)
    mvrv = pd.DataFrame({c: raw[c]["CapMVRVCur"].reindex(idx) for c in coins})
    cap = pd.DataFrame({c: raw[c]["CapMrktCurUSD"].reindex(idx) for c in coins})
    return KRPanel(close, mvrv, cap)


def rf_calendar(idx: pd.DatetimeIndex) -> pd.Series:
    """French-RF (Börsentage) auf Kalendertage umgerechnet: gleicher Jahreszins, 365 Sätze pro Jahr."""
    bdays = pd.bdate_range(idx.min(), idx.max())
    rf_b = risk_free_daily(bdays)
    rf_cal = rf_b.reindex(idx).ffill().fillna(0.0)
    return (1.0 + rf_cal) ** (252.0 / 365.0) - 1.0


# ----------------------------------------------------------------------------------------------- Signale
def ens_vote(c: pd.Series, lookbacks=LOOKBACKS) -> pd.Series:
    """Anteil der SMA-Regeln mit Close > SMA_n (inkl. Close t); 0, solange die längste SMA fehlt."""
    votes = sum((c > c.rolling(n).mean()).astype(float) for n in lookbacks) / len(lookbacks)
    ready = c.rolling(max(lookbacks)).mean().notna()
    return votes.where(ready, 0.0)


def mvrv_out_state(mvrv: pd.Series, q_hi: float = 0.95, min_hist: int = 730) -> pd.Series:
    """True = 'raus' (überhitzt). Einstieg in 'raus' bei MVRV >= expandierendem q_hi-Quantil,
    zurück bei MVRV <= expandierendem Median. MVRV wird um einen Tag verzögert (Veröffentlichung)."""
    m = mvrv.shift(1)
    hi = m.expanding(min_periods=min_hist).quantile(q_hi)
    med = m.expanding(min_periods=min_hist).median()
    out = np.zeros(len(m), dtype=bool)
    state = False
    mv, h, md = m.to_numpy(), hi.to_numpy(), med.to_numpy()
    for i in range(len(m)):
        if np.isfinite(mv[i]) and np.isfinite(h[i]):
            if not state and mv[i] >= h[i]:
                state = True
            elif state and mv[i] <= md[i]:
                state = False
        out[i] = state
    return pd.Series(out, index=m.index)


def halving_window(idx: pd.DatetimeIndex, before: int = 365, after: int = 540) -> pd.Series:
    inside = np.zeros(len(idx), dtype=bool)
    for h in HALVINGS:
        inside |= (idx >= h - pd.Timedelta(days=before)) & (idx <= h + pd.Timedelta(days=after))
    return pd.Series(inside, index=idx)


def vol_scale(c: pd.Series, target: float = 0.40, window: int = 30) -> pd.Series:
    sig = np.log(c).diff().rolling(window).std() * np.sqrt(365.0)
    return (target / sig).clip(upper=1.0).fillna(0.0)


def _frame(panel: Panel, cols) -> pd.DataFrame:
    return pd.DataFrame(0.0, index=panel.close.index, columns=list(cols))


def w_buyhold(panel, coins, monthly: bool = True) -> pd.DataFrame:
    """Gleichgewicht (je Coin 1/len), Rebalancing am Monatsende (Kalender), erste Zeile sobald alle Kurse da."""
    px = panel.close[list(coins)]
    ok = px.notna().all(axis=1)
    out = pd.DataFrame(np.nan, index=px.index, columns=list(coins))
    me = pd.Series(px.index.is_month_end, index=px.index)
    first = ok.idxmax() if ok.any() else None
    rows = (me & ok) if monthly else pd.Series(False, index=px.index)
    if first is not None:
        rows.loc[first] = True
    out.loc[rows] = 1.0 / len(coins)
    return out


def w_ensemble(panel, coins=("btc",)) -> pd.DataFrame:
    out = _frame(panel, coins)
    for c in coins:
        out[c] = ens_vote(panel.close[c]) / len(coins)
    return out


def w_mvrv_gate(panel) -> pd.DataFrame:
    out = _frame(panel, ["btc"])
    gate = ~mvrv_out_state(panel.mvrv["btc"])
    out["btc"] = gate.astype(float).where(panel.close["btc"].notna(), 0.0)
    return out


def w_ens_x_mvrv(panel) -> pd.DataFrame:
    out = w_ensemble(panel, ("btc",))
    out["btc"] = out["btc"] * (~mvrv_out_state(panel.mvrv["btc"])).astype(float)
    return out


def w_halving(panel) -> pd.DataFrame:
    out = _frame(panel, ["btc"])
    out["btc"] = halving_window(panel.close.index).astype(float).where(panel.close["btc"].notna(), 0.0)
    return out


def w_ens_x_halving(panel) -> pd.DataFrame:
    out = w_ensemble(panel, ("btc",))
    out["btc"] = out["btc"] * halving_window(panel.close.index).astype(float)
    return out


def w_ens_voltarget(panel, coins=("btc", "eth"), target: float = 0.40) -> pd.DataFrame:
    out = _frame(panel, coins)
    for c in coins:
        out[c] = ens_vote(panel.close[c]) * vol_scale(panel.close[c], target) / len(coins)
    return out


def w_rotation(panel, lookback: int = 60, coins=("btc", "eth")) -> pd.DataFrame:
    """Sonntags: 100 % in den Coin mit höherer lookback-Rendite, wenn > 0, sonst Cash. Andere Tage: keine Zeile."""
    px = panel.close[list(coins)]
    mom = px / px.shift(lookback) - 1.0
    out = pd.DataFrame(np.nan, index=px.index, columns=list(coins))
    sundays = px.index[px.index.day_of_week == 6]
    for d in sundays:
        m = mom.loc[d]
        if m.isna().all():
            continue
        row = pd.Series(0.0, index=list(coins))
        best = m.idxmax()
        if m[best] > 0:
            row[best] = 1.0
        out.loc[d] = row
    return out


def top10_members(panel, k: int = 10, min_hist: int = 90) -> pd.DataFrame:
    """Monatsende-Auswahl (Marktkap. des Vortags, mind. min_hist Kurstage), vorwärts gültig bis zum nächsten Monatsende."""
    cap = panel.cap.shift(1)
    hist = panel.close.notna().cumsum()
    sel = pd.DataFrame(np.nan, index=panel.close.index, columns=panel.close.columns)
    for d in panel.close.index[panel.close.index.is_month_end]:
        elig = cap.loc[d].where((hist.loc[d] >= min_hist) & panel.close.loc[d].notna()).dropna()
        if len(elig) == 0:
            continue
        top = elig.sort_values(ascending=False).index[:k]
        sel.loc[d] = 0.0
        sel.loc[d, top] = 1.0
    return sel.ffill().fillna(0.0)


def w_top10_trend(panel, k: int = 10) -> pd.DataFrame:
    mem = top10_members(panel, k)
    votes = pd.DataFrame({c: ens_vote(panel.close[c]) for c in panel.close.columns})
    w = (mem * votes / k).where(panel.close.notna(), 0.0)
    out = pd.DataFrame(np.nan, index=w.index, columns=w.columns)
    sun = w.index.day_of_week == 6
    out.loc[sun] = w.loc[sun]
    return out


def w_top10_bh(panel, k: int = 10) -> pd.DataFrame:
    mem = top10_members(panel, k)
    w = (mem / k).where(panel.close.notna(), 0.0)
    out = pd.DataFrame(np.nan, index=w.index, columns=w.columns)
    me = w.index.is_month_end
    out.loc[me] = w.loc[me]
    return out


# ----------------------------------------------------------------------------------------------- Lauf
def backtest(panel, w, window, bps=BASE_BPS, rf=None):
    cols = [c for c in w.columns if w[c].fillna(0).abs().sum() > 0] or list(w.columns[:1])
    sub = Panel(panel.close[cols].copy(), panel.close[cols])
    tgt = w[cols]
    tgt = tgt[tgt.notna().any(axis=1)]
    # Letztes Ziel vor Fensterbeginn gilt ab dem ersten Fenstertag (sonst startet Buy&Hold erst beim nächsten Signal)
    s0 = pd.Timestamp(window[0])
    before = tgt.loc[:s0 - pd.Timedelta(days=1)]
    if len(before) and s0 not in tgt.index:
        tgt = pd.concat([tgt, before.iloc[[-1]].set_axis([s0])]).sort_index()
    return engine.run_backtest(sub, tgt, engine.CostModel(default_bps=bps), exec_mode="close_next", rf=rf,
                               start=window[0], end=window[1])


def evaluate(name, hyp, panel, wfn, window, r1fn, r2fn, rf, n_ctrl, record, dsr_ctx, out_rows, ret_cols):
    w = wfn(panel)
    res = backtest(panel, w, window, rf=rf)
    res50 = backtest(panel, w, window, STRESS_BPS, rf=rf)
    r1 = backtest(panel, r1fn(panel), window, rf=rf)
    r2 = backtest(panel, r2fn(panel), window, rf=rf)
    first = max(r1.ret.index[0], res.ret.index[0])
    ret, rfw = res.ret.loc[first:], res.rf.loc[first:]
    s = metrics.summarize(ret, rfw, res.turnover.loc[first:], res.cost.loc[first:], exposure=res.gross_exposure.loc[first:])
    s50 = metrics.summarize(res50.ret.loc[first:], rfw)
    s1 = metrics.summarize(r1.ret.loc[first:], rfw)
    s2 = metrics.summarize(r2.ret.loc[first:], rfw)
    boot = stats.bootstrap_sharpe_diff(ret, r2.ret.loc[first:], rf=rfw, n_boot=2000)
    sr_daily = float((ret - rfw).mean() / (ret - rfw).std(ddof=1))
    if record:
        trials.record_trial(hyp, name, f"{window[0][:4]}-{window[1][:4]}", sr_daily, len(ret), "check_crypto_kr")
    c1 = s["sharpe"] >= s2["sharpe"] + 0.10 and s["sharpe"] > s1["sharpe"]
    c2 = boot["p_value"] < 0.10
    c3 = s["max_dd"] - s1["max_dd"] >= 0.20
    c4 = s50["sharpe"] > s1["sharpe"]
    # Zufalls-Kontrollen nur, wenn (1)-(4) halten (sonst ist das Urteil schon "verworfen")
    c5, ctrl_share = None, np.nan
    if c1 and c2 and c3 and c4 and n_ctrl > 0:
        wfull = w.reindex(panel.close.index)
        beats = 0
        for seed in range(n_ctrl):
            cw = controls.random_exposure_matched(wfull, seed)
            cr = backtest(panel, cw, window, rf=rf).ret.loc[first:]
            beats += metrics.summarize(cr, rfw)["sharpe"] < s["sharpe"]
        ctrl_share = beats / n_ctrl
        c5 = ctrl_share >= 0.90
    n_tr = trials.n_trials() if record else dsr_ctx["n"]
    var_tr = trials.sharpe_variance() if record else dsr_ctx["var"]
    dsr = stats.deflated_sharpe(ret, n_tr, var_tr, rf=rfw)["dsr"]
    c6 = dsr >= 0.90
    if all([c1, c2, c3, c4, bool(c5), c6]):
        verdict = "bestanden"
    elif all([c1, c2, c3, c4, bool(c5)]):
        verdict = "beobachten"
    else:
        verdict = "verworfen"
    if hyp == "H-KR2" and verdict == "bestanden":
        verdict = "beobachten (Regel H-KR2: höchstens beobachten)"
    # Halbzeit-Sharpe (beschreibend)
    mid = ret.index[len(ret) // 2]
    h1 = metrics.summarize(ret.loc[:mid], rfw.loc[:mid])["sharpe"]
    h2 = metrics.summarize(ret.loc[mid:], rfw.loc[mid:])["sharpe"]
    h1r2 = metrics.summarize(r2.ret.loc[first:mid], rfw.loc[:mid])["sharpe"]
    h2r2 = metrics.summarize(r2.ret.loc[mid:], rfw.loc[mid:])["sharpe"]
    out_rows.append(dict(
        hypothese=hyp, regel=name, fenster=f"{first.date()}..{ret.index[-1].date()}",
        cagr=s["cagr"], vol=s["vol"], sharpe=s["sharpe"], max_dd=s["max_dd"], umschlag_j=s.get("turnover_per_year"),
        kosten_j=s.get("cost_drag_per_year"), investiert=s.get("avg_gross"), sharpe_50bp=s50["sharpe"],
        r1_cagr=s1["cagr"], r1_sharpe=s1["sharpe"], r1_max_dd=s1["max_dd"],
        r2_cagr=s2["cagr"], r2_sharpe=s2["sharpe"], r2_max_dd=s2["max_dd"],
        d_sharpe_r2=boot["sharpe_diff"], p_boot=boot["p_value"], ci90_lo=boot["ci90"][0], ci90_hi=boot["ci90"][1],
        halbzeit1=h1, halbzeit2=h2, r2_halbzeit1=h1r2, r2_halbzeit2=h2r2,
        ctrl_anteil=ctrl_share, dsr=dsr, n_versuche=n_tr,
        k1=c1, k2=c2, k3=c3, k4=c4, k5=c5, k6=c6, urteil=verdict))
    ret_cols[f"{hyp}:{name}:{first.year}"] = ret
    return out_rows[-1]


def specs():
    btc = ("btc",)
    bh_btc = lambda p: w_buyhold(p, btc)
    ens_btc = lambda p: w_ensemble(p, btc)
    bh_2 = lambda p: w_buyhold(p, ("btc", "eth"))
    ens_2 = lambda p: w_ensemble(p, ("btc", "eth"))
    return [
        ("H-KR1", "mvrv_gate", w_mvrv_gate, WIN_B, bh_btc, ens_btc),
        ("H-KR1", "ens_x_mvrv", w_ens_x_mvrv, WIN_B, bh_btc, ens_btc),
        ("H-KR1", "mvrv_gate", w_mvrv_gate, WIN_A, bh_btc, ens_btc),
        ("H-KR1", "ens_x_mvrv", w_ens_x_mvrv, WIN_A, bh_btc, ens_btc),
        ("H-KR2", "halving_window", w_halving, WIN_B, bh_btc, ens_btc),
        ("H-KR2", "ens_x_halving", w_ens_x_halving, WIN_B, bh_btc, ens_btc),
        ("H-KR3", "ens_voltarget", lambda p: w_ens_voltarget(p, ("btc", "eth")), WIN_A, bh_2, ens_2),
        ("H-KR3", "ens_voltarget_btc", lambda p: w_ens_voltarget(p, btc), WIN_B, bh_btc, ens_btc),
        ("H-KR4", "rot60", lambda p: w_rotation(p, 60), WIN_A, bh_2, ens_2),
        ("H-KR5", "top10_trend", w_top10_trend, WIN_A, w_top10_bh, ens_2),
    ]


def robustness(panel, rf):
    """Nur berichtet, keine Auswahl: Rotation 30/90/120, Top-10-Korb gegen BTC/ETH-Ensemble direkt."""
    rows = []
    for lb in (30, 90, 120):
        res = backtest(panel, w_rotation(panel, lb), WIN_A, rf=rf)
        s = metrics.summarize(res.ret, res.rf)
        rows.append(dict(regel=f"rot{lb}", cagr=s["cagr"], sharpe=s["sharpe"], max_dd=s["max_dd"]))
    for nm, fn, win in (("bh_btc_A", lambda p: w_buyhold(p, ("btc",)), WIN_A),
                        ("bh_btc_eth_A", lambda p: w_buyhold(p, ("btc", "eth")), WIN_A),
                        ("ens_btc_eth_A", lambda p: w_ensemble(p, ("btc", "eth")), WIN_A),
                        ("bh_top10_A", w_top10_bh, WIN_A), ("bh_btc_B", lambda p: w_buyhold(p, ("btc",)), WIN_B),
                        ("ens_btc_B", lambda p: w_ensemble(p, ("btc",)), WIN_B)):
        res = backtest(panel, fn(panel), win, rf=rf)
        s = metrics.summarize(res.ret, res.rf)
        rows.append(dict(regel=nm, cagr=s["cagr"], sharpe=s["sharpe"], max_dd=s["max_dd"]))
    return pd.DataFrame(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-record", action="store_true")
    ap.add_argument("--n-ctrl", type=int, default=100)
    ap.add_argument("--out", default=str(ROOT / "results"))
    a = ap.parse_args(argv)
    panel = load_kr_panel()
    assert panel.close.index.max() <= HOLDOUT_END
    rf = rf_calendar(panel.close.index)
    # Kausalität aller Regeln (abgeschnittene Daten liefern dieselben Gewichte)
    viol = {}
    for hyp, name, fn, *_ in specs():
        v = engine.check_causality(fn, panel, n_cuts=4)
        if v:
            viol[name] = v
    if viol:
        raise SystemExit(f"Kausalitätsverletzung: {viol}")
    dsr_ctx = {"n": trials.n_trials() + len(specs()), "var": trials.sharpe_variance()}
    rows, ret_cols = [], {}
    for hyp, name, fn, win, r1, r2 in specs():
        r = evaluate(name, hyp, panel, fn, win, r1, r2, rf, a.n_ctrl, not a.no_record, dsr_ctx, rows, ret_cols)
        print(f"{hyp} {name:18s} {r['fenster']}: CAGR {r['cagr']:.1%} Sharpe {r['sharpe']:.2f} MaxDD {r['max_dd']:.1%}"
              f" | R1 {r['r1_sharpe']:.2f}/{r['r1_max_dd']:.1%} R2 {r['r2_sharpe']:.2f}/{r['r2_max_dd']:.1%}"
              f" | dSR {r['d_sharpe_r2']:+.2f} p {r['p_boot']:.2f} DSR {r['dsr']:.2f} -> {r['urteil']}")
    out = Path(a.out)
    pd.DataFrame(rows).to_csv(out / "HKR_ergebnisse.csv", index=False)
    rob = robustness(panel, rf)
    rob.to_csv(out / "HKR_robustheit.csv", index=False)
    print(rob.to_string(index=False))
    pd.DataFrame(ret_cols).to_csv(out / "HKR_renditen.csv")


if __name__ == "__main__":
    main()
