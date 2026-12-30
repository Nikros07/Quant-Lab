"""H-BW1 (Tageszeit-Drift Gold/EURUSD/USDJPY) und H-BW2 (Tages-Momentum SPY), Vorab-Eintrag in docs/HYPOTHESEN.md.

Regeln stehen dort und werden hier nicht verändert. Holdout: Einstiege ab 2026-09-01 sind gesperrt
(`HOLDOUT_START`); ohne `--open-holdout` bricht jeder Zugriff ab.

Aufruf: python scripts/check_hbw.py <ordner_mit_1h_csv> [--out results/SUMMARY_hbw.md] [--no-ledger]
Erwartete Dateien im Ordner: GC_F_1h.csv, EURUSD_X_1h.csv, JPY_X_1h.csv, SPY_1h.csv (Yahoo, Spalten Open/High/Low/Close).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HOLDOUT_START = pd.Timestamp("2026-09-01", tz="UTC")
COST_BP = 1.2            # Rundlauf, festgelegt vor der Rechnung
TRAIN_MONTHS = 9
T_MIN = 2.5
N_PLACEBO_BW1 = 100
N_PLACEBO_BW2 = 200
N_BOOT = 10000
SYMBOLS = {"GC_F": "Gold", "EURUSD_X": "EURUSD", "JPY_X": "USDJPY"}


# ----------------------------------------------------------------------------- Daten
def lade_1h(pfad: Path, tz_out: str = "UTC") -> pd.DataFrame:
    d = pd.read_csv(pfad, index_col=0)
    d.index = pd.to_datetime(d.index, utc=True).tz_convert(tz_out)
    d = d[["Open", "Close"]].dropna()
    return d[(d.Open > 0) & (d.Close > 0)].sort_index()


def stunden_matrix(d: pd.DataFrame) -> pd.DataFrame:
    """Tage (UTC, Mo-Fr) x Stunde 0..23, Wert = Stundenrendite Close/Open in Basispunkten, NaN = keine Kerze."""
    d = d[d.index.day_of_week < 5].copy()
    d["bp"] = (d.Close / d.Open - 1) * 1e4
    d["tag"] = d.index.normalize()
    d["std"] = d.index.hour
    m = d.pivot_table(index="tag", columns="std", values="bp", aggfunc="first")
    return m.reindex(columns=range(24))


# ----------------------------------------------------------------------------- BW1
def waehle_stunde(train: np.ndarray, t_min: float = T_MIN, min_n: int = 60) -> tuple[int | None, float, float]:
    """Stunde mit größtem |t| im Trainingsblock (Tage x 24). Rückgabe (stunde|None, vorzeichen, t)."""
    n = np.sum(~np.isnan(train), axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        mu = np.nanmean(train, axis=0)
        sd = np.nanstd(train, axis=0, ddof=1)
        t = mu / (sd / np.sqrt(n))
    t = np.where((n >= min_n) & np.isfinite(t), t, np.nan)
    if np.all(np.isnan(t)):
        return None, 0.0, float("nan")
    h = int(np.nanargmax(np.abs(t)))
    if abs(t[h]) < t_min:
        return None, 0.0, float(t[h])
    return h, float(np.sign(mu[h])), float(t[h])


def bw1_trades(m: pd.DataFrame, cost_bp: float = COST_BP, holdout_start: pd.Timestamp = HOLDOUT_START,
               allow_holdout: bool = False) -> pd.DataFrame:
    """Walk-forward: Auswahl je Testmonat nur aus den 9 Monaten davor. Rückgabe: ein Zeile je Trade."""
    tage = pd.DatetimeIndex(m.index)
    if not allow_holdout:
        m = m[tage < holdout_start]
        tage = pd.DatetimeIndex(m.index)
    per = tage.tz_localize(None).to_period("M")
    monate = per.unique().sort_values()
    out = []
    for M in monate:
        if M < monate[0] + TRAIN_MONTHS:
            continue
        tr = m.to_numpy()[(per >= M - TRAIN_MONTHS) & (per < M)]
        h, sgn, t = waehle_stunde(tr)
        if h is None:
            continue
        te = m[per == M]
        for tag, v in te[h].items():
            if np.isnan(v):
                continue
            out.append(dict(monat=str(M), tag=tag, stunde=h, richtung=sgn, t_train=t, brutto_bp=sgn * v, netto_bp=sgn * v - cost_bp))
    return pd.DataFrame(out, columns=["monat", "tag", "stunde", "richtung", "t_train", "brutto_bp", "netto_bp"])


def placebo_matrix(m: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Mischt die vorhandenen Stundenrenditen INNERHALB jedes Tages (zerstört Uhrzeit-Effekte, behält Tagesvolatilität)."""
    a = m.to_numpy().copy()
    for i in range(a.shape[0]):
        ok = np.where(~np.isnan(a[i]))[0]
        a[i, ok] = a[i, rng.permutation(ok)] if len(ok) else a[i, ok]
    return pd.DataFrame(a, index=m.index, columns=m.columns)


