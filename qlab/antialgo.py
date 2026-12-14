"""Signale der Anti-Algorithmus-Batterie AA1–AA7 (Vorab-Festlegung: results/PREREG_aa_anti_algo_2026-11-30.md).

Alle Funktionen sind deterministisch und kausal: Ein Zielgewicht in Zeile t nutzt nur Kurse bis
einschließlich Schluss t und den vorab bekannten Kalender (NYSE-Feiertage, Verfallstage, Mondphasen).
Zielgewichte folgen dem Engine-Vertrag (qlab.engine): Zeile = Rebalancing-Signal, ausgeführt je nach
exec_mode zur Eröffnung oder zum Schluss des Folgetags. Es werden nur Zeilen ausgegeben, an denen sich
das Ziel ändert (plus die erste Zeile); dazwischen driften die Positionen.

Halte-Konvention für Ereignisse (`event_hold_targets`): Ein Ereignis am Schluss von Tag e mit Haltedauer
H setzt das Ziel in den Zeilen e … e+H−1; in Zeile e+H fällt es weg. Bei exec_mode="open" ist die Position
also von der Eröffnung e+1 bis zur Eröffnung e+H+1 gehalten, das sind H Handelstage.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .calendar import NYSE_BDAY, _HOLIDAYS

_HOLI = set(pd.DatetimeIndex(_HOLIDAYS).normalize())


# --------------------------------------------------------------------------------------
# Allgemeine Helfer
# --------------------------------------------------------------------------------------

def changes_only(state: pd.DataFrame, tol: float = 1e-12) -> pd.DataFrame:
    """Nur Zeilen, an denen sich das Zielgewicht ändert (erste Zeile immer). NaN gilt als 0."""
    s = state.fillna(0.0)
    if s.empty:
        return s
    d = s.diff().abs().max(axis=1)
    d.iloc[0] = np.inf
    return s[d > tol]


def event_hold_state(events: pd.DataFrame, hold: int) -> pd.DataFrame:
    """Zustand je Zeile aus Ereignissen (Werte −1/0/+1, 0 = kein Ereignis), Haltedauer `hold` Zeilen.

    Der jüngste Auslöser gilt (er verlängert bzw. dreht die Position). Rückgabe in Richtungen {−1, 0, +1}.
    Zeilen = Zeilen von `events` (je Spalte deren eigene Handelstage, NaN = kein Handelstag dieses Markts:
    der Zähler läuft nur über gültige Tage der Spalte).
    """
    if hold < 1:
        raise ValueError("hold muss >= 1 sein")
    out = pd.DataFrame(0.0, index=events.index, columns=events.columns)
    for c in events.columns:
        col = events[c]
        valid = col.notna().to_numpy()
        vals = col.fillna(0.0).to_numpy(float)[valid]
        st = np.zeros(len(vals))
        cur, left = 0.0, 0
        for i, v in enumerate(vals):
            if v != 0:
                cur, left = float(np.sign(v)), hold
            st[i] = cur if left > 0 else 0.0
            left -= 1
        full = np.full(len(col), np.nan)
        full[valid] = st
        out[c] = pd.Series(full, index=events.index).ffill().fillna(0.0)
    return out


def event_hold_targets(events: pd.DataFrame, hold: int, weight: float) -> pd.DataFrame:
    """Zielgewichte (nur Änderungszeilen) aus Ereignissen: Richtung × `weight` je Markt."""
    return changes_only(event_hold_state(events, hold) * weight)


def random_events_like(events: pd.DataFrame, valid: pd.DataFrame, seed: int, burn: pd.Series | None = None) -> pd.DataFrame:
    """Nullmodell: je Spalte gleich viele +1- und −1-Ereignisse an zufälligen gültigen Tagen.

    `valid` (bool, gleiche Form) = Tage, an denen ein Ereignis überhaupt hätte entstehen können
    (Signal berechenbar). Deterministisch je `seed`.
    """
    rng = np.random.default_rng(seed)
    out = pd.DataFrame(np.where(valid.to_numpy(), 0.0, np.nan), index=events.index, columns=events.columns)
    for j, c in enumerate(events.columns):
        pos = np.flatnonzero(valid[c].to_numpy())
        e = events[c].fillna(0.0).to_numpy()
        n_up, n_dn = int((e > 0).sum()), int((e < 0).sum())
        if n_up + n_dn == 0 or len(pos) == 0:
            continue
        pick = rng.choice(pos, size=min(n_up + n_dn, len(pos)), replace=False)
        signs = np.array([1.0] * n_up + [-1.0] * n_dn)[: len(pick)]
        rng.shuffle(signs)
        out.iloc[pick, j] = signs
    return out


# --------------------------------------------------------------------------------------
# Kalender: verbleibende Handelstage im Monat, Optionsverfall
# --------------------------------------------------------------------------------------

def is_nyse_trading_day(d: pd.Timestamp) -> bool:
    d = pd.Timestamp(d).normalize()
    return d.weekday() < 5 and d not in _HOLI


def trading_days_left_in_month(index: pd.DatetimeIndex) -> pd.Series:
    """Anzahl NYSE-Handelstage NACH dem Tag im selben Kalendermonat (Kalender, vorab bekannt)."""
    out = []
    for d in pd.DatetimeIndex(index):
        n, x = 0, pd.Timestamp(d) + NYSE_BDAY
        while x.month == d.month and x.year == d.year:
            n += 1
            x = x + NYSE_BDAY
        out.append(n)
    return pd.Series(out, index=index)


def opex_dates(start: str, end: str, quarterly: bool = False) -> pd.DatetimeIndex:
    """Monatliche Verfallstage: dritter Freitag; ist er NYSE-Feiertag, der Handelstag davor."""
    out = []
    for m in pd.period_range(pd.Timestamp(start), pd.Timestamp(end), freq="M"):
        if quarterly and m.month % 3 != 0:
            continue
        first = pd.Timestamp(year=m.year, month=m.month, day=1)
        fri = first + pd.Timedelta(days=(4 - first.weekday()) % 7) + pd.Timedelta(days=14)
        while not is_nyse_trading_day(fri):
            fri -= pd.Timedelta(days=1)
        out.append(fri)
    return pd.DatetimeIndex(out)


# --------------------------------------------------------------------------------------
# AA1 Pensions-Rebalancing
# --------------------------------------------------------------------------------------

def aa1_targets(spy: pd.Series, bond: pd.Series, mode: str = "ls", days_left: int = 5,
                left: pd.Series | None = None) -> pd.DataFrame:
    """Zielgewichte für 'SPY'. `spy` gibt die Handelstage vor; `bond` wird darauf vorwärts gefüllt.

    Signal am Tag s mit genau `days_left` NYSE-Handelstagen danach im Monat: G = MTD(SPY) − MTD(Anleihe),
    MTD jeweils ab dem letzten Schluss des Vormonats. ls: −1 bei G > 0, +1 bei G ≤ 0, sonst 0.
    lc: 1, im Fenster 0 bei G > 0. lo (H-AA8): 0, im Fenster 1 bei G ≤ 0. Fenster endet mit Zeile = letzter Handelstag des Monats (Ziel zurück).
    """
    if mode not in ("ls", "lc", "lo"):
        raise ValueError(mode)
    idx = spy.dropna().index
    s = spy.reindex(idx).astype(float)
    b = bond.reindex(idx.union(bond.index)).ffill().reindex(idx).astype(float)
    # `left` (optional): verbleibende Handelstage aus den Datentagen selbst; nötig vor 1998, weil der Kalender
    # hier MLK-Tag als Feiertag führt, den die NYSE erst ab 1998 schloss (rückblickende Tests, kein Live-Signal).
    left = trading_days_left_in_month(idx) if left is None else left.reindex(idx)
    month = pd.Series(idx.to_period("M"), index=idx)
    base = 1.0 if mode == "lc" else 0.0
    state = pd.Series(base, index=idx)
    prev_close_s = s.groupby(month).last().shift(1)
    prev_close_b = b.groupby(month).last().shift(1)
    sig_days = idx[(left == days_left).to_numpy()]
    for d in sig_days:
        p = month[d]
        ps, pb = prev_close_s.get(p, np.nan), prev_close_b.get(p, np.nan)
        if not (np.isfinite(ps) and np.isfinite(pb)) or not (np.isfinite(s[d]) and np.isfinite(b[d])):
            continue
        g = (s[d] / ps - 1.0) - (b[d] / pb - 1.0)
        if mode == "ls":
            w = -1.0 if g > 0 else 1.0
        else:                                   # lc und lo: im Fenster 1 bei G ≤ 0, Cash bei G > 0
            w = 0.0 if g > 0 else 1.0
        # Zeilen s … (letzter Tag des Monats − 1) tragen w; die Zeile des letzten Monatstags setzt zurück.
        in_win = idx[(month == p).to_numpy() & (idx >= d) & (left > 0).to_numpy()]
        state.loc[in_win] = w
    return changes_only(state.to_frame("SPY"))


# --------------------------------------------------------------------------------------
# AA2 Woche nach dem Optionsverfall
# --------------------------------------------------------------------------------------

def aa2_targets(index: pd.DatetimeIndex, quarterly: bool = False, days_out: int = 5) -> pd.DataFrame:
    """SPY long, außer `days_out` Handelstage nach jedem Verfall (Zeilen = Verfallstag … +days_out−1 → 0)."""
    idx = pd.DatetimeIndex(index)
    state = pd.Series(1.0, index=idx)
    pos = np.arange(len(idx))
    for ox in opex_dates(str(idx[0].date()), str(idx[-1].date()), quarterly=quarterly):
        k = int(np.searchsorted(idx, ox, side="right")) - 1     # letzter Datentag <= Verfall
        if k < 0 or (ox - idx[k]).days > 3:
            continue
        sel = pos[k:k + days_out]
        state.iloc[sel] = 0.0
    return changes_only(state.to_frame("SPY"))


# --------------------------------------------------------------------------------------
# AA3 CTA-Proxy
# --------------------------------------------------------------------------------------

CTA_LOOKBACKS = (21, 63, 126, 252)


def cta_proxy(close: pd.Series, lookbacks=CTA_LOOKBACKS) -> pd.Series:
    """Mittel der Vorzeichen der L-Tage-Renditen (auf den eigenen gültigen Kursen des Markts)."""
    c = close.dropna().astype(float)
    sig = [np.sign(c / c.shift(L) - 1.0) for L in lookbacks]
    return pd.concat(sig, axis=1).mean(axis=1, skipna=False)


def aa3_events(closes: pd.DataFrame, both: bool) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Ereignisse (+1 = nach Verkaufs-Auslöser kaufen, −1 = nach Kauf-Auslöser shorten) und gültige Tage."""
    ev, val = {}, {}
    for c in closes.columns:
        p = cta_proxy(closes[c])
        d = p.diff()
        e = pd.Series(0.0, index=p.index)
        e[d <= -0.5] = 1.0
        if both:
            e[d >= 0.5] = -1.0
        ok = d.notna()
        ev[c] = e.where(ok)
        val[c] = ok
    events = pd.DataFrame(ev).reindex(closes.index)
    valid = pd.DataFrame(val).reindex(closes.index).fillna(False).astype(bool)
    return events, valid


