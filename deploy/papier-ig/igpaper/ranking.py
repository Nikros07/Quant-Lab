"""Rangliste der Varianten-Konten (Hintergrund-Papierkonten) und die zwei Anzeige-Plaetze "Top 2".

Regeln (mit Evelin vereinbart, 2026-12-21):
- Gewertet wird das Netto-Ergebnis je abgeschlossenem Trade in R (pnl_netto / Risiko 50 USD) nach den Kosten des Papierkontos.
- Rangfolge nach der unteren Vertrauensgrenze (Mittel-R minus 1 Standardfehler): wenige Trades koennen nicht oben stehen, nur weil zwei gluecklich liefen.
- Top 2 gibt es erst, wenn eine Variante mindestens 30 abgeschlossene Trades hat. Vorher steht dort "noch zu wenige Trades".
- Wechsel der Top 2 hoechstens einmal je 7 Tage. Dazwischen bleibt die Anzeige stehen, auch wenn die Rangliste sich bewegt.
- Der Muenzwurf (Zufalls-Einstiege, gleiche Stop/Ziel-Regeln) steht immer als Vergleich dabei und wird nie in die Top 2 gewaehlt.
- Die Rangliste zeigt nur, wer bisher vorn liegt. Mit vielen Varianten liegt irgendeine allein durch Zufall vorn; bewertet wird eine
  Variante erst nach den Kriterien aus docs/HYPOTHESEN.md (H-ID5/H-GA2: ab 60 Trades, schlaegt Hauptlinie und Muenzwurf).
Nur Papiergeld. Reine Funktion der Trades und des Vorzustands, deterministisch.
"""
from __future__ import annotations

import math

import pandas as pd

RISK_USD = 50.0
MIN_TRADES = 30
HOLD_DAYS = 7
TOP_K = 2


def closed_r(trades: list[dict], konto: str) -> list[float]:
    """R je abgeschlossenem, gefolgtem Trade eines Kontos, in Ausstiegsreihenfolge."""
    rows = [t for t in trades if t.get("konto") == konto and t.get("entscheidung") == "FOLGEN" and t.get("status") == "geschlossen"
            and t.get("pnl_netto") not in ("", None)]
    rows.sort(key=lambda t: str(t.get("ausstieg_zeit")))
    return [float(t["pnl_netto"]) / RISK_USD for t in rows]


def score(rs: list[float]) -> dict:
    n = len(rs)
    if n == 0:
        return {"n": 0, "mean": float("nan"), "se": float("nan"), "lcb": float("nan"), "hit": float("nan")}
    m = sum(rs) / n
    if n < 2:
        return {"n": n, "mean": m, "se": float("nan"), "lcb": float("nan"), "hit": sum(x > 0 for x in rs) / n}
    sd = math.sqrt(sum((x - m) ** 2 for x in rs) / (n - 1))
    se = sd / math.sqrt(n)
    return {"n": n, "mean": m, "se": se, "lcb": m - se, "hit": sum(x > 0 for x in rs) / n}


def rank_table(trades: list[dict], names: list[str]) -> list[dict]:
    """Zeilen je Konto mit Kennzahlen, sortiert: erst die mit >= MIN_TRADES nach lcb absteigend, dann der Rest nach Trades."""
    rows = []
    for n in names:
        s = score(closed_r(trades, n))
        s["konto"] = n
        s["gewertet"] = s["n"] >= MIN_TRADES and math.isfinite(s["lcb"])
        rows.append(s)
    rows.sort(key=lambda r: (not r["gewertet"], -(r["lcb"] if r["gewertet"] else 0.0), -r["n"], r["konto"]))
    return rows