# ----------------------------------------------------------------------------- BW2
def bw2_trades(d: pd.DataFrame, cost_bp: float = COST_BP, schwelle: float = 0.001, umgekehrt: bool = False,
               holdout_start: pd.Timestamp = HOLDOUT_START, allow_holdout: bool = False) -> pd.DataFrame:
    """SPY-Stundenkerzen in New-York-Zeit. Signal = erste Kerze (09:30) Schluss / Vortagesschluss - 1; Handel letzte Kerze 15:30."""
    ny = d.copy()
    ny.index = ny.index.tz_convert("America/New_York")
    ny["tag"] = ny.index.normalize().tz_localize(None)
    ny["hm"] = ny.index.strftime("%H:%M")
    tage = sorted(ny.tag.unique())
    rows = []
    prev_close = None
    for tag in tage:
        g = ny[ny.tag == tag]
        first = g[g.hm == "09:30"]
        last = g[g.hm == "15:30"]
        schluss = g.Close.iloc[-1] if len(g) else None
        ok_tag = len(first) == 1 and len(last) == 1 and g.hm.iloc[-1] == "15:30"
        if ok_tag and prev_close is not None:
            sig = first.Close.iloc[0] / prev_close - 1
            eintritt = pd.Timestamp(tag).tz_localize("America/New_York").tz_convert("UTC")
            if allow_holdout or eintritt < holdout_start:
                if abs(sig) >= schwelle:
                    sgn = np.sign(sig) * (-1 if umgekehrt else 1)
                    ret = (last.Close.iloc[0] / last.Open.iloc[0] - 1) * 1e4
                    rows.append(dict(tag=pd.Timestamp(tag), signal=sig, richtung=sgn, brutto_bp=sgn * ret, netto_bp=sgn * ret - cost_bp, ret_bp=ret))
        prev_close = schluss if ok_tag else (schluss if len(g) else prev_close)
    return pd.DataFrame(rows, columns=["tag", "signal", "richtung", "brutto_bp", "netto_bp", "ret_bp"])


# ----------------------------------------------------------------------------- Statistik
def boot_p(x: np.ndarray, n: int = N_BOOT, seed: int = 11) -> float:
    """Einseitiger p-Wert: Anteil der Bootstrap-Mittel <= 0."""
    if len(x) < 2:
        return float("nan")
    rng = np.random.default_rng(seed)
    mm = rng.choice(x, size=(n, len(x)), replace=True).mean(axis=1)
    return float((mm <= 0).mean())


