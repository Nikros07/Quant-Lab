"""Python-Nachbau der Lot-Rechnung des EA TrendFilter_MA12_v3.mq5 (CalcLots, v3.11).

Zweck: Grenzfaelle der Lotgroesse ohne MT5 pruefen (Rundung auf Lot-Schritt,
Mindest-/Hoechstlot, Verhalten unter dem Minimum). Reine Nachbildung, kein
Handel, keine Broker-Anbindung. Die Zeilenangaben beziehen sich auf
deploy/mt5/TrendFilter_MA12_v3.mq5 (Stand v3.11; Zeilen ungefaehr, nach v3.11 verschoben).

Aufruf als Skript: gibt ein paar Beispielfaelle aus.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class SymbolSpec:
    """Broker-Symboldaten, wie sie CalcLots per SymbolInfoDouble liest (Z. 706-708, 715-717)."""

    vmin: float          # SYMBOL_VOLUME_MIN
    vmax: float          # SYMBOL_VOLUME_MAX
    vstep: float         # SYMBOL_VOLUME_STEP
    ask: float           # SYMBOL_ASK
    tick_value: float    # SYMBOL_TRADE_TICK_VALUE
    tick_size: float     # SYMBOL_TRADE_TICK_SIZE


def normalize_double(x: float, digits: int) -> float:
    """MQL5 NormalizeDouble: kaufmaennisch runden (Hälfte weg von null)."""
    f = 10.0 ** digits
    return math.copysign(math.floor(abs(x) * f + 0.5) / f, x)


def lot_digits(vstep: float) -> int:
    """Nachbau LotDigits (v3.11, E): Nachkommastellen des Lot-Schritts; Schritt <= 0 -> 2."""
    if vstep <= 0.0:
        return 2
    d = 0
    x = vstep
    while d < 8 and abs(x - round(x)) > 1e-9:
        x *= 10.0
        d += 1
    return d


def calc_lots(
    spec: SymbolSpec,
    equity: float,
    weight: float = 1.0,
    exposure: float = 1.0,
    fixed_lots: float = 0.0,
) -> float:
    """Nachbau von CalcLots(weight) (Z. 704-734). Rueckgabe 0.0 = kein Kauf."""
    vmin, vmax, vstep = spec.vmin, spec.vmax, spec.vstep      # Z. 706-708
    target_nominal = 0.0                                       # Z. 710
    notional_per_lot = 0.0
    if fixed_lots > 0.0:                                       # Z. 711: if(InpFixedLots > 0.0)
        lots = fixed_lots                                      # Z. 712
    else:
        price, tv, ts = spec.ask, spec.tick_value, spec.tick_size   # Z. 715-717
        if price <= 0.0 or tv <= 0.0 or ts <= 0.0:             # Z. 718-719
            return 0.0
        notional_per_lot = price * (tv / ts)                   # Z. 720
        target_nominal = equity * exposure * weight            # Z. 721
        lots = target_nominal / notional_per_lot               # Z. 722
    if vstep > 0.0:                                            # Z. 724
        lots = math.floor(lots / vstep + 1e-9) * vstep         # Z. 725 (abrunden mit Epsilon)
    # Z. 726: unter Minimum und Minimum > 125 % des Solls -> kein Kauf (nur ohne Fixed Lots)
    if fixed_lots <= 0.0 and lots < vmin and vmin * notional_per_lot > 1.25 * target_nominal:
        return 0.0                                             # Z. 730
    # v3.11 (D): feste Lots unter Minimum und Minimum > 125 % der festen Lots -> kein Kauf
    if fixed_lots > 0.0 and lots < vmin and vmin > 1.25 * fixed_lots + 1e-12:
        return 0.0
    lots = max(vmin, min(vmax, lots))                          # sonst Aufrunden auf Minimum
    return normalize_double(lots, lot_digits(vstep))           # v3.11 (E): Stellen des Lot-Schritts


if __name__ == "__main__":
    # Beispiel: Index-CFD, 1 Lot = 1 x Kurs (tick_value/tick_size = 1)
    s = SymbolSpec(vmin=0.01, vmax=100.0, vstep=0.01, ask=5000.0, tick_value=0.1, tick_size=0.1)
    for eq in (1_000, 10_000, 50_000, 100_000):
        print(f"Equity {eq:>7}: {calc_lots(s, eq):.2f} Lot")
