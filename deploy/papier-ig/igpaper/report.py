"""STATUS.md: eine Seite, die Evelin ohne Rechnen lesen kann."""
from __future__ import annotations

import pandas as pd

BERLIN = "Europe/Berlin"


def _b(ts) -> str:
    try:
        return pd.Timestamp(ts).tz_convert(BERLIN).strftime("%d.%m. %H:%M")
    except Exception:  # noqa: BLE001
        return str(ts)


def status_md(cfg, rules, state, trades, sigs, now) -> str:
    L = [f"# Papierhandel Intraday Guide v5.2 (Cloud) — Stand {_b(now)} Berlin", "",
         "Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.",
         "Gold kommt als Futures-Kurs (GC=F, ein fester Aufschlag zum OANDA-Spot), Forex ohne Volumen (VWAP zeitgewichtet).", ""]
    if state["abruffehler"]:
        L += ["## Datenwarnung", *[f"- {s}: {e}" for s, e in state["abruffehler"].items()], ""]
    L += ["## Daten", *[f"- {s}: bis {_b(t) if t else 'keine Daten'} Berlin" for s, t in state["daten_bis"].items()], ""]
    L += ["## Konten", "", "| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |",
          "|---|---|---|---|---|---|---|---|"]
    for name, st in state["konten"].items():
        dist = st["equity"] - st["tagesgrenze"]
        ampel = "GRUEN" if dist > rules.ampel_green else "GELB" if dist > rules.ampel_yellow else "ROT"
        opn = ", ".join(f"{p['symbol']} {'LONG' if p['richtung'] == 1 else 'SHORT'} {p['lots']:g} Lot" for p in st["offene_positionen"]) or "-"
        L.append(f"| {name} | {st['status']} | {st['saldo']:.2f} | {st['equity']:.2f} | {dist:.0f} ({ampel}) | "
                 f"{st['trades_heute']} | {opn} | {st['handelstage']}/{rules.min_days} |")
    L += ["", "## Indikator jetzt (letzte fertige 15-min-Kerze)", "",
          "| Symbol/Variante | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |", "|---|---|---|---|---|---|---|---|"]
    for k, v in sorted(state["indikator"].items()):
        if "close" not in v:
            L.append(f"| {k} | keine Daten | | | | | | |")
            continue
        dr = {1: "LONG", -1: "SHORT", 0: "-"}.get(v.get("dir_show", 0), "-")
        L.append(f"| {k} | {_b(v['bar_close'])} | {v['close']:.5g} | {v['ampel']} | {dr} | "
                 f"{'' if v.get('stop') is None or v['stop'] != v['stop'] else format(v['stop'], '.5g')} | "
                 f"{'' if v.get('target') is None or v['target'] != v['target'] else format(v['target'], '.5g')} | "
                 f"{v['lots']:g} ({v['lots_why']}) |")
    today = pd.Timestamp(now).tz_convert(BERLIN).date()
    recent = [t for t in trades if t.get("einstieg_zeit") and pd.Timestamp(t["einstieg_zeit"]).tz_convert(BERLIN).date() >= today - pd.Timedelta(days=2)]
    L += ["", "## Trades der letzten Tage", ""]
    if not recent:
        L.append("Keine. NO TRADE ist der Standard.")
    else:
        L += ["| Konto | Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for t in recent:
            L.append(f"| {t.get('konto')} | {_b(t.get('einstieg_zeit'))} | {t.get('symbol')} | {t.get('richtung', '')} | {t.get('art', '')} | "
                     f"{t.get('entscheidung')}{' (' + t['grund_skip'] + ')' if t.get('grund_skip') else ''} | {t.get('lots', '')} | "
                     f"{t.get('einstieg', '')} | {t.get('ausstieg', '')} | {t.get('grund', t.get('status', ''))} | {t.get('pnl_netto', '')} |")
    return "\n".join(L) + "\n"