# --------------------------------------------------------------------------------------
# AA4 Stop-Hunt-Fade
# --------------------------------------------------------------------------------------

def aa4_events_one(high: pd.Series, low: pd.Series, close: pd.Series, n: int = 20, both: bool = False) -> tuple[pd.Series, pd.Series]:
    """Ereignisse eines Markts auf seinen eigenen gültigen Tagen (+1 falscher Bruch nach unten)."""
    df = pd.concat([high, low, close], axis=1, keys=["h", "l", "c"]).dropna()
    prior_low = df["l"].rolling(n).min().shift(1)
    prior_high = df["h"].rolling(n).max().shift(1)
    real = df["h"] > df["l"]
    e = pd.Series(0.0, index=df.index)
    e[(df["l"] < prior_low) & (df["c"] > prior_low) & real] = 1.0
    if both:
        e[(df["h"] > prior_high) & (df["c"] < prior_high) & real] = -1.0
    ok = prior_low.notna()
    return e.where(ok), ok


# --------------------------------------------------------------------------------------
# AA5 Vol-Target-Fluss
# --------------------------------------------------------------------------------------

def vol_target_flow(close: pd.Series, target: float = 0.10, cap: float = 1.5, window: int = 21) -> pd.Series:
    """Erwarteter Fluss F_t = E_t − E_{t−1}, E = min(cap, target/σ21)."""
    c = close.dropna().astype(float)
    lr = np.log(c).diff()
    sig = lr.rolling(window).std(ddof=1) * math.sqrt(252)
    e = np.minimum(cap, target / sig)
    return e.diff()


