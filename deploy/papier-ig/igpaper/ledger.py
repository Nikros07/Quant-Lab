"""Papierkonto mit FTMO-2-Step-Regeln (Phase 1, 10 000 USD). Nur Papiergeld, kein Broker, keine Orders.

Eingabe: die virtuellen Trades der Engine (je Symbol), die 15-min-Kerzen je Symbol und die Konfiguration.
Das Konto uebernimmt jedes Signal mechanisch ("FOLGEN"), ausser eine Regel sperrt es ("UEBERSPRUNGEN" mit Grund).
Alles ist deterministisch: gleiche Kerzen -> gleiches Ergebnis. Es gibt keinen versteckten Zustand zwischen Laeufen.

Regeln (docs: ig-demo/FTMO-REGELN.md):
- Tageslimit 5 % (500): Grenze = Saldo um 00:00 Berliner Zeit minus 500, geprueft auf Equity (Saldo + schlechtester offener Kurs).
- Gesamtgrenze 10 % statisch: Equity nie unter 9 000. Beruehrung = nicht bestanden, alles zu, Konto eingefroren.
- Ziel +10 % (Saldo >= 11 000 mit allen Positionen zu) und mindestens 4 Handelstage = bestanden.
- Eigene Grenzen (strenger): Risiko je Trade 0,5 %, Tagesstopp 2 %, max. 3 Trades und 2 Verlust-Trades je Tag und Konto.
- Ampel nach Abstand der Equity zur Tagesgrenze: > 300 GRUEN, 150 bis 300 GELB (halbes Risiko), < 150 ROT (kein neuer Trade).
- Hebel: Forex 1:100, Gold 1:50 (Menge wird gekappt). Gebuehr 5 USD je Lot (hin und zurueck), beim Einstieg gebucht.
- Spread je Trade pauschal (Gold 0,35 USD/oz, EURUSD 0,6 Pips), je zur Haelfte beim Einstieg und Ausstieg.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from datetime import time as dtime

import pandas as pd

from .engine import Params, size_info

DAY_TZ = "Europe/Berlin"


@dataclass
class Rules:
    balance: float = 10_000.0
    daily_pct: float = 5.0
    dd_pct: float = 10.0
    target_pct: float = 10.0
    min_days: int = 4
    risk_pct: float = 0.5
    own_day_stop_pct: float = 2.0
    max_trades_day: int = 3
    max_loss_trades_day: int = 2
    comm_per_lot: float = 5.0
    ampel_green: float = 300.0
    ampel_yellow: float = 150.0
    entry_windows_berlin: tuple = (("08:30", "15:00"), ("17:00", "20:00"))

    @property
    def daily_limit(self) -> float:
        return self.balance * self.daily_pct / 100.0

    @property
    def floor(self) -> float:
        return self.balance * (1 - self.dd_pct / 100.0)

    @property
    def target(self) -> float:
        return self.balance * (1 + self.target_pct / 100.0)


@dataclass
class Pos:
    sym: str
    dir: int
    qty: float
    entry: float
    sl: float
    tp: float
    t_entry: pd.Timestamp
    exit_bar: pd.Timestamp | None       # Beginn der Kerze, in der der Trade endet
    exit_px: float | None
    why: str
    risk0: float                        # Verlust bis Stop in USD bei Einstieg
    row: dict = field(default_factory=dict)


def _hhmm(s: str) -> dtime:
    h, m = s.split(":")
    return dtime(int(h), int(m))


def in_windows(ts: pd.Timestamp, windows) -> bool:
    if not windows:
        return True
    t = ts.tz_convert(DAY_TZ).time()
    return any(_hhmm(a) <= t < _hhmm(b) for a, b in windows)


def _pnl(pos: Pos, px: float, pr: Params) -> float:
    return (px - pos.entry) * pos.dir * pos.qty * pr.pv_at(px)


def simulate(account: str, variant: str, rules: Rules, start: pd.Timestamp, symbols: dict, trades: dict,
             bars: dict, params: dict, now: pd.Timestamp | None = None):
    """Spielt ein Konto ab `start` (UTC) durch.

    symbols: {sym: {"spread": ..., "lev": ...}}; trades: {sym: [Engine-Trade-Dicts]}; bars: {sym: 15-min-DataFrame};
    params: {sym: Params}. Gibt (trade_rows, day_rows, state) zurueck.
    """
    cm = 15
    step = pd.Timedelta(minutes=cm)
    # Zeitachse: alle Kerzenanfaenge ab Start
    times = sorted({t for b in bars.values() for t in b.index if t >= start})
    pending = []   # (entry_time, sym, trade)
    for sym, tr in trades.items():
        for t in tr:
            if t["entry_time"] is not None and t["why"] != "Ausgefallen" and t["entry_time"] >= start:
                pending.append((t["entry_time"], sym, t))
    pending.sort(key=lambda x: (x[0], x[1]))
    entry_by_time: dict[pd.Timestamp, list] = {}
    for et, sym, t in pending:
        entry_by_time.setdefault(et, []).append((sym, t))

    balance = rules.balance
    status = "AKTIV"
    open_pos: list[Pos] = []
    rows: list[dict] = []
    days: list[dict] = []
    fees_cum = 0.0
    trading_days: set = set()
    cur_day = None
    day_start_bal = balance
    trades_today = loss_today = 0
    day_realized = 0.0
    day_traded = False
    worst_day_dist = None
    low_eq_total = balance
    last_t = None

    def day_of(ts):
        return ts.tz_convert(DAY_TZ).date()

    def mark_worst(pos: Pos, bar) -> float:
        px = bar["low"] if pos.dir == 1 else bar["high"]
        return _pnl(pos, px, params[pos.sym])

    def finish_day(d, eq_end):
        dist = eq_end - (day_start_bal - rules.daily_limit)
        days.append({
            "datum": str(d), "konto": account, "tagesstart_saldo": round(day_start_bal, 2),
            "equity_ende": round(eq_end, 2), "tages_pnl": round(eq_end - day_start_bal, 2),
            "tagesgrenze_equity": round(day_start_bal - rules.daily_limit, 2),
            "gesamtgrenze_equity": round(rules.floor, 2),
            "distanz_tagesgrenze": round(dist, 2),
            "ampel": "GRUEN" if dist > rules.ampel_green else "GELB" if dist > rules.ampel_yellow else "ROT",
            "handelstag": 1 if day_traded else 0, "handelstage_summe": len(trading_days),
            "gewinn_gesamt": round(eq_end - rules.balance, 2), "gebuehren_kum": round(fees_cum, 2),
            "fall": status.lower(), "notiz": "",
        })

    def close_pos(pos: Pos, px: float, ts, why: str):
        nonlocal balance, day_realized, loss_today
        spread = symbols[pos.sym]["spread"]
        fill = px - pos.dir * spread / 2.0
        pnl = _pnl(pos, fill, params[pos.sym])
        balance += pnl
        day_realized += pnl
        if pnl < 0:
            loss_today += 1
        pos.row.update({"ausstieg_zeit": str(ts), "ausstieg": round(px, 5), "grund": why,
                        "pnl_brutto": round(pnl, 2),
                        "pnl_netto": round(pnl - pos.row["gebuehr"], 2), "status": "geschlossen"})
        open_pos.remove(pos)

    bar_idx = {s: b for s, b in bars.items()}
    for T in times:
        if now is not None and T + step > now:
            break
        d = day_of(T)
        if d != cur_day:
            if cur_day is not None:
                finish_day(cur_day, balance + sum(_pnl(p, bar_idx[p.sym]["open"].get(T, p.entry), params[p.sym])
                                                  for p in open_pos))
            cur_day = d
            day_start_bal = balance
            trades_today = loss_today = 0
            day_realized = 0.0
            day_traded = False
        last_t = T

        # --- Einstiege zur Eroeffnung dieser Kerze
        for sym, t in entry_by_time.get(T, []):
            if status != "AKTIV":
                reason = f"Konto {status}"
            else:
                reason = ""
            floating = sum(_pnl(p, bar_idx[p.sym]["open"].get(T, p.entry), params[p.sym]) for p in open_pos)
            eq = balance + floating
            dist_day = eq - (day_start_bal - rules.daily_limit)
            day_pnl = eq - day_start_bal
            if not reason and not in_windows(T, rules.entry_windows_berlin):
                reason = "ausserhalb Handelszeit"
            if not reason and trades_today >= rules.max_trades_day:
                reason = "Tageslimit Trades"
            if not reason and loss_today >= rules.max_loss_trades_day:
                reason = "Tageslimit Verlust-Trades"
            if not reason and day_pnl <= -rules.balance * rules.own_day_stop_pct / 100.0:
                reason = "eigener Tagesstopp"
            if not reason and dist_day <= rules.ampel_yellow:
                reason = "Ampel ROT"
            pr = params[sym]
            dist = t["dist"]
            risk_wanted = rules.balance * rules.risk_pct / 100.0
            risk_eff = risk_wanted
            if variant == "full":  # Full: Risiko begrenzt durch Budget (Tageslimit, eigener Stopp, Drawdown)
                open_risk = sum(max(0.0, (bar_idx[p.sym]["open"].get(T, p.entry) - p.sl) * p.dir) * p.qty
                                * params[p.sym].pv_at(p.entry) for p in open_pos)
                eq_chg = eq - day_start_bal
                own_room = rules.balance * rules.own_day_stop_pct / 100.0 + min(eq_chg, 0.0) - open_risk
                prop_room = rules.daily_limit + eq_chg - open_risk
                dd_room = eq - rules.floor - open_risk
                budget = min(own_room, prop_room, dd_room)
                cap_dd = dd_room / (1.0 * rules.max_loss_trades_day + 1.0)
                risk_eff = max(0.0, min(risk_wanted, cap_dd, budget))
            if not reason and dist_day <= rules.ampel_green:
                risk_eff *= 0.5   # GELB: nur noch halbes Risiko
            q, why = size_info(dist, risk_eff, replace(pr, pv=pr.pv_at(t["entry"])))
            lev = symbols[sym].get("lev", 0)
            if q > 0 and lev > 0:
                q_max = math.floor(lev * eq / (t["entry"] * pr.pv_at(t["entry"])) / pr.lot_step + 1e-9) * pr.lot_step
                if q_max < q:
                    q = max(0.0, round(q_max, 8))
                    why = "ok" if q >= pr.min_lot else "Hebel"
            if not reason and (q <= 0 or why != "ok"):
                reason = f"Groesse: {why}"
            base = {
                "konto": account, "symbol": sym, "richtung": "LONG" if t["dir"] == 1 else "SHORT", "art": t["kind"],
                "signal_zeit": str(t["sig_time"]), "einstieg_zeit": str(T), "einstieg": round(t["entry"], 5),
                "stop": round(t["sl"], 5), "ziel": round(t["tp"], 5), "r_schatten": round(t["r"], 3) if t["r"] == t["r"] else "",
            }
            if reason:
                base.update({"entscheidung": "UEBERSPRUNGEN", "grund_skip": reason, "lots": 0, "gebuehr": 0.0,
                             "status": "uebersprungen", "pnl_netto": ""})
                rows.append(base)
                continue
            fee = round(q * rules.comm_per_lot, 2)
            spread = symbols[sym]["spread"]
            fill = t["entry"] + t["dir"] * spread / 2.0
            balance -= fee
            fees_cum += fee
            trades_today += 1
            day_traded = True
            trading_days.add(d)
            base.update({"entscheidung": "FOLGEN", "grund_skip": "", "lots": q, "gebuehr": fee, "status": "offen",
                         "pnl_netto": ""})
            rows.append(base)
            exit_bar = (t["exit_time"] - step) if t["exit_time"] is not None else None
            pos = Pos(sym, t["dir"], q, fill, t["sl"], t["tp"], T, exit_bar, t["exit"], t["why"],
                      abs(fill - t["sl"]) * q * pr.pv_at(t["entry"]), base)
            open_pos.append(pos)

        # --- Equity innerhalb der Kerze (schlechtester Kurs) gegen die FTMO-Grenzen
        if open_pos:
            worst = 0.0
            for pos in list(open_pos):
                bar = bar_idx[pos.sym].loc[T] if T in bar_idx[pos.sym].index else None
                if bar is None:
                    continue
                if pos.exit_bar == T and pos.why == "Stopp":
                    worst += _pnl(pos, pos.exit_px - pos.dir * symbols[pos.sym]["spread"] / 2.0, params[pos.sym])
                else:
                    worst += mark_worst(pos, bar)
            eq_worst = balance + worst
            low_eq_total = min(low_eq_total, eq_worst)
            day_floor = day_start_bal - rules.daily_limit
            if status == "AKTIV" and (eq_worst <= day_floor or eq_worst <= rules.floor):
                status = "NICHT_BESTANDEN"
                lim = day_floor if eq_worst <= day_floor else rules.floor
                for pos in list(open_pos):
                    bar = bar_idx[pos.sym].loc[T] if T in bar_idx[pos.sym].index else None
                    px = bar["low"] if pos.dir == 1 else bar["high"]
                    close_pos(pos, px, T + step, "FTMO-Verstoss")
                rows.append({"konto": account, "symbol": "-", "entscheidung": "VERSTOSS", "grund_skip":
                             f"Equity {eq_worst:.2f} beruehrt Grenze {lim:.2f}", "einstieg_zeit": str(T)})
                continue

        # --- regulaere Ausstiege dieser Kerze
        for pos in list(open_pos):
            if pos.exit_bar == T:
                close_pos(pos, pos.exit_px, T + step, pos.why)

        # --- Ziel erreicht?
        if status == "AKTIV" and not open_pos and balance >= rules.target and len(trading_days) >= rules.min_days:
            status = "BESTANDEN"

    # Tag abschliessen (letzte Zeile = laufender Tag)
    eq_end = balance
    if last_t is not None:
        for pos in open_pos:
            b = bar_idx[pos.sym]
            if last_t in b.index:
                eq_end += _pnl(pos, b.loc[last_t, "close"], params[pos.sym])
        finish_day(cur_day, eq_end)
    state = {
        "konto": account, "status": status, "saldo": round(balance, 2), "equity": round(eq_end, 2),
        "offene_positionen": [{"symbol": p.sym, "richtung": p.dir, "lots": p.qty, "einstieg": p.entry,
                               "stop": p.sl, "ziel": p.tp, "seit": str(p.t_entry)} for p in open_pos],
        "handelstage": len(trading_days), "gebuehren_kum": round(fees_cum, 2),
        "tiefste_equity": round(low_eq_total, 2), "tagesstart_saldo": round(day_start_bal, 2),
        "tagesgrenze": round(day_start_bal - rules.daily_limit, 2), "gesamtgrenze": round(rules.floor, 2),
        "trades_heute": trades_today, "verlust_trades_heute": loss_today,
        "letzte_kerze": str(last_t) if last_t is not None else None,
    }
    return rows, days, state
