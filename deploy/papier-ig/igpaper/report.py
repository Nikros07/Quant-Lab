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
         {"oanda": "Kursquelle: **OANDA** (wie TradingView, mit Tick-Volumen).",
          "yahoo": "Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP "
                   "zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN."}.get(state.get("quelle"),
                                                                                            "Kursquelle: gemischt (siehe Datenwarnung)."), ""]
    for n in state.get("hinweise", []):
        L += [f"> {n}", ""]
    if state["abruffehler"]:
        L += ["## Datenwarnung", *[f"- {s}: {e}" for s, e in state["abruffehler"].items()], ""]
    L += ["## Daten", *[f"- {s}: bis {_b(t) if t else 'keine Daten'} Berlin" for s, t in state["daten_bis"].items()]]
    for s_, g in state.get("luecken", {}).items():
        if g:
            L.append(f"- **Luecken {s_}:** {len(g)} (Handelszeit 07-17 UTC), zuletzt {_b(g[-1][0])} bis {_b(g[-1][1])} Berlin")
    L.append("")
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
    done = [t for t in trades if t.get("entscheidung") == "FOLGEN" and t.get("status") == "geschlossen"]
    L += ["", "## Bilanz (seit Start)", "", "| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |",
          "|---|---|---|---|---|---|---|"]
    for name in state["konten"]:
        mine = [t for t in done if t["konto"] == name]
        pn = [float(t["pnl_netto"]) for t in mine]
        skipped = sum(1 for t in trades if t.get("konto") == name and t.get("entscheidung") == "UEBERSPRUNGEN")
        if pn:
            L.append(f"| {name} | {len(pn)} | {sum(x > 0 for x in pn)} von {len(pn)} | {sum(pn):.2f} | {max(pn):.2f} | {min(pn):.2f} | {skipped} |")
        else:
            L.append(f"| {name} | 0 | - | 0.00 | - | - | {skipped} |")
    L += ["", "Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.",
          "", "## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)", ""]
    shown = [t for t in trades if t.get("konto") == next(iter(state["konten"]), None) and t.get("einstieg_zeit")]
    shown = sorted(shown, key=lambda t: str(t["einstieg_zeit"]), reverse=True)[:25]
    if not shown:
        L.append("Keine. NO TRADE ist der Standard.")
    else:
        L += ["| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for t in shown:
            skip = f" ({t['grund_skip']})" if t.get("grund_skip") else ""
            L.append(f"| {_b(t.get('einstieg_zeit'))} | {t.get('symbol')} | {t.get('richtung', '')} | {t.get('art', '')} | "
                     f"{t.get('entscheidung')}{skip} | {t.get('lots', '')} | {t.get('einstieg', '')} | {t.get('ausstieg', '')} | "
                     f"{t.get('grund', t.get('status', ''))} | {t.get('pnl_netto', '')} |")
    return "\n".join(L) + "\n"