def aa5_events(close: pd.Series, thresh: float = 0.10, lc: bool = False) -> pd.Series:
    f = vol_target_flow(close)
    e = pd.Series(0.0, index=f.index)
    e[f >= thresh] = 0.0 if lc else 1.0
    e[f <= -thresh] = -1.0
    return e.where(f.notna())


# --------------------------------------------------------------------------------------
# AA6 Nacht/Tag
# --------------------------------------------------------------------------------------

def stale_open_years(open_: pd.Series, close: pd.Series, max_share: float = 0.05) -> list[int]:
    """Jahre, in denen mehr als `max_share` der Tage Open == Vortagesschluss exakt gilt (veraltete Eröffnung)."""
    df = pd.concat([open_, close.shift(1)], axis=1, keys=["o", "pc"]).dropna()
    same = (df["o"] - df["pc"]).abs() < 1e-9
    share = same.groupby(df.index.year).mean()
    return [int(y) for y, v in share.items() if v > max_share]


def overnight_intraday(open_: pd.Series, close: pd.Series, bps: float) -> pd.DataFrame:
    """Tagesrenditen nach Kosten: 'night' = Close_{t−1} → Open_t, 'day' = Open_t → Close_t; je 2 Seiten Kosten."""
    c = 2.0 * bps / 1e4
    night = open_ / close.shift(1) - 1.0 - c
    day = close / open_ - 1.0 - c
    return pd.concat([night, day], axis=1, keys=["night", "day"]).dropna()


