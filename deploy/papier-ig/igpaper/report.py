"""STATUS.md: eine Seite, die Evelin ohne Rechnen lesen kann."""
from __future__ import annotations

import pandas as pd

BERLIN = "Europe/Berlin"


def _b(ts) -> str:
    try:
        return pd.Timestamp(ts).tz_convert(BERLIN).strftime("%d.%m. %H:%M")
    except Exception:  # noqa: BLE001
        return str(ts)


def status_md(cfg, rules, state, trades, sigs, now, extra=None) -> str:
    L = [f"# Papierhandel Intraday Guide v5.2 (Cloud) — Stand {_b(now)} Berlin", "",
         "Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.",
         {"oanda": "Kursquelle: **OANDA** (wie TradingView, mit Tick-Volumen).",
          "yahoo": "Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP "
                   "zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN."}.get(state.get("quelle"),
                                                                                            "Kursquelle: gemischt (siehe Datenwarnung)."), ""]
    for n in state.get("hinweise", []):
        L += [f"> {n}", ""]
    L += kurzfassung(rules, state, trades)
    if extra:
        L += extra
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
          "| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |", "|---|---|---|---|---|---|---|---|"]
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


def kurzfassung(rules, state, trades) -> list[str]:
    """Die wichtigsten Zahlen in einem Blick: Warnungen zuerst, dann je Konto eine Zeile und das Verlaufsbild."""
    L = []
    warn = []
    if state.get("veraltet"):
        warn.append("DATEN VERALTET: " + "; ".join(state["veraltet"]))
    bad = [n for n, ok in state.get("selbstpruefung", {}).items() if not ok]
    if bad:
        warn.append("SELBSTPRUEFUNG FEHLGESCHLAGEN: " + ", ".join(bad))
    for n, st in state["konten"].items():
        if st["status"] != "AKTIV":
            warn.append(f"{n}: {st['status']}")
    if warn:
        L += ["> [!WARNING]", *[f"> {w}" for w in warn], ""]
    else:
        L += ["> [!NOTE]", "> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.", ""]
    L += ["## Kurzfassung", "", "| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |",
          "|---|---|---|---|---|---|---|"]
    for n, st in state["konten"].items():
        mine = [float(t["pnl_netto"]) for t in trades if t.get("konto") == n and t.get("entscheidung") == "FOLGEN"
                and t.get("status") == "geschlossen"]
        dist = st["equity"] - st["tagesgrenze"]
        opn = ", ".join(f"{p['symbol']} {'L' if p['richtung'] == 1 else 'S'}" for p in st["offene_positionen"]) or "-"
        L.append(f"| **{n}** | {st['saldo']:.2f} | {st['equity'] - rules.balance:+.2f} ({(st['equity'] / rules.balance - 1) * 100:+.2f} %) | "
                 f"{dist:.0f} | {len(mine)} ({sum(x > 0 for x in mine)}) | {opn} | {st['handelstage']}/{rules.min_days} |")
    L += ["", "![Verlauf der Konten](equity.svg)", ""]
    return L


def equity_svg(trades, rules, names) -> str:
    """Saldo-Verlauf je Konto nach geschlossenen Trades (reines SVG, ohne Zusatzpakete). Linien: Start, Boden, Ziel."""
    W, H, ml, mr, mt, mb = 760, 250, 56, 16, 16, 28
    pal = ["#2f81f7", "#f0883e", "#3fb950", "#a371f7", "#d29922", "#8b949e", "#f778ba"]
    pts = {n: [] for n in names}
    for t in trades:
        if t.get("entscheidung") == "FOLGEN" and t.get("status") == "geschlossen" and t.get("konto") in pts:
            pts[t["konto"]].append((pd.Timestamp(t["ausstieg_zeit"]), float(t["pnl_netto"]) + 0.0))
    allt = [x[0] for v in pts.values() for x in v]
    if not allt:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="60"><text x="10" y="35" fill="#888" '
                f'font-family="sans-serif" font-size="14">Noch keine abgeschlossenen Trades.</text></svg>\n')
    t0, t1 = min(allt) - pd.Timedelta(hours=6), max(allt) + pd.Timedelta(hours=6)
    lo, hi = rules.balance * (1 - rules.dd_pct / 100) - 100, max(rules.target, rules.balance * 1.01) + 100
    X = lambda t: ml + (W - ml - mr) * (t - t0).total_seconds() / max(1.0, (t1 - t0).total_seconds())  # noqa: E731
    Y = lambda v: mt + (H - mt - mb) * (1 - (v - lo) / (hi - lo))  # noqa: E731
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="11">']
    for val, col, lab in ((rules.balance * (1 - rules.dd_pct / 100), "#f85149", "Boden"), (rules.balance, "#888", "Start"),
                          (rules.target, "#3fb950", "Ziel")):
        o.append(f'<line x1="{ml}" x2="{W - mr}" y1="{Y(val):.1f}" y2="{Y(val):.1f}" stroke="{col}" stroke-dasharray="4 3" opacity=".7"/>')
        o.append(f'<text x="4" y="{Y(val) + 4:.1f}" fill="{col}">{lab} {val:,.0f}</text>')
    d = t0.normalize() + pd.Timedelta(days=1)
    while d < t1:
        o.append(f'<text x="{X(d):.0f}" y="{H - 10}" fill="#888" text-anchor="middle">{d:%d.%m.}</text>')
        d += pd.Timedelta(days=max(1, int((t1 - t0).days / 8) + 1))
    for i, n in enumerate(names):
        bal, path = rules.balance, [(t0, rules.balance)]
        for t, pn in sorted(pts[n]):
            path += [(t, bal), (t, bal + pn)]
            bal += pn
        path.append((t1, bal))
        dash = ' stroke-dasharray="6 3"' if i % 2 else ""
        o.append('<polyline fill="none" stroke="%s" stroke-width="2"%s points="%s"/>' % (
            pal[i % len(pal)], dash, " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in path)))
        o.append(f'<text x="{ml + 6 + i * 106}" y="{mt + 10}" fill="{pal[i % len(pal)]}">{n} {bal:,.0f}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"