def update_top(rows: list[dict], prev: dict | None, now: pd.Timestamp, k: int = TOP_K, hold_days: int = HOLD_DAYS,
               min_trades: int = MIN_TRADES) -> dict:
    """Neuer Zustand {top, letzter_wechsel, hinweis}. Wechsel nur, wenn die letzte Aenderung >= hold_days her ist."""
    prev = prev or {}
    cur = list(prev.get("top", []))
    last = pd.Timestamp(prev["letzter_wechsel"]) if prev.get("letzter_wechsel") else None
    eligible = [r["konto"] for r in rows if r["n"] >= min_trades and r["gewertet"]]
    want = eligible[:k]
    out = {"top": cur, "letzter_wechsel": prev.get("letzter_wechsel"), "hinweis": ""}
    if len(want) < k and not cur:
        out["hinweis"] = f"Noch zu wenige Trades: Top {k} gibt es ab {min_trades} abgeschlossenen Trades je Variante."
        return out
    if not cur:
        if len(want) >= k:
            out.update(top=want, letzter_wechsel=str(now), hinweis="Top 2 erstmals festgelegt.")
        return out
    # Mitglieder, die gestrichen wurden oder nicht mehr existieren, bleiben (Anzeige stabil), Wechsel regelt die Sperrfrist
    if set(want) != set(cur) and len(want) >= k:
        if last is None or (now - last) >= pd.Timedelta(days=hold_days):
            out.update(top=want, letzter_wechsel=str(now), hinweis="Top 2 gewechselt (Sperrfrist von 7 Tagen abgelaufen).")
        else:
            days = (pd.Timedelta(days=hold_days) - (now - last)).total_seconds() / 86400
            out["hinweis"] = f"Rangliste hat sich bewegt, Wechsel fruehestens in {days:.1f} Tagen."
    return out


def ranking_md(rows: list[dict], top_state: dict, desc: dict[str, str], coin_rows: list[dict], main_rows: list[dict],
               accounts: dict[str, dict], now_text: str) -> str:
    L = [f"# Rangliste der Varianten — Stand {now_text} Berlin", "",
         "Nur Papiergeld. R = Netto-Ergebnis je Trade durch 50 USD Risiko, nach Spread und Gebuehr. Rang nach unterer Vertrauensgrenze "
         "(Mittel-R minus 1 Standardfehler). Top 2 erst ab 30 abgeschlossenen Trades, Wechsel hoechstens einmal je 7 Tage.", "",
         f"**Top 2 jetzt:** {', '.join(top_state.get('top', [])) or '-'}. {top_state.get('hinweis', '')}", ""]

    def line(r, extra=""):
        a = accounts.get(r["konto"], {})
        sal = f"{a['saldo']:.0f}" if a.get("saldo") is not None else "-"
        mean = "-" if r["n"] == 0 else f"{r['mean']:+.2f}"
        lcb = "-" if not math.isfinite(r["lcb"]) else f"{r['lcb']:+.2f}"
        flag = "" if r["n"] >= MIN_TRADES else f" (noch {MIN_TRADES - r['n']} bis zur Wertung)"
        return f"| {r['konto']}{extra} | {r['n']}{flag} | {mean} | {lcb} | {sal} | {desc.get(r['konto'], '')} |"
    L += ["## Varianten", "", "| Konto | Trades | Mittel-R | untere Grenze | Saldo | Einstellung |", "|---|---|---|---|---|---|"]
    L += [line(r, " ★" if r["konto"] in top_state.get("top", []) else "") for r in rows]
    L += ["", "## Vergleich: Hauptkonten und Muenzwurf", "", "| Konto | Trades | Mittel-R | untere Grenze | Saldo | Einstellung |", "|---|---|---|---|---|---|"]
    L += [line(r) for r in main_rows + coin_rows]
    L += ["", "Hinweis: Mit vielen Varianten liegt eine allein durch Zufall vorn; der Muenzwurf zeigt, wie weit Zufall traegt. "
          "Ein Vorteil gilt erst, wenn eine Variante nach 60 Trades die Hauptlinie und die Muenzwuerfe schlaegt (Kriterien H-ID5/H-GA2).", ""]
    return "\n".join(L) + "\n"
