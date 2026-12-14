"""Prop-Challenge-Simulation (Monte-Carlo) mit realistischen Firmenregeln.

Deterministisch bei festem Startwert. Rechnet in Geld (Kontowaehrung), nicht in %.
Regeln laut research/intraday/R7_prop_regeln_2026.md (Stand 2026-11-06), vor jedem Kauf
im Dashboard der Firma gegenpruefen.

Modell je Handelstag: eine Liste von Trade-Ergebnissen in R (Vielfache des Risikos).
Jeder Trade wird nacheinander verbucht. Optional faellt die Equity waehrend eines Trades
vorher um ``mae_r`` R (Zwischentief), das gegen Tageslimit und Drawdown-Boden geprueft wird.

Drawdown-Arten:
- ``static``:   Boden = Start - max_loss (FTMO 2-Step)
- ``eod``:      Boden = hoechster Tagesschluss-Saldo - max_loss, Pruefung in Echtzeit (Topstep)
- ``intraday``: Boden = hoechste Equity - max_loss, steigt auch innerhalb des Tages
Mit ``lock_at_start`` steigt ein trailing Boden hoechstens bis zum Startsaldo.

Tageslimit: ``daily_hard`` = Konto weg (FTMO), sonst Pause bis zum naechsten Tag (Topstep,
Verlust wird bei der Grenze glattgestellt).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Callable, Sequence

import numpy as np

PASS, FAIL, TIMEOUT = 1, -1, 0


@dataclass(frozen=True)
class PhaseRules:
    name: str
    start: float
    target: float | None          # Gewinnziel als Betrag ueber Start; None = kein Ziel (funded)
    max_loss: float               # Betrag
    dd_mode: str = "static"       # static | eod | intraday
    lock_at_start: bool = False
    daily_loss: float | None = None
    daily_hard: bool = True
    min_days: int = 0
    max_days: int = 120
    consistency: float | None = None  # bester Tag < Anteil am Gesamtgewinn (Topstep 0.55)

    def __post_init__(self):
        if self.dd_mode not in ("static", "eod", "intraday"):
            raise ValueError(f"dd_mode unbekannt: {self.dd_mode}")
        if self.max_loss <= 0 or self.start <= 0:
            raise ValueError("start und max_loss muessen > 0 sein")
        if self.consistency is not None and not 0 < self.consistency < 1:
            raise ValueError("consistency muss zwischen 0 und 1 liegen")


def ftmo_2step(start: float = 100_000.0, max_days: int = 120) -> list[PhaseRules]:
    """FTMO 2-Step: Ziel 10 % / 5 %, Tag 5 % hart, Max 10 % statisch, 4 Mindesttage."""
    base = PhaseRules("FTMO Phase 1", start, 0.10 * start, 0.10 * start, "static", False,
                      0.05 * start, True, 4, max_days, None)
    return [base, replace(base, name="FTMO Phase 2", target=0.05 * start)]


def ftmo_funded(start: float = 100_000.0, max_days: int = 120) -> list[PhaseRules]:
    return [PhaseRules("FTMO funded", start, None, 0.10 * start, "static", False,
                       0.05 * start, True, 0, max_days, None)]


def topstep_50k(max_days: int = 120, dll: bool = True) -> list[PhaseRules]:
    """Topstep Combine 50K: +3.000, MLL 2.000 EOD mit Lock, DLL 1.000 weich, Konsistenz 55 %."""
    return [PhaseRules("Topstep 50K Combine", 50_000.0, 3_000.0, 2_000.0, "eod", True,
                       1_000.0 if dll else None, False, 2, max_days, 0.55)]


def topstep_xfa_50k(max_days: int = 120) -> list[PhaseRules]:
    """Express Funded: Saldo 0, MLL -2.000 EOD-trailing, Lock bei 0 (als Start 50.000 gerechnet)."""
    return [PhaseRules("Topstep 50K XFA", 50_000.0, None, 2_000.0, "eod", True,
                       1_000.0, False, 0, max_days, None)]


@dataclass(frozen=True)
class Sizing:
    """Risiko je Trade.

    ``risk``: gewuenschtes Risiko in Geld. Mit ``ea_cap`` rechnet es wie IG v5/v6:
    Risiko <= Puffer zum Boden / (k * max_losses + 1), <= Rest des Tageslimits,
    <= Rest des eigenen Tagesstopps (``own_day_stop``). k = CRV + 1 bei intraday-trailing, sonst 1.
    ``min_risk``: darunter wird kein Trade eroeffnet (Lot-Minimum).
    """
    risk: float
    ea_cap: bool = False
    max_losses: int = 2
    rr: float = 2.0
    own_day_stop: float | None = None
    min_risk: float = 0.0


@dataclass
class PhaseResult:
    outcome: int
    days: int
    trading_days: int
    profit: float
    best_day: float


def _floor(rules: PhaseRules, peak: float) -> float:
    if rules.dd_mode == "static":
        return rules.start - rules.max_loss
    f = peak - rules.max_loss
    if rules.lock_at_start:
        f = min(f, rules.start)
    return f


def _risk_now(s: Sizing, rules: PhaseRules, bal: float, floor: float, day_pnl: float) -> float:
    r = s.risk
    if s.ea_cap:
        k = s.rr + 1.0 if rules.dd_mode == "intraday" else 1.0
        r = min(r, (bal - floor) / (k * s.max_losses + 1.0))
        loss_today = min(day_pnl, 0.0)
        if rules.daily_loss is not None:
            r = min(r, rules.daily_loss + loss_today)
        if s.own_day_stop is not None:
            r = min(r, s.own_day_stop + loss_today)
    return r if r > max(s.min_risk, 0.0) else 0.0


def simulate_phase(rules: PhaseRules, sizing: Sizing, day_source: Callable[[np.random.Generator], Sequence[float]],
                   rng: np.random.Generator, mae_r: float = 0.0) -> PhaseResult:
    """Ein Pfad einer Phase. ``day_source(rng)`` liefert die R-Ergebnisse eines Handelstags."""
    bal = rules.start
    peak = rules.start            # eod: hoechster Tagesschluss; intraday: hoechste Equity
    floor = _floor(rules, peak)
    trading_days = 0
    best_day = 0.0
    for d in range(rules.max_days):
        day_start = bal
        day_pnl = 0.0
        traded = False
        losses = 0
        for r in day_source(rng):
            if sizing.ea_cap and losses >= sizing.max_losses:
                break
            risk = _risk_now(sizing, rules, bal, floor, day_pnl)
            if risk <= 0:
                break
            traded = True
            # Zwischentief waehrend des Trades (Equity-Pruefung in Echtzeit)
            if mae_r > 0:
                low = bal - min(mae_r, 1.0) * risk
                if low <= floor:
                    return PhaseResult(FAIL, d + 1, trading_days + 1, low - rules.start, best_day)
                if rules.daily_loss is not None and low - day_start <= -rules.daily_loss and rules.daily_hard:
                    return PhaseResult(FAIL, d + 1, trading_days + 1, low - rules.start, best_day)
            pnl = r * risk
            # weiches Tageslimit: Glattstellung genau an der Grenze
            if rules.daily_loss is not None and not rules.daily_hard and day_pnl + pnl < -rules.daily_loss:
                pnl = -rules.daily_loss - day_pnl
            bal += pnl
            day_pnl += pnl
            if r < 0:
                losses += 1
            if rules.dd_mode == "intraday":
                peak = max(peak, bal)
                floor = _floor(rules, peak)
            if bal <= floor + 1e-9:
                return PhaseResult(FAIL, d + 1, trading_days + 1, bal - rules.start, max(best_day, day_pnl))
            if rules.daily_loss is not None and day_pnl <= -rules.daily_loss + 1e-9:
                if rules.daily_hard:
                    return PhaseResult(FAIL, d + 1, trading_days + 1, bal - rules.start, best_day)
                break                                    # Pause bis morgen
            if rules.target is not None and _target_met(rules, bal, max(best_day, day_pnl)):
                break                                    # Ziel erreicht: heute nicht weiter riskieren
        if traded:
            trading_days += 1
        best_day = max(best_day, day_pnl)
        if rules.dd_mode == "eod":
            peak = max(peak, bal)
            floor = _floor(rules, peak)
        if rules.target is not None and _target_met(rules, bal, best_day):
            # Mindesttage: ohne Risiko mit Kleinst-Trades auffuellen (uebliche Praxis)
            extra = max(0, rules.min_days - trading_days)
            return PhaseResult(PASS, d + 1 + extra, trading_days + extra, bal - rules.start, best_day)
    return PhaseResult(TIMEOUT, rules.max_days, trading_days, bal - rules.start, best_day)


def _target_met(rules: PhaseRules, bal: float, best_day: float) -> bool:
    profit = bal - rules.start
    need = rules.target
    if rules.consistency is not None and best_day > 0:
        need = max(need, best_day / rules.consistency)
    return profit >= need - 1e-9


@dataclass
class McResult:
    paths: int
    passed: float        # Anteil, alle Phasen bestanden (bei funded: ueberlebt)
    failed: float        # Anteil Ruin (Grenze verletzt)
    timeout: float
    days_pass_mean: float
    profit_mean: float   # mittlerer Gewinn am Ende (nur letzte Phase, alle Pfade)
    phase_pass: list[float]


def run_mc(phases: Sequence[PhaseRules], sizing: Sizing | Sequence[Sizing],
           day_source: Callable[[np.random.Generator], Sequence[float]], paths: int = 20_000,
           seed: int = 1, mae_r: float = 0.0) -> McResult:
    sizes = list(sizing) if isinstance(sizing, (list, tuple)) else [sizing] * len(phases)
    if len(sizes) != len(phases):
        raise ValueError("je Phase eine Sizing-Angabe")
    rng = np.random.default_rng(seed)
    n_pass = n_fail = n_to = 0
    days_sum = 0
    profit_sum = 0.0
    phase_pass = [0] * len(phases)
    for _ in range(paths):
        days = 0
        all_ok = True
        res = None
        for i, (ph, sz) in enumerate(zip(phases, sizes)):
            res = simulate_phase(ph, sz, day_source, rng, mae_r)
            days += res.days
            # Phase mit Ziel: bestanden = Ziel erreicht; funded (ohne Ziel): bis zum Zeitdeckel ueberlebt
            ok = res.outcome == PASS if ph.target is not None else res.outcome == TIMEOUT
            if not ok:
                all_ok = False
                break
            phase_pass[i] += 1
        profit_sum += res.profit
        if all_ok:
            n_pass += 1
            days_sum += days
        elif res.outcome == FAIL:
            n_fail += 1
        else:
            n_to += 1
    return McResult(paths, n_pass / paths, n_fail / paths, n_to / paths,
                    days_sum / n_pass if n_pass else float("nan"), profit_sum / paths,
                    [p / paths for p in phase_pass])


# ------------------------------------------------------------------ Tages-Generatoren

def ea_day_source(edge: float, rr: float = 2.0, slots: int = 3, p_signal: float = 0.35,
                  max_losses: int = 2) -> Callable[[np.random.Generator], list[float]]:
    """Profil IG v5/v6: bis zu ``slots`` Gelegenheiten, je ``p_signal``; Ergebnis +rr oder -1 R.

    Gewinnwahrscheinlichkeit p = (1 + edge) / (rr + 1), damit E[R] = edge.
    Nach ``max_losses`` Verlusten ist der Tag vorbei (Regel des EA).
    """
    p_win = (1.0 + edge) / (rr + 1.0)
    if not 0.0 < p_win < 1.0:
        raise ValueError("edge passt nicht zum CRV")

    def src(rng: np.random.Generator) -> list[float]:
        out: list[float] = []
        losses = 0
        for _ in range(slots):
            if losses >= max_losses:
                break
            if rng.random() < p_signal:
                win = rng.random() < p_win
                out.append(rr if win else -1.0)
                losses += 0 if win else 1
        return out
    return src


def bootstrap_day_source(days: Sequence[Sequence[float]], shift: float = 0.0
                         ) -> Callable[[np.random.Generator], list[float]]:
    """Zieht ganze Handelstage (mit Zuruecklegen) aus echten Trade-Tagen; ``shift`` wird je Trade abgezogen."""
    pool = [list(d) for d in days]
    if not pool:
        raise ValueError("keine Tage")

    def src(rng: np.random.Generator) -> list[float]:
        return [r - shift for r in pool[int(rng.integers(len(pool)))]]
    return src


def load_ea_trade_days(path: str | Path) -> list[list[float]]:
    """Liest die Trade-CSV des IG-EA (``InpDumpTag``: time;dir;net;R;volume) und gruppiert nach Werktagen.

    Werktage ohne Trade zwischen erstem und letztem Trade zaehlen als leere Tage (wie IG_PropMC.mq5).
    """
    rows: list[tuple[date, float]] = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for rec in csv.DictReader(fh, delimiter=";"):
            t = datetime.strptime(rec["time"].strip()[:10], "%Y.%m.%d").date()
            rows.append((t, float(rec["R"])))
    if not rows:
        raise ValueError("CSV ohne Trades")
    rows.sort(key=lambda x: x[0])
    out: list[list[float]] = []
    k = 0
    d = rows[0][0]
    while k < len(rows):          # bis alle Trades verbucht sind (auch ein Wochenend-Trade am Ende)
        if d.weekday() < 5:
            day: list[float] = []
            while k < len(rows) and rows[k][0] <= d:   # Wochenend-Trades landen im naechsten Werktag
                day.append(rows[k][1])
                k += 1
            out.append(day)
        d += timedelta(days=1)
    return out
