"""5-min-Backtest der Cloud-Papierkonten (H-GA3): gleicher Motor wie live, Kerzen aus MT5, Kosten wie im Papierkonto.

Messgröße: Netto-R je Signal-Trade (alle Signale des Motors, gepoolt über die Symbole). Die Kontoregeln (FTMO-Grenzen, Tagesbudget)
werden nicht nachgebildet. Spread pauschal je Symbol (config.json) plus Gebühr je Lot, Risiko 50 USD.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "deploy" / "papier-ig"))
from igpaper.__main__ import load_config, make_params, make_rules  # noqa: E402
from igpaper.engine import run  # noqa: E402

RISK_USD = 50.0
CLOSED = ("Stopp", "Ziel", "Zeit", "Schluss")


# ----------------------------------------------------------------------------------------------------------------------
# MT5-Zeit
# ----------------------------------------------------------------------------------------------------------------------
def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    d = pd.Timestamp(year=year, month=month, day=1)
    d += pd.Timedelta(days=(weekday - d.weekday()) % 7)
    return d + pd.Timedelta(weeks=n - 1)


def server_offset_hours(ts_server: pd.Timestamp) -> int:
    """MetaQuotes-Server: GMT+2, im US-Sommer GMT+3 (US-Sommerzeit: 2. Sonntag im März bis 1. Sonntag im November, auf den Tag genau)."""
    y = ts_server.year
    start, end = _nth_weekday(y, 3, 6, 2), _nth_weekday(y, 11, 6, 1)
    return 3 if start <= ts_server.normalize() < end else 2


def server_epoch_to_utc(epoch: np.ndarray) -> pd.DatetimeIndex:
    """Rohwert `time` aus MT5 (Server-Wanduhr als Epoche) in UTC. Je Tag ein Versatz; Fehler am Umstellungstag sind auf wenige Stunden begrenzt."""
    naive = pd.to_datetime(np.asarray(epoch, dtype="int64"), unit="s")
    days = pd.Series(naive).dt.normalize()
    off = {d: server_offset_hours(d) for d in days.unique()}
    h = days.map(off).to_numpy()
    return pd.DatetimeIndex(naive - pd.to_timedelta(h, unit="h")).tz_localize("UTC")


def load_mt5_csv(path: Path, zero_volume: bool = False) -> pd.DataFrame:
    d = pd.read_csv(path)
    idx = server_epoch_to_utc(d["time_server_epoch"].to_numpy())
    out = pd.DataFrame({"open": d["open"].to_numpy(float), "high": d["high"].to_numpy(float), "low": d["low"].to_numpy(float),
                        "close": d["close"].to_numpy(float),
                        "volume": 0.0 if zero_volume else d["tick_volume"].to_numpy(float)}, index=idx)
    out = out[~out.index.duplicated(keep="last")].sort_index()
    return out


def alignment_check(mt5_5m: pd.DataFrame, yahoo_1h: pd.DataFrame, shifts=range(-3, 4)) -> dict[int, float]:
    """Korrelation der Stunden-Renditen MT5 (auf 1h aggregiert, um `s` Stunden verschoben) gegen Yahoo 1h. Bestes s sollte 0 sein."""
    h = mt5_5m["close"].resample("1h", label="left", closed="left").last().dropna()
    y = yahoo_1h["close"].copy()
    y.index = pd.DatetimeIndex(y.index).tz_convert("UTC") if y.index.tz is not None else pd.DatetimeIndex(y.index).tz_localize("UTC")
    ry = y.pct_change().dropna()
    out = {}
    for s in shifts:
        rh = h.shift(freq=pd.Timedelta(hours=s)).pct_change().dropna()
        j = ry.index.intersection(rh.index)
        out[s] = float(np.corrcoef(ry.loc[j], rh.loc[j])[0, 1]) if len(j) > 200 else float("nan")
    return out


# ----------------------------------------------------------------------------------------------------------------------
# Trades und R
# ----------------------------------------------------------------------------------------------------------------------
def account_trades(df5: pd.DataFrame, sym: str, variant: str, overrides: dict | None, cfg: dict | None = None) -> pd.DataFrame:
    cfg = cfg or load_config()
    rules = make_rules(cfg)
    p = make_params(cfg, sym, variant, rules, overrides)
    tr, _ = run(df5, p)
    sc = cfg["symbols"][sym]
    rows = []
    for t in tr:
        if t["why"] not in CLOSED or not np.isfinite(t["entry"]) or t["exit"] is None:
            continue
        rows.append((sym, t["entry_time"], t["dir"], t["entry"], t["exit"], t["dist"], p.pv_at(t["entry"]), sc["spread"], t["why"]))
    d = pd.DataFrame(rows, columns=["sym", "entry_time", "dir", "entry", "exit", "dist", "pv", "spread", "why"])
    if len(d):
        d["entry_time"] = pd.to_datetime(d["entry_time"], utc=True)
    return d


def net_r(tr: pd.DataFrame, comm_lot: float = 5.0, spread_mult: float = 1.0) -> pd.Series:
    """Lots = Risiko / ((Stop + Spread) x Geldwert + Gebühr); PnL = Lots x ((Bewegung - Spread) x Geldwert - Gebühr); R = PnL / Risiko."""
    if len(tr) == 0:
        return pd.Series(dtype=float)
    sp = tr["spread"].to_numpy(float) * spread_mult
    pv = tr["pv"].to_numpy(float)
    dist = tr["dist"].to_numpy(float)
    move = (tr["exit"].to_numpy(float) - tr["entry"].to_numpy(float)) * tr["dir"].to_numpy(float)
    lots = RISK_USD / ((dist + sp) * pv + comm_lot)
    return pd.Series(lots * ((move - sp) * pv - comm_lot) / RISK_USD, index=tr.index)


# ----------------------------------------------------------------------------------------------------------------------
# Statistik
# ----------------------------------------------------------------------------------------------------------------------
def week_bootstrap_p(r: pd.Series, times: pd.Series, n_boot: int = 10_000, seed: int = 0) -> float:
    """Einseitiger p-Wert für Mittel-R <= 0 per Block-Bootstrap über Kalenderwochen (Trades derselben Woche bleiben zusammen).

    Das Mittel wird um sein Stichprobenmittel zentriert (Nullverteilung), p = Anteil der Ziehungen mit Mittel >= beobachtetem Mittel.
    """
    if len(r) < 10:
        return float("nan")
    wk = pd.Series(times.dt.strftime("%G-%V").to_numpy(), index=r.index)
    g = r.groupby(wk)
    s, n = g.sum().to_numpy(), g.size().to_numpy().astype(float)
    obs = r.mean()
    rng = np.random.default_rng(seed)
    k = len(s)
    # zentrierte Wochensummen: jede Woche um n_w * obs verschoben, so hat die Nullverteilung Mittel 0
    sc = s - n * obs
    idx = rng.integers(0, k, size=(n_boot, k))
    m = sc[idx].sum(axis=1) / n[idx].sum(axis=1)
    return float((m >= obs).mean())


def summarize(tr: pd.DataFrame, comm_lot: float = 5.0) -> dict:
    r = net_r(tr, comm_lot)
    r2 = net_r(tr, comm_lot, spread_mult=2.0)
    if len(r) == 0:
        return {"n": 0}
    t = tr["entry_time"]
    years = {int(y): float(r[t.dt.year == y].mean()) for y in sorted(t.dt.year.unique())}
    mid = t.min() + (t.max() - t.min()) / 2
    return {"n": int(len(r)), "mean": float(r.mean()), "sd": float(r.std(ddof=1)), "hit": float((r > 0).mean()),
            "mean_2x": float(r2.mean()), "years": years, "half1": float(r[t < mid].mean()), "half2": float(r[t >= mid].mean()),
            "p": week_bootstrap_p(r, t)}


def verdict(s: dict, coin_means: list[float], n_accounts: int = 16, alpha: float = 0.05, min_trades: int = 300) -> dict:
    """Kriterien H-GA3 (vorab festgelegt)."""
    if s.get("n", 0) == 0:
        return {"ok": False, "crit": {}, "label": "keine Trades"}
    pct = float(np.mean([s["mean"] > c for c in coin_means]) * 100) if coin_means else float("nan")
    yrs = list(s["years"].values())
    pos_years = sum(1 for v in yrs if v > 0)
    c = {
        "1_n_und_R": s["n"] >= min_trades and s["mean"] >= 0.10,
        "2_p": math.isfinite(s["p"]) and s["p"] <= alpha / n_accounts,
        "3_muenzwurf": pct >= 95,
        "4_doppelter_spread": s["mean_2x"] > 0,
        "5_jahre": pos_years >= 4 if len(yrs) >= 6 else pos_years >= math.ceil(len(yrs) * 4 / 6),
        "6_haelften": s["half1"] > 0 and s["half2"] > 0,
    }
    if all(c.values()):
        label = "VORTEIL (Backtest)"
    elif c["1_n_und_R"] and c["3_muenzwurf"] and c["4_doppelter_spread"]:
        label = "beobachten"
    else:
        label = "kein Vorteil belegt"
    return {"ok": all(c.values()), "crit": c, "pct_coin": pct, "label": label}
