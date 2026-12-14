"""Papier-Depot: Bargeld + Stückzahlen je Markt, Bewertung zum letzten Schlusskurs.

Wechselkurse werden wie im Backtest ignoriert (jeder Markt zählt in seiner Kursrendite, gedanklich
währungsgesichert). Bargeld bringt keinen Zins (vorsichtige Annahme wie in H22). Kosten: `cost_bps`
auf jeden gehandelten Betrag, vom Bargeld abgezogen.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .signal import as_date


@dataclass
class Book:
    name: str
    exposure: float                      # Anteil des NAV, der bei "alle long" investiert ist
    cash: float
    units: dict = field(default_factory=dict)        # ticker -> Stück
    last_price: dict = field(default_factory=dict)   # ticker -> [ISO-Datum, Kurs]
    rebalanced: dict = field(default_factory=dict)   # ticker -> 'YYYY-MM' der letzten Umschichtung

    def __post_init__(self):
        if not (0.0 < self.exposure <= 1.0):
            raise ValueError("exposure muss in (0, 1] liegen (kein Hebel)")

    def mark(self, prices: dict) -> None:
        """Übernimmt neuere Kurse: prices = {ticker: (datum, kurs)}. Ältere Kurse werden ignoriert."""
        for t, (d, p) in prices.items():
            d = as_date(d).isoformat()
            p = float(p)
            if not (p > 0):
                continue
            old = self.last_price.get(t)
            if old is None or d >= old[0]:
                self.last_price[t] = [d, p]

    def value(self, t: str) -> float:
        u = self.units.get(t, 0.0)
        if u == 0.0:
            return 0.0
        if t not in self.last_price:
            raise ValueError(f"Bestand in {t} ohne Kurs")
        return u * self.last_price[t][1]

    def nav(self) -> float:
        return self.cash + sum(self.value(t) for t in self.units)

    def invested(self) -> float:
        n = self.nav()
        return sum(self.value(t) for t in self.units) / n if n else 0.0

    def trade_to(self, t: str, target_value: float, cost_bps: float) -> dict | None:
        """Bringt den Bestand in `t` auf `target_value` zum letzten Kurs. Gibt die Handelszeile zurück."""
        if target_value < 0:
            raise ValueError("kein Leerverkauf")
        d, p = self.last_price[t]
        cur = self.value(t)
        delta = target_value - cur
        if abs(delta) < 1e-9:
            return None
        cost = abs(delta) * cost_bps / 1e4
        self.units[t] = target_value / p
        if self.units[t] == 0.0:
            del self.units[t]
        self.cash -= delta + cost
        return {"book": self.name, "ticker": t, "price_date": d, "price": p,
                "side": "KAUF" if delta > 0 else "VERKAUF", "notional": round(delta, 2),
                "units_after": self.units.get(t, 0.0), "cost": round(cost, 4)}

    def to_dict(self) -> dict:
        return {"name": self.name, "exposure": self.exposure, "cash": self.cash, "units": self.units,
                "last_price": self.last_price, "rebalanced": self.rebalanced}

    @classmethod
    def from_dict(cls, d: dict) -> "Book":
        return cls(name=d["name"], exposure=float(d["exposure"]), cash=float(d["cash"]),
                   units=dict(d.get("units", {})), last_price=dict(d.get("last_price", {})),
                   rebalanced=dict(d.get("rebalanced", {})))