def annual_tax(ret: pd.Series, rate: float = 0.26375, tf: float = 0.0) -> pd.Series:
    """Renditen nach Abgeltungssteuer für eine voll realisierende Strategie (jeder Tag geschlossen).

    Jahres-Gewinn = Summe der Tagesergebnisse in Geld (NAV-gewichtet); Steuer am letzten Tag des Jahres auf
    den positiven Saldo nach Verlustvortrag, gekürzt um Teilfreistellung `tf`.
    """
    r = ret.dropna().to_numpy(float)
    idx = ret.dropna().index
    nav, carry, pnl = 1.0, 0.0, 0.0
    out = np.empty(len(r))
    years = idx.year
    for i, x in enumerate(r):
        start = nav
        g = nav * x
        nav += g
        pnl += g * (1.0 - tf)
        if i == len(r) - 1 or years[i + 1] != years[i]:
            tot = pnl + carry
            if tot > 0:
                nav -= rate * tot
                carry = 0.0
            else:
                carry = tot
            pnl = 0.0
        out[i] = nav / start - 1.0
    return pd.Series(out, index=idx)


# --------------------------------------------------------------------------------------
# AA7 Mondphasen (Meeus, Astronomical Algorithms, 2. Aufl., Kap. 49)
# --------------------------------------------------------------------------------------

