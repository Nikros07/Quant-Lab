"""Signal-Engine: Python-Nachbau des Intraday Guide v5.2 (Full und Lite), nur die Signal-Logik.

Quelle der Wahrheit ist `deploy/tradingview/Intraday_Guide_v5_Full.pine` / `_Lite.pine` (Standardwerte, 15-min-Chart).
Nachgebaut sind: Session, Opening Range, VWAP, Ausbruch und Ruecksetzer (5-min-Kern), ATR(14) auf 15 min, EMA(50) der
letzten fertigen Stunde, Tagesrichtung ueber den Vortagesschluss, ATR-Stop, Ziel = CRV x Risiko, Zeitstopp, Glattstellen
vor Schluss, Tageszaehler (Signale, Verlust-Trades). Nicht nachgebaut, weil in der Standardeinstellung aus: News-Sperre,
Noise-Band, Trail, ADX, Bias-Sperre, Mittagsflaute, Break-even.

Kausalitaet: Eine 15-min-Kerze wird erst verarbeitet, wenn ihre drei 5-min-Kerzen komplett sind. Das Signal entsteht zum
Kerzenschluss, der Einstieg ist die Eroeffnung der naechsten Kerze (wie im Pine-Code). Rechnet man mit weniger Daten
(Praefix), aendern sich fruehere Ergebnisse nicht (Test `test_prefix_does_not_change_past`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

NAN = float("nan")


@dataclass(frozen=True)
class Params:
    tz: str = "Europe/London"        # Zeitzone der Session (Preset London: Gold, EURUSD)
    sess_start_min: int = 8 * 60     # 08:00
    sess_len: int = 510              # bis 16:30
    or_min: int = 30
    bo_fresh: int = 60
    pb_min: int = 30
    max_ext: float = 2.0
    min_left: int = 180
    max_hold: int = 240
    flat_buf: int = 10
    max_sig: int = 3
    max_loss: int = 2
    rr: float = 2.0
    atr_mult: float = 1.5
    atr_len: int = 14
    fast_min: int = 45
    htf_len: int = 50
    chart_min: int = 15
    core_min: int = 5
    count_at: str = "entry"         # Full zaehlt beim Einstieg, Lite beim Signal
    # Groesse (f_sizeInfo)
    pv: float = 100.0                # Geldwert je 1,0 Kursbewegung und 1 Lot (USD)
    pv_jpy: bool = False             # USDJPY: Geldwert = 100000 JPY / Kurs (in USD umgerechnet zum jeweiligen Kurs)
    lot_step: float = 0.01
    min_lot: float = 0.01
    comm_lot: float = 0.0
    cost_pts: float = 0.0
    risk_money: float = 50.0         # nur fuer die Ampel-Anzeige (Nennwert)
    max_lev: float = 0.0             # 0 = aus (Hebel-Hinweis)
    acct: float = 10_000.0
    # Muenzwurf-Vergleich (nur wenn coin_prob > 0): statt Filter und Ausloeser entscheidet ein Zufallswert je Kerze (deterministisch aus
    # coin_seed und Kerzenzeit); Stop, Ziel, Haltedauer, Zeitfenster und Tageslimits bleiben wie beim Guide. Standard 0 = aus.
    coin_prob: float = 0.0
    coin_seed: int = 0
    # Logik-Schalter (nur fuer die Optimierung H-GA4; Standard = Guide v5.2 unveraendert): Filter und Ausloeser einzeln abschaltbar
    use_htf: bool = True      # Stunden-EMA-Trendfilter
    use_dref: bool = True     # Tagesrichtung ueber Vortagesschluss
    use_vwap: bool = True     # Preis auf der richtigen Seite des VWAP
    allow_bo: bool = True     # Ausbruch als Ausloeser
    allow_pb: bool = True     # Ruecksetzer als Ausloeser

    def pv_at(self, price: float) -> float:
        """Geldwert je 1,0 Kursbewegung und Lot in USD zum Kurs `price` (nur bei JPY-Paaren vom Kurs abhaengig)."""
        return self.pv / price if self.pv_jpy and price > 0 else self.pv

    def for_variant(self, variant: str) -> "Params":
        if variant == "lite":
            return replace(self, count_at="signal")
        if variant == "full":
            return replace(self, count_at="entry")
        raise ValueError(f"Variante unbekannt: {variant}")


# ----------------------------------------------------------------------------------------------------------------------
# Hilfen
# ----------------------------------------------------------------------------------------------------------------------
def size_info(dist: float, risk_eff: float, p: Params, max_qty: float = 0.0) -> tuple[float, str]:
    """Wie f_sizeInfo im Pine-Code: Risiko / ((Stop + Spread) x Geldwert + Gebuehr), auf Lot-Schritt abgerundet."""
    if not (p.pv > 0):
        return 0.0, "Geldwert fehlt"
    if risk_eff <= 0:
        return 0.0, "Budget leer"
    if not dist > 0:
        return 0.0, "Stop zu weit"
    raw = risk_eff / ((dist + p.cost_pts) * p.pv + p.comm_lot)
    q = math.floor(raw / p.lot_step + 1e-9) * p.lot_step
    if max_qty > 0:
        q = min(q, max_qty)
    if q <= 0:
        return 0.0, "Stop zu weit"
    if q < p.min_lot - 1e-12:
        return 0.0, "unter Mindestgroesse"
    return round(q, 8), "ok"


def to_utc_index(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.index = pd.DatetimeIndex(df.index)
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    else:
        df.index = df.index.tz_convert("UTC")
    return df[~df.index.duplicated(keep="last")].sort_index()


def aggregate(df5: pd.DataFrame, minutes: int) -> pd.DataFrame:
    """5-min-Kerzen zu groesseren Kerzen (ausgerichtet auf volle Uhrzeit, Beschriftung = Beginn)."""
    rule = f"{minutes}min"
    g = df5.resample(rule, label="left", closed="left")
    out = pd.DataFrame({
        "open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
        "close": g["close"].last(), "volume": g["volume"].sum(),
    }).dropna(subset=["open", "close"])
    return out


_MASK = (1 << 64) - 1


def coin_unit(seed: int, t: int, salt: int) -> float:
    """Deterministischer Zufallswert in [0, 1) aus (Seed, Kerzenzeit, Salz) (SplitMix64). Nutzt nur die Kerzenzeit, nie die Zukunft."""
    x = (seed * 0x9E3779B97F4A7C15 + int(t) * 0xBF58476D1CE4E5B9 + salt * 0x94D049BB133111EB + 0x2545F4914F6CDD1D) & _MASK
    x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & _MASK
    x ^= x >> 31
    return x / float(1 << 64)


def _ema(x: np.ndarray, length: int) -> np.ndarray:
    return pd.Series(x).ewm(alpha=2.0 / (length + 1), adjust=False).mean().to_numpy()


def _atr(h: np.ndarray, l: np.ndarray, c: np.ndarray, length: int) -> np.ndarray:
    pc = np.concatenate([[NAN], c[:-1]])
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]  # np.maximum mit NaN liefert NaN; erste Kerze: nur Hoch minus Tief
    tr = np.where(np.isnan(tr), h - l, tr)
    return pd.Series(tr).ewm(alpha=1.0 / length, adjust=False).mean().to_numpy()


# ----------------------------------------------------------------------------------------------------------------------
# 5-min-Kern (f_core)
# ----------------------------------------------------------------------------------------------------------------------
def core5(df5: pd.DataFrame, p: Params) -> dict[str, np.ndarray]:
    idx = df5.index
    n = len(df5)
    sec = idx.as_unit("s").asi8
    loc = idx.tz_convert(p.tz)
    bm = (loc.hour * 60 + loc.minute).to_numpy()
    m_open = (bm - p.sess_start_min) % 1440
    open_t = sec - m_open * 60
    wd = pd.to_datetime(open_t, unit="s", utc=True).tz_convert(p.tz).dayofweek.to_numpy()
    in_s_arr = (m_open < p.sess_len) & (wd < 5)

    o, h, l, c = (df5[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    vol = np.nan_to_num(df5["volume"].to_numpy(float))
    hlc3 = (h + l + c) / 3.0
    len_f = max(2, round(p.fast_min / p.core_min))
    ema_f = _ema(c, len_f)
    step = p.core_min * 60

    keys = ["vw", "oH", "oL", "oC", "oD", "sO", "pC", "bUp", "bDn", "tUp", "tDn", "tcU", "tcD"]
    out = {k: np.full(n, NAN) for k in keys}
    out["inS"] = in_s_arr
    out["openT"] = open_t
    out["emaF"] = ema_f

    s0 = s1 = e0 = e1 = 0.0
    oH = oL = oC = sO = last_c = p_c = NAN
    o_ok = False
    b_up = b_dn = False
    t_up = t_dn = tc_u = tc_d = 0
    prev_in = False
    prev_open_t = None
    prev_od = False
    for i in range(n):
        ins = bool(in_s_arr[i])
        t_close = int(sec[i]) + step
        new_s = ins and (not prev_in or open_t[i] != prev_open_t)
        mo = m_open[i]
        if new_s:
            p_c = last_c
            s0 = s1 = e0 = e1 = 0.0
            oH, oL, oC = h[i], l[i], c[i]
            o_ok = mo < p.or_min
            sO = o[i]
            b_up = b_dn = False
            t_up = t_dn = tc_u = tc_d = 0
        elif ins and mo < p.or_min:
            oH = max(oH, h[i])
            oL = min(oL, l[i])
            oC = c[i]
        if ins:
            w = vol[i]
            s0 += w
            s1 += w * hlc3[i]
            e0 += 1.0
            e1 += hlc3[i]
            last_c = c[i]
        o_d = ins and o_ok and mo >= p.or_min
        if s0 > 0:
            vw = s1 / s0
        elif e0 > 0:
            vw = e1 / e0
        else:
            vw = NAN
        if o_d and c[i] > oH and not b_up:
            b_up, t_up = True, t_close
        if o_d and c[i] < oL and not b_dn:
            b_dn, t_dn = True, t_close
        vz = ema_f[i] if math.isnan(vw) else vw
        z_u, z_d = max(ema_f[i], vz), min(ema_f[i], vz)
        if b_up and t_close > t_up and l[i] <= z_u:
            tc_u = t_close
        if b_dn and t_close > t_dn and h[i] >= z_d:
            tc_d = t_close
        out["vw"][i] = vw
        out["oH"][i], out["oL"][i], out["oC"][i] = oH, oL, oC
        out["oD"][i] = 1.0 if o_d else 0.0
        out["sO"][i], out["pC"][i] = sO, p_c
        out["bUp"][i], out["bDn"][i] = float(b_up), float(b_dn)
        out["tUp"][i], out["tDn"][i] = t_up, t_dn
        out["tcU"][i], out["tcD"][i] = tc_u, tc_d
        prev_in, prev_open_t, prev_od = ins, open_t[i], o_d
    return out


# ----------------------------------------------------------------------------------------------------------------------
# Chart-Ebene (15 min): Zustandsmaschine wie im Pine-Code
# ----------------------------------------------------------------------------------------------------------------------
@dataclass
class _Trade:
    dir: int
    sig_time: int
    kind: str
    sig_close: float
    atr: float
    entry_time: int
    entry: float
    sl: float
    tp: float
    dist: float
    t0: int
    exit_time: int | None = None
    exit: float | None = None
    why: str = ""


def _ts(sec: int) -> pd.Timestamp:
    return pd.Timestamp(sec, unit="s", tz="UTC")


def run(df5: pd.DataFrame, p: Params, now: pd.Timestamp | None = None):
    """Rechnet den Indikator ueber alle fertigen 15-min-Kerzen.

    Gibt (trades, last) zurueck. `trades` ist eine Liste von Dicts (alle Signale samt Einstieg und Ausgang, auch
    ausgefallene Einstiege und ein noch offener Trade). `last` beschreibt die letzte fertige Kerze (Ampel, Richtung ...).
    """
    df5 = to_utc_index(df5).dropna(subset=["open", "high", "low", "close"])
    if now is not None:  # noch laufende Kerzen nie verwenden
        df5 = df5[df5.index + pd.Timedelta(minutes=p.core_min) <= now]
    if len(df5) < 100:
        return [], {"ampel": "KEINE_DATEN"}
    core = core5(df5, p)
    sec5 = df5.index.as_unit("s").asi8
    cm = p.chart_min
    cs = cm * 60

    ch = aggregate(df5, cm)
    sec_c = ch.index.as_unit("s").asi8
    last5_close = int(sec5[-1]) + p.core_min * 60
    complete = sec_c + cs <= last5_close
    ch, sec_c = ch[complete], sec_c[complete]
    n = len(ch)
    if n < 20:
        return [], {"ampel": "KEINE_DATEN"}
    o, h, l, c = (ch[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    atr = _atr(h, l, c, p.atr_len)

    # Stunden-EMA(50): Wert der zuletzt FERTIGEN Stunde und der davor (lookahead_on mit [1] und [2])
    hr = aggregate(df5, 60)
    hr_ema = _ema(hr["close"].to_numpy(float), p.htf_len)
    hr_sec = hr.index.as_unit("s").asi8

    pos5 = np.searchsorted(sec5, sec_c + cs, side="left") - 1  # letzte 5-min-Kerze innerhalb der Chart-Kerze
    pos_h = np.searchsorted(hr_sec, (sec_c // 3600) * 3600, side="left") - 1  # letzte Stunde vor der aktuellen

    pb_win = max(p.pb_min, cm)
    trades: list[_Trade] = []
    sigs_out: list[dict] = []
    trd: _Trade | None = None
    pend = None            # (dir, dist, kind, is_bo, tch, sig_time, sig_close, atr)
    used_l = used_s = False
    bo_taken_l = bo_taken_s = False
    pb_used_u = pb_used_d = 0
    sig_today = loss_today = 0
    prev_in = False
    prev_open_t = None
    prev_pbl = prev_pbs = False
    prev_close = NAN
    last: dict = {}

    def close_trade(t: _Trade, px: float, why: str, t_exit: int):
        nonlocal loss_today
        t.exit, t.why, t.exit_time = px, why, t_exit
        r = (px - t.entry) * t.dir / t.dist
        if why == "Stopp" or (r < 0):
            loss_today += 1

    for i in range(n):
        j = int(pos5[i])
        if j < 0 or sec5[j] < sec_c[i]:
            prev_close = c[i]
            continue
        T = int(sec_c[i])
        Tc = T + cs
        ins = bool(core["inS"][j])
        open_t = int(core["openT"][j])
        new_sess = ins and (not prev_in or open_t != prev_open_t)
        mins_in = (Tc - open_t) / 60.0 if ins else NAN
        in_sess = ins and mins_in <= p.sess_len
        mins_left = p.sess_len - mins_in if in_sess else NAN
        vw = core["vw"][j]
        o_d = bool(core["oD"][j]) and in_sess
        oH, oL = core["oH"][j], core["oL"][j]
        b_up, b_dn = bool(core["bUp"][j]), bool(core["bDn"][j])
        t_up, t_dn = int(core["tUp"][j]), int(core["tDn"][j])
        tc_u, tc_d = int(core["tcU"][j]), int(core["tcD"][j])
        ema_f = core["emaF"][j]
        s_open, p_c = core["sO"][j], core["pC"][j]
        a = atr[i]
        ph = int(pos_h[i])
        h_e = hr_ema[ph] if ph >= 0 else NAN
        h_e2 = hr_ema[ph - 1] if ph >= 1 else NAN

        flat_now = in_sess and (mins_left - cm) < p.flat_buf

        # 1) Signal der letzten Kerze: Einstieg zur Eroeffnung dieser Kerze
        if pend is not None:
            d, dist, kind, is_bo, tch, sig_t, sig_c, sig_atr = pend
            if in_sess and not new_sess and not flat_now:
                entry = o[i]
                trd = _Trade(d, sig_t, kind, sig_c, sig_atr, T, entry, entry - d * dist,
                             entry + d * p.rr * dist, dist, T)
                trades.append(trd)
                if p.count_at == "entry":
                    sig_today += 1
                    if d == 1:
                        used_l, pb_used_u = True, tch
                        bo_taken_l = bo_taken_l or is_bo
                    else:
                        used_s, pb_used_d = True, tch
                        bo_taken_s = bo_taken_s or is_bo
            else:
                # Einstieg ausgefallen: Lage nicht verbraucht (Full); Lite hat beim Signal schon gezaehlt
                trades.append(_Trade(d, sig_t, kind, sig_c, sig_atr, T, NAN, NAN, NAN, dist, T, T, NAN, "Ausgefallen"))
                if p.count_at == "entry":
                    if d == 1:
                        used_l = False
                    else:
                        used_s = False
            pend = None

        # 2) laufenden Trade verwalten (auch auf der Einstiegskerze)
        if trd is not None and trd.exit is None:
            t = trd
            d = t.dir
            if new_sess:
                close_trade(t, prev_close, "Schluss", T)
            else:
                hit_sl = l[i] <= t.sl if d == 1 else h[i] >= t.sl
                hit_tp = h[i] >= t.tp if d == 1 else l[i] <= t.tp
                held = (Tc - t.t0) / 60.0
                time_up = held >= p.max_hold or not in_sess or flat_now
                if hit_sl:
                    px = min(o[i], t.sl) if d == 1 else max(o[i], t.sl)
                    close_trade(t, px, "Stopp", Tc)
                elif hit_tp:
                    close_trade(t, t.tp, "Ziel", Tc)
                elif time_up:
                    close_trade(t, c[i], "Zeit", Tc)
            if t.exit is not None:
                trd = None

        # 3) Tageszaehler zuruecksetzen (nach dem Verbuchen des Vortags)
        if new_sess:
            sig_today = loss_today = 0
            bo_taken_l = bo_taken_s = False
            pb_used_u = pb_used_d = 0

        # Filter und Ausloeser
        htf_up = c[i] > h_e and h_e > h_e2
        htf_dn = c[i] < h_e and h_e < h_e2
        d_ref = p_c if not math.isnan(p_c) else (s_open if not math.isnan(s_open) else c[i])
        d_up, d_dn = c[i] > d_ref, c[i] < d_ref
        v_up = in_sess and not math.isnan(vw) and c[i] > vw
        v_dn = in_sess and not math.isnan(vw) and c[i] < vw
        filt_l = bool((htf_up or not p.use_htf) and (d_up or not p.use_dref) and (v_up or not p.use_vwap))
        filt_s = bool((htf_dn or not p.use_htf) and (d_dn or not p.use_dref) and (v_dn or not p.use_vwap))
        ext = (c[i] - vw) / a if a > 0 and not math.isnan(vw) else 0.0
        ext_ok_l, ext_ok_s = ext <= p.max_ext, -ext <= p.max_ext

        bo_l = o_d and b_up and not b_dn and not bo_taken_l and c[i] > oH and (Tc - t_up) <= p.bo_fresh * 60
        bo_s = o_d and b_dn and not b_up and not bo_taken_s and c[i] < oL and (Tc - t_dn) <= p.bo_fresh * 60
        last_up = b_up and (not b_dn or t_up > t_dn)
        last_dn = b_dn and (not b_up or t_dn > t_up)
        pb_l = bool(o_d and last_up and tc_u > pb_used_u and (Tc - tc_u) <= pb_win * 60
                    and c[i] > o[i] and c[i] > ema_f)
        pb_s = bool(o_d and last_dn and tc_d > pb_used_d and (Tc - tc_d) <= pb_win * 60
                    and c[i] < o[i] and c[i] < ema_f)
        trig_l, trig_s = bool((bo_l and p.allow_bo) or (pb_l and p.allow_pb)), bool((bo_s and p.allow_bo) or (pb_s and p.allow_pb))

        gate_time = in_sess and o_d and mins_left >= p.min_left
        risk_ok = sig_today < p.max_sig and loss_today < p.max_loss
        gates = bool(a > 0 and gate_time and risk_ok)
        ready_l = gates and filt_l and trig_l and ext_ok_l
        ready_s = gates and filt_s and trig_s and ext_ok_s
        if p.coin_prob > 0:  # Muenzwurf-Vergleich: Zufall statt Indikator, gleiche Tor- und Tageslimit-Regeln
            flip = gates and coin_unit(p.coin_seed, Tc, 1) < p.coin_prob
            up = coin_unit(p.coin_seed, Tc, 2) < 0.5
            ready_l, ready_s = bool(flip and up), bool(flip and not up)

        if not ready_l:
            used_l = False
        if not ready_s:
            used_s = False
        new_pb_l, new_pb_s = pb_l and not prev_pbl, pb_s and not prev_pbs
        can_sig = trd is None and pend is None
        sig_l = can_sig and ready_l and (not used_l or new_pb_l)
        sig_s = can_sig and ready_s and (not used_s or new_pb_s) and not sig_l

        dist_raw = p.atr_mult * a
        dist = min(max(dist_raw, 0.5 * a), 4.0 * a) if a > 0 else NAN  # Full: Begrenzung 0,5 bis 4 ATR
        if sig_l or sig_s:
            d = 1 if sig_l else -1
            is_bo = bool((bo_l if sig_l else bo_s) and p.allow_bo)
            kind = "Muenzwurf" if p.coin_prob > 0 else "Ausbruch" if is_bo else "Ruecksetzer"
            tch = tc_u if sig_l else tc_d
            pend = (d, dist, kind, is_bo, tch, Tc, c[i], a)
            if p.count_at == "signal":  # Lite
                sig_today += 1
                if d == 1:
                    used_l, pb_used_u = True, tch
                    bo_taken_l = bo_taken_l or is_bo
                else:
                    used_s, pb_used_d = True, tch
                    bo_taken_s = bo_taken_s or is_bo

        # Ampel (nur Anzeige): 3 = Trade laeuft, 2 = Gruen, 1 = Gelb, 0 = Rot
        q_l, why_l = size_info(dist, p.risk_money, replace(p, pv=p.pv_at(c[i])) if p.pv_jpy else p) if a > 0 else (0.0, "ATR fehlt")
        running = trd is not None or pend is not None
        dir_show = 0 if not in_sess else 1 if filt_l else -1 if filt_s else (
            1 if (int(htf_up) + int(d_up) + int(v_up)) > (int(htf_dn) + int(d_dn) + int(v_dn)) else
            -1 if (int(htf_dn) + int(d_dn) + int(v_dn)) > (int(htf_up) + int(d_up) + int(v_up)) else 0)
        green = (ready_l and (not used_l or new_pb_l) and q_l > 0) or (ready_s and (not used_s or new_pb_s) and q_l > 0)
        amp = 3 if running else 2 if green else 1 if (a > 0 and gate_time and risk_ok and (filt_l or filt_s) and q_l > 0) else 0
        last = {
            "bar_open": _ts(T), "bar_close": _ts(Tc), "close": float(c[i]), "atr": float(a), "in_sess": bool(in_sess),
            "or_done": bool(o_d), "vwap": float(vw), "or_high": float(oH), "or_low": float(oL),
            "htf_up": bool(htf_up), "htf_dn": bool(htf_dn), "d_up": bool(d_up), "d_dn": bool(d_dn),
            "v_up": bool(v_up), "v_dn": bool(v_dn), "ready_l": bool(ready_l), "ready_s": bool(ready_s),
            "trig_l": trig_l, "trig_s": trig_s, "ext_ok_l": bool(ext_ok_l), "ext_ok_s": bool(ext_ok_s),
            "mins_left": float(mins_left), "sig_today": sig_today, "loss_today": loss_today,
            "dir_show": dir_show, "ampel": ["ROT", "GELB", "GRUEN", "BLAU"][amp],
            "dist": float(dist), "stop": float(c[i] - dir_show * dist) if dir_show else NAN,
            "target": float(c[i] + dir_show * p.rr * dist) if dir_show else NAN,
            "lots": float(q_l), "lots_why": why_l,
            "pending": pend is not None, "open_trade": trd is not None,
        }
        prev_in, prev_open_t = ins, open_t
        prev_pbl, prev_pbs = pb_l, pb_s
        prev_close = c[i]

    out = []
    for t in trades:
        out.append({
            "dir": t.dir, "kind": t.kind, "sig_time": _ts(t.sig_time), "sig_close": t.sig_close, "atr": t.atr,
            "entry_time": _ts(t.entry_time), "entry": t.entry, "sl": t.sl, "tp": t.tp, "dist": t.dist,
            "exit_time": _ts(t.exit_time) if t.exit_time is not None else None,
            "exit": t.exit, "why": t.why or "offen",
            "r": ((t.exit - t.entry) * t.dir / t.dist) if (t.exit is not None and not math.isnan(t.entry)) else NAN,
        })
    if pend is not None:
        d, dist, kind, is_bo, tch, sig_t, sig_c, sig_atr = pend
        out.append({"dir": d, "kind": kind, "sig_time": _ts(sig_t), "sig_close": sig_c, "atr": sig_atr,
                    "entry_time": None, "entry": NAN, "sl": sig_c - d * dist, "tp": sig_c + d * p.rr * dist,
                    "dist": dist, "exit_time": None, "exit": None, "why": "wartet", "r": NAN})
    last["bars"] = ch
    return out, last
