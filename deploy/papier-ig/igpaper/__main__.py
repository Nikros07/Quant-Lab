"""Aufruf: python -m igpaper [--dir log] [--offline] [--now 2026-12-03T10:30:00Z]

Holt Kerzen (Yahoo), schreibt sie ins Archiv, rechnet die Signale der Indikator-Variante Full und Lite neu durch
und fuehrt je ein FTMO-Papierkonto. Alles Abgeleitete wird bei jedem Lauf komplett neu aus dem Archiv berechnet.
Nur Papiergeld: kein Broker, keine Orders, keine Schluessel.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd

from . import data
from .configcheck import validate
from .engine import Params, run
from .ledger import Rules, simulate
from . import ranking
from .report import equity_svg, status_md

ROOT = Path(__file__).resolve().parent.parent
SIG_FROM = pd.Timestamp("2026-12-01", tz="UTC")   # Start des TradingView-Tests, fuer den Abgleich


def load_config(path: Path | None = None) -> dict:
    return json.loads((path or ROOT / "config.json").read_text(encoding="utf-8"))


def make_rules(cfg: dict) -> Rules:
    f = dict(cfg["ftmo"])
    f["entry_windows_berlin"] = tuple(tuple(w) for w in f.get("entry_windows_berlin", ()))
    return Rules(**f)


def make_params(cfg: dict, sym: str, variant: str, rules: Rules, overrides: dict | None = None) -> Params:
    s = cfg["symbols"][sym]
    base = Params(pv=s["pv"], lot_step=s.get("lot_step", 0.01), min_lot=s.get("min_lot", 0.01),
                  comm_lot=rules.comm_per_lot,   # Full und Lite zahlen gleich viel
                  risk_money=rules.balance * rules.risk_pct / 100.0, max_lev=s.get("lev", 0), acct=rules.balance)
    if s.get("pv_jpy"):
        base = replace(base, pv_jpy=True)
    if overrides:
        base = replace(base, **overrides)
    return base.for_variant(variant)


def run_gap_note(prev_lauf, now: pd.Timestamp, limit_min: int = 90) -> str | None:
    """Hinweis, wenn der vorige Lauf am selben Handelstag (Mo-Fr 06-17 UTC) laenger als `limit_min` her ist.

    Ursache ist fast immer GitHub: Zeitplaene werden bei Last verspaetet oder verworfen. Nichts geht verloren, weil jeder Lauf die
    ganze Historie neu rechnet; die Notiz zeigt nur, dass die Anzeige zwischendurch nicht aktuell war.
    """
    if not prev_lauf:
        return None
    try:
        prev = pd.Timestamp(prev_lauf)
        prev = prev.tz_localize("UTC") if prev.tzinfo is None else prev.tz_convert("UTC")
    except (ValueError, TypeError):
        return None
    same_day = prev.date() == now.date() and now.day_of_week < 5 and 6 <= prev.hour <= 17 and 6 <= now.hour <= 17
    gap = (now - prev).total_seconds() / 60
    if same_day and gap > limit_min:
        return (f"Lauefluecke: der vorige Lauf war vor {gap:.0f} min (GitHub hat Zeitplan-Laeufe verspaetet oder verworfen). "
                "Signale und Trades sind aus den Kerzen nachgerechnet, nichts verpasst.")
    return None


def _berlin(ts: pd.Timestamp) -> str:
    return ts.tz_convert("Europe/Berlin").strftime("%d.%m. %H:%M")


def variants_section(rows, top_state, var_names, coin_names, trades) -> list[str]:
    """Kurzer Abschnitt fuer STATUS.md: Top 2 der Varianten und der Muenzwurf als Vergleich."""
    by = {r["konto"]: r for r in rows}
    L = ["## Varianten im Hintergrund", "",
         f"{len(var_names)} Varianten laufen mit; hier nur die Top 2 (erst ab {ranking.MIN_TRADES} Trades, Wechsel hoechstens einmal je Woche). "
         "Alle: RANGLISTE.md.", ""]
    if top_state.get("top"):
        L += ["| Top | Trades | Mittel-R | untere Grenze |", "|---|---|---|---|"]
        for n in top_state["top"]:
            r = by.get(n)
            if r:
                L.append(f"| {n} | {r['n']} | {r['mean']:+.2f} | {r['lcb']:+.2f} |")
    else:
        best = max((r["n"] for r in rows), default=0)
        L.append(f"Noch keine Top 2: {top_state.get('hinweis', '')} (meiste Trades bei einer Variante: {best}).")
    c = ranking.rank_table(trades, coin_names)
    if c:
        L += ["", "Vergleich Muenzwurf (Zufalls-Einstiege, gleiche Stop/Ziel-Regeln): " +
              "; ".join(f"{r['konto']}: {r['n']} Trades, Mittel-R {'-' if r['n'] == 0 else format(r['mean'], '+.2f')}" for r in c)]
    L.append("")
    return L


def _write(path: Path, cols: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


SIG_COLS = ["variante", "symbol", "richtung", "art", "signal_zeit", "einstieg_zeit", "einstieg", "stop", "ziel",
            "ausstieg_zeit", "ausstieg", "grund", "r"]
TRADE_COLS = ["konto", "symbol", "richtung", "art", "entscheidung", "grund_skip", "signal_zeit", "einstieg_zeit",
              "einstieg", "stop", "ziel", "lots", "gebuehr", "ausstieg_zeit", "ausstieg", "grund", "pnl_brutto",
              "pnl_netto", "r_schatten", "status"]
DAY_COLS = ["datum", "konto", "tagesstart_saldo", "equity_ende", "tages_pnl", "tagesgrenze_equity",
            "gesamtgrenze_equity", "distanz_tagesgrenze", "ampel", "handelstag", "handelstage_summe", "gewinn_gesamt",
            "gebuehren_kum", "fall", "notiz"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="igpaper")
    ap.add_argument("--dir", default=str(ROOT / "log"))
    ap.add_argument("--config", default=None)
    ap.add_argument("--offline", action="store_true", help="nur Archiv, kein Abruf (Tests, Wiederholung)")
    ap.add_argument("--now", default=None, help="Rechenzeitpunkt (UTC), Standard: jetzt")
    ap.add_argument("--check-config", action="store_true", help="nur config.json pruefen und beenden (0 = in Ordnung, 4 = Fehler)")
    a = ap.parse_args(argv)
    out = Path(a.dir)
    cfg = load_config(Path(a.config) if a.config else None)
    probleme = validate(cfg)
    if probleme:
        print("FEHLER config.json:\n" + "\n".join(f"- {p}" for p in probleme))
        return 4
    if a.check_config:
        print(f"config.json in Ordnung: {len(cfg['accounts'])} Konten, {len(cfg['symbols'])} Symbole")
        return 0
    rules = make_rules(cfg)
    now = pd.Timestamp(a.now, tz="UTC") if a.now and pd.Timestamp(a.now).tzinfo is None else (
        pd.Timestamp(a.now).tz_convert("UTC") if a.now else pd.Timestamp.now(tz="UTC"))
    start = pd.Timestamp(cfg["start"]).tz_convert("UTC")

    token = os.environ.get("OANDA_TOKEN", "").strip()
    source = "oanda" if token and any(v.get("oanda") for v in cfg["symbols"].values()) else "yahoo"
    prev_state = {}
    if (out / "state.json").exists():
        try:
            prev_state = json.loads((out / "state.json").read_text(encoding="utf-8"))
        except ValueError:
            prev_state = {}
    prev_source = prev_state.get("quelle")

    fetch_errors, notes = {}, []
    gap_note = run_gap_note(prev_state.get("lauf"), now)
    if gap_note and not a.offline:
        notes.append(gap_note)
    arch, used_source = {}, {}
    for sym, s in cfg["symbols"].items():
        src = "oanda" if source == "oanda" and s.get("oanda") else "yahoo"
        path = out / "bars" / (f"{sym}_5m.csv" if src == "yahoo" else f"{sym}_5m_oanda.csv")
        old = data.load_archive(path)
        if not a.offline:
            try:
                if src == "oanda":
                    since = (old.index[-1] + pd.Timedelta(minutes=5)) if old is not None and len(old) else \
                        min(start, now) - pd.Timedelta(days=int(cfg.get("warmup_days", 14)))
                    new = data.fetch_oanda(s["oanda"], token, since, now)
                    merged = data.merge_archive(old, new, now)
                else:
                    new = data.fetch_yahoo(s["yahoo"])
                    merged = data.merge_archive(old, new, now)
                data.save_archive(merged, path)
                old = merged
            except Exception as e:  # noqa: BLE001
                fetch_errors[sym] = str(e)
        if old is None or old.empty:
            fetch_errors[sym] = fetch_errors.get(sym, "kein Archiv")
        arch[sym], used_source[sym] = old, src
    quelle = "oanda" if all(v == "oanda" for v in used_source.values()) else (
        "yahoo" if all(v == "yahoo" for v in used_source.values()) else "gemischt")
    if prev_source and prev_source != quelle and (out / "trades.csv").exists():
        # Quellenwechsel: das Ergebnis wird mit den neuen Kursen neu gerechnet. Der alte Stand bleibt zum Vergleich erhalten.
        hist = out / "verlauf"
        hist.mkdir(parents=True, exist_ok=True)
        for name in ("trades.csv", "stand.csv", "signals.csv"):
            if (out / name).exists():
                shutil.copy(out / name, hist / f"{Path(name).stem}_{prev_source}_bis_{now:%Y%m%d_%H%M}.csv")
        notes.append(f"Kursquelle gewechselt: {prev_source} -> {quelle}; alter Stand in verlauf/ gesichert")
    gaps = {sym: data.find_gaps(arch[sym], max(start, now - pd.Timedelta(days=30)), now) for sym in cfg["symbols"]}

    results, bars15, params_by_acc = {}, {}, {}
    sig_rows, all_trades, all_days, states = [], [], [], {}
    cache = {}
    for acc in cfg["accounts"]:
        v, name = acc["variant"], acc["name"]
        acc_start = pd.Timestamp(acc["start"]).tz_convert("UTC") if acc.get("start") else start
        trades_by_sym, pars = {}, {}
        for sym in cfg["symbols"]:
            if arch[sym] is None or arch[sym].empty:
                continue
            p = make_params(cfg, sym, v, rules, acc.get("params"))
            key = (sym, v, json.dumps(acc.get("params") or {}, sort_keys=True))
            if key not in cache:
                cache[key] = run(arch[sym], p, now=now)
            trades, last = cache[key]
            results[(sym, name)] = (trades, last)
            trades_by_sym[sym], pars[sym] = trades, p
            if "bars" in last:
                bars15[sym] = last["bars"]
            for t in trades:
                if t["sig_time"] < max(SIG_FROM, acc_start):
                    continue
                sig_rows.append({
                    "variante": name, "symbol": sym, "richtung": "LONG" if t["dir"] == 1 else "SHORT",
                    "art": t["kind"], "signal_zeit": t["sig_time"], "einstieg_zeit": t["entry_time"] or "",
                    "einstieg": "" if t["entry"] != t["entry"] else round(t["entry"], 5), "stop": round(t["sl"], 5),
                    "ziel": round(t["tp"], 5), "ausstieg_zeit": t["exit_time"] or "",
                    "ausstieg": "" if t["exit"] is None or t["exit"] != t["exit"] else round(t["exit"], 5),
                    "grund": t["why"], "r": "" if t["r"] != t["r"] else round(t["r"], 3)})
        params_by_acc[name] = pars
        acc_rules = replace(rules, **acc["rules"]) if acc.get("rules") else rules
        rows, days, state = simulate(name, v, acc_rules, acc_start, cfg["symbols"], trades_by_sym, bars15, pars, now=now)
        all_trades += rows
        all_days += days
        states[name] = state
    sig_rows.sort(key=lambda r: (str(r["signal_zeit"]), r["symbol"], r["variante"]))
    _write(out / "signals.csv", SIG_COLS, sig_rows)
    all_trades.sort(key=lambda r: (str(r.get("einstieg_zeit")), r.get("konto", "")))
    _write(out / "trades.csv", TRADE_COLS, all_trades)
    _write(out / "stand.csv", DAY_COLS, all_days)

    # Selbstpruefung: Saldo = Start + Brutto-Ergebnis der geschlossenen Trades - alle Gebuehren
    selfcheck = {}
    for name, st in states.items():
        mine = [r for r in all_trades if r.get("konto") == name and r.get("entscheidung") == "FOLGEN"]
        calc = rules.balance + sum(float(r["pnl_brutto"]) for r in mine if r.get("pnl_brutto") not in ("", None)) \
            - sum(float(r["gebuehr"]) for r in mine)
        # Rundung auf Cent je Zeile (PnL und Gebuehr) summiert sich bei vielen Trades: Toleranz waechst mit der Zahl der Trades
        selfcheck[name] = bool(abs(calc - st["saldo"]) < 0.05 + 0.01 * len(mine))
    # Veraltete Daten in der Handelszeit (Mo-Fr 07-17 UTC): neueste fertige Kerze aelter als 45 Minuten
    stale = []
    in_hours = now.day_of_week < 5 and 7 <= now.hour < 17
    for sym in cfg["symbols"]:
        if arch[sym] is None or arch[sym].empty:
            continue
        age = (now - (arch[sym].index[-1] + pd.Timedelta(minutes=5))).total_seconds() / 60
        if in_hours and age > 45 and not a.offline:
            stale.append(f"{sym}: letzte Kerze vor {age:.0f} min")

    fresh = {sym: (str(arch[sym].index[-1] + pd.Timedelta(minutes=5)) if arch[sym] is not None and len(arch[sym]) else None)
             for sym in cfg["symbols"]}
    state = {"lauf": str(now), "quelle": quelle, "daten_bis": fresh, "abruffehler": fetch_errors, "luecken": gaps,
             "hinweise": notes, "konten": states, "veraltet": stale, "selbstpruefung": selfcheck,
             "indikator": {f"{s}/{v}": {k: (str(x) if isinstance(x, pd.Timestamp) else x) for k, x in last.items() if k != "bars"}
                           for (s, v), (_, last) in results.items()}}
    # Rangliste: Gruppen "haupt" (Standard), "variante" (Hintergrund-Konten), "muenze" (Zufalls-Vergleich)
    groups = {a["name"]: a.get("gruppe", "haupt") for a in cfg["accounts"]}
    names_of = lambda g: [n for n in states if groups.get(n) == g]  # noqa: E731
    rank_rows = ranking.rank_table(all_trades, names_of("variante"))
    top_state = ranking.update_top(rank_rows, prev_state.get("rangliste"), now)
    state["rangliste"] = top_state
    shown = names_of("haupt") + [n for n in top_state.get("top", []) if n in states] + names_of("muenze")
    desc = {a["name"]: a.get("beschreibung", "") for a in cfg["accounts"]}
    acc_info = {n: {"saldo": st["saldo"]} for n, st in states.items()}
    if names_of("variante") or names_of("muenze"):
        (out / "RANGLISTE.md").write_text(ranking.ranking_md(
            rank_rows, top_state, desc, ranking.rank_table(all_trades, names_of("muenze")),
            ranking.rank_table(all_trades, names_of("haupt")), acc_info, _berlin(now)), encoding="utf-8")
    view = dict(state)
    view["konten"] = {n: st for n, st in states.items() if n in shown}
    view["indikator"] = {k: v for k, v in state["indikator"].items() if k.split("/", 1)[-1] in shown}
    view["selbstpruefung"] = {n: ok for n, ok in selfcheck.items() if n in shown}
    extra = variants_section(rank_rows, top_state, names_of("variante"), names_of("muenze"), all_trades) if names_of("variante") else None
    (out / "state.json").write_text(json.dumps(state, indent=1, sort_keys=True, default=str), encoding="utf-8")
    (out / "equity.svg").write_text(equity_svg(all_trades, rules, shown), encoding="utf-8")
    (out / "STATUS.md").write_text(status_md(cfg, rules, view, all_trades, sig_rows, now, extra=extra), encoding="utf-8")

    for name, st in states.items():
        print(f"{name}: {st['status']}  Saldo {st['saldo']:.2f}  Equity {st['equity']:.2f}  "
              f"Trades heute {st['trades_heute']}  offen {len(st['offene_positionen'])}")
    for sym, f in fresh.items():
        print(f"Daten {sym} bis {f}")
    print(f"Kursquelle: {quelle}")
    for sym, g in gaps.items():
        if g:
            print(f"WARNUNG Luecken {sym}: {len(g)} (erste: {g[0][0]} bis {g[0][1]})")
    for n in notes:
        print(f"Hinweis: {n}")
    for sym, e in fetch_errors.items():
        print(f"WARNUNG {sym}: {e}")
    for x in stale:
        print(f"FEHLER Daten veraltet: {x}")
    for n_, ok in selfcheck.items():
        if not ok:
            print(f"FEHLER Selbstpruefung {n_}: Saldo passt nicht zu den Trades")
    if fetch_errors and not any(arch.get(s) is not None and len(arch[s]) for s in arch):
        return 1
    if not all(selfcheck.values()):
        return 3
    return 2 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