def _jde_new_moon(k: float) -> float:
    T = k / 1236.85
    jde = (2451550.09766 + 29.530588861 * k + 0.00015437 * T ** 2 - 0.000000150 * T ** 3
           + 0.00000000073 * T ** 4)
    E = 1 - 0.002516 * T - 0.0000074 * T ** 2
    r = math.radians
    M = r(2.5534 + 29.10535670 * k - 0.0000014 * T ** 2 - 0.00000011 * T ** 3)
    Mp = r(201.5643 + 385.81693528 * k + 0.0107582 * T ** 2 + 0.00001238 * T ** 3 - 0.000000058 * T ** 4)
    F = r(160.7108 + 390.67050284 * k - 0.0016118 * T ** 2 - 0.00000227 * T ** 3 + 0.000000011 * T ** 4)
    Om = r(124.7746 - 1.56375588 * k + 0.0020672 * T ** 2 + 0.00000215 * T ** 3)
    s = math.sin
    corr = (-0.40720 * s(Mp) + 0.17241 * E * s(M) + 0.01608 * s(2 * Mp) + 0.01039 * s(2 * F)
            + 0.00739 * E * s(Mp - M) - 0.00514 * E * s(Mp + M) + 0.00208 * E * E * s(2 * M)
            - 0.00111 * s(Mp - 2 * F) - 0.00057 * s(Mp + 2 * F) + 0.00056 * E * s(2 * Mp + M)
            - 0.00042 * s(3 * Mp) + 0.00042 * E * s(M + 2 * F) + 0.00038 * E * s(M - 2 * F)
            - 0.00024 * E * s(2 * Mp - M) - 0.00017 * s(Om) - 0.00007 * s(Mp + 2 * M)
            + 0.00004 * s(2 * Mp - 2 * F) + 0.00004 * s(3 * M) + 0.00003 * s(Mp + M - 2 * F)
            + 0.00003 * s(2 * Mp + 2 * F) - 0.00003 * s(Mp + M + 2 * F) + 0.00003 * s(Mp - M + 2 * F)
            - 0.00002 * s(Mp - M - 2 * F) - 0.00002 * s(3 * Mp + M) + 0.00002 * s(4 * Mp))
    return jde + corr


def new_moons(start: str, end: str) -> pd.DatetimeIndex:
    """Neumond-Zeitpunkte (UTC, ohne ΔT-Korrektur; Fehler ca. 1 Minute) zwischen start und end."""
    t0, t1 = pd.Timestamp(start), pd.Timestamp(end)
    y0 = t0.year + (t0.day_of_year - 1) / 365.25
    k = math.floor((y0 - 2000.0) * 12.3685) - 1
    out = []
    while True:
        jd = _jde_new_moon(k)
        ts = pd.Timestamp("2000-01-01 12:00") + pd.Timedelta(days=jd - 2451545.0)
        if ts > t1 + pd.Timedelta(days=30):
            break
        if ts >= t0 - pd.Timedelta(days=30):
            out.append(ts)
        k += 1
    return pd.DatetimeIndex(out)


def new_moon_window(index: pd.DatetimeIndex, half_width_days: float = 7.0) -> pd.Series:
    """True, wenn das Datum (12:00 UTC) höchstens `half_width_days` vom nächsten Neumond entfernt ist."""
    idx = pd.DatetimeIndex(index)
    nm = new_moons(str((idx[0] - pd.Timedelta(days=40)).date()), str((idx[-1] + pd.Timedelta(days=40)).date()))
    noon = idx.normalize() + pd.Timedelta(hours=12)
    nmv = nm.as_unit("ns").asi8
    nv = noon.as_unit("ns").asi8
    pos = np.searchsorted(nmv, nv)
    lo = nmv[np.clip(pos - 1, 0, len(nmv) - 1)]
    hi = nmv[np.clip(pos, 0, len(nmv) - 1)]
    dist = np.minimum(np.abs(nv - lo), np.abs(hi - nv)) / 86400e9
    return pd.Series(dist <= half_width_days, index=idx)