def bewerte(tr: pd.DataFrame, cost_bp: float = COST_BP) -> dict:
    if len(tr) == 0:
        return dict(n=0)
    x = tr.netto_bp.to_numpy()
    mitte = tr.tag.sort_values().iloc[len(tr) // 2]
    h1, h2 = tr[tr.tag < mitte].netto_bp, tr[tr.tag >= mitte].netto_bp
    sd = x.std(ddof=1) if len(x) > 1 else float("nan")
    return dict(n=len(x), netto_mittel=x.mean(), brutto_mittel=tr.brutto_bp.mean(), sd=sd, t=x.mean() / (sd / np.sqrt(len(x))) if sd else float("nan"),
                p=boot_p(x), netto_summe=x.sum(), hälfte1=h1.mean() if len(h1) else float("nan"), hälfte2=h2.mean() if len(h2) else float("nan"),
                netto_doppelt=(tr.brutto_bp - 2 * cost_bp).mean())


def urteil_bw1(b: dict, placebo_geschlagen: int, bonf: int = 3) -> str:
    if b.get("n", 0) == 0:
        return "verworfen (kein Handel: keine Stunde mit |t| >= 2,5)"
    k1 = b["p"] <= 0.05 / bonf
    k2 = b["netto_mittel"] >= 1.0
    k3 = placebo_geschlagen >= 95
    k4 = b["hälfte1"] > 0 and b["hälfte2"] > 0
    k5 = b["netto_doppelt"] > 0
    if k1 and k2 and k3 and k4 and k5:
        return "bestanden (Holdout noch zu)"
    if k1 and k2 and k3:
        return "beobachten"
    return f"verworfen (p {'ok' if k1 else 'nein'}, ≥1 bp {'ok' if k2 else 'nein'}, Placebo {'ok' if k3 else 'nein'}, Hälften {'ok' if k4 else 'nein'}, 2x Kosten {'ok' if k5 else 'nein'})"


def urteil_bw2(b: dict, placebo_geschlagen: int) -> str:
    if b.get("n", 0) == 0:
        return "verworfen (kein Handel)"
    k1 = b["p"] <= 0.05
    k2 = b["netto_mittel"] >= 0.5
    k3 = placebo_geschlagen >= 95 * 2   # von 200
    k4 = b["hälfte1"] > 0 and b["hälfte2"] > 0
    k5 = b["netto_doppelt"] > 0
    if k1 and k2 and k3 and k4 and k5:
        return "bestanden (Holdout noch zu)"
    if k1 and k2 and k3:
        return "beobachten"
    return f"verworfen (p {'ok' if k1 else 'nein'}, ≥0,5 bp {'ok' if k2 else 'nein'}, Placebo {'ok' if k3 else 'nein'}, Hälften {'ok' if k4 else 'nein'}, 2x Kosten {'ok' if k5 else 'nein'})"


def fmt_b(b: dict) -> str:
    if b.get("n", 0) == 0:
        return "keine Trades"
    return (f"{b['n']} Trades, Brutto {b['brutto_mittel']:+.2f} bp, Netto {b['netto_mittel']:+.2f} bp (t {b['t']:.2f}, p {b['p']:.3f}), "
            f"Hälften {b['hälfte1']:+.2f}/{b['hälfte2']:+.2f}, doppelte Kosten {b['netto_doppelt']:+.2f}")


def sharpe_tag(tr: pd.DataFrame) -> float:
    x = tr.netto_bp
    return float(x.mean() / x.std(ddof=1)) if len(x) > 2 and x.std(ddof=1) > 0 else 0.0


# ----------------------------------------------------------------------------- Lauf
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("ordner", type=Path)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--no-ledger", action="store_true")
    ap.add_argument("--open-holdout", action="store_true")
    a = ap.parse_args()
    zeilen = ["# H-BW Ergebnis: Tageszeit-Drift (BW1) und Tages-Momentum (BW2)", "",
              f"Kosten {COST_BP} bp Rundlauf, Holdout ab {HOLDOUT_START:%Y-%m-%d} {'GEÖFFNET' if a.open_holdout else 'versiegelt'}.", ""]
    ledger = []

    zeilen += ["## H-BW1 Tageszeit-Drift (Walk-forward, 9 Monate Training, |t| ≥ 2,5)", ""]
    pooled = []
    for i, (fn, name) in enumerate(SYMBOLS.items()):
        m = stunden_matrix(lade_1h(a.ordner / f"{fn}_1h.csv"))
        tr = bw1_trades(m, allow_holdout=a.open_holdout)
        b = bewerte(tr)
        rng = np.random.default_rng(100 + i)
        if len(tr):
            summen = []
            for _ in range(N_PLACEBO_BW1):
                p = bw1_trades(placebo_matrix(m, rng), allow_holdout=a.open_holdout)
                summen.append(p.netto_bp.sum() if len(p) else 0.0)
            geschlagen = int(np.sum(np.array(summen) < tr.netto_bp.sum()))
        else:
            geschlagen = 0
        zeilen += [f"**{name}** ({m.index.min():%Y-%m-%d} bis {m.index.max():%Y-%m-%d}, {len(m)} Tage): {fmt_b(b)}; Placebos geschlagen: {geschlagen}/{N_PLACEBO_BW1}",
                   f"  Urteil: **{urteil_bw1(b, geschlagen)}**"]
        if len(tr):
            wahl = tr.groupby("monat").agg(stunde=("stunde", "first"), richtung=("richtung", "first"), t=("t_train", "first"))
            zeilen += ["  gewählte Stunden (UTC) je Monat: " + ", ".join(f"{k}: {int(r.stunde):02d}h {'+' if r.richtung > 0 else '-'}" for k, r in wahl.iterrows())]
        zeilen += [""]
        pooled.append(tr)
        ledger.append(("H-BW1", f"stundendrift_{name}", "walkforward9m", sharpe_tag(tr), len(tr)))
    pool = pd.concat(pooled) if pooled else pd.DataFrame()
    if len(pool):
        zeilen += [f"Gepoolt (nur beschreibend): {fmt_b(bewerte(pool))}", ""]

    zeilen += ["## H-BW2 Tages-Momentum SPY (Signal erste Stunde + Overnight, Handel 15:30–16:00 New York, Schwelle 0,1 %)", ""]
    d = lade_1h(a.ordner / "SPY_1h.csv")
    tr = bw2_trades(d, allow_holdout=a.open_holdout)
    b = bewerte(tr)
    rng = np.random.default_rng(7)
    if len(tr):
        summen = []
        for _ in range(N_PLACEBO_BW2):
            s = rng.choice([-1.0, 1.0], size=len(tr))
            summen.append((s * tr.ret_bp.to_numpy() - COST_BP).sum())
        geschlagen = int(np.sum(np.array(summen) < tr.netto_bp.sum()))
    else:
        geschlagen = 0
    zeilen += [f"**Normal**: {fmt_b(b)}; Placebos geschlagen: {geschlagen}/{N_PLACEBO_BW2}", f"  Urteil: **{urteil_bw2(b, geschlagen)}**", ""]
    ledger.append(("H-BW2", "tagesmomentum_spy", "normal", sharpe_tag(tr), len(tr)))
    tr_u = bw2_trades(d, umgekehrt=True, allow_holdout=a.open_holdout)
    zeilen += [f"**Umgekehrt** (Gegenprobe, zählt als Trial): {fmt_b(bewerte(tr_u))}", ""]
    ledger.append(("H-BW2", "tagesmomentum_spy", "umgekehrt", sharpe_tag(tr_u), len(tr_u)))

    text = "\n".join(zeilen)
    print(text)
    if a.out:
        a.out.write_text(text, encoding="utf-8")
    if not a.no_ledger:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from qlab.trials import record_trial
        for h, s, v, sh, n in ledger:
            record_trial(h, s, v, sh, n, "check_hbw 2026-12-30")


if __name__ == "__main__":
    main()
