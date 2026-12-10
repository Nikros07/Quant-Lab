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
from .engine import Params, run
from .ledger import Rules, simulate
from .report import status_md

ROOT = Path(__file__).resolve().parent.parent
SIG_FROM = pd.Timestamp("2026-12-01", tz="UTC")   # Start des TradingView-Tests, fuer den Abgleich


def load_config(path: Path | None = None) -> dict:
    return json.loads((path or ROOT / "config.json").read_text(encoding="utf-8"))


def make_rules(cfg: dict) -> Rules:
    f = dict(cfg["ftmo"])
    f["entry_windows_berlin"] = tuple(tuple(w) for w in f.get("entry_windows_berlin", ()))
    return Rules(**f)


def make_params(cfg: dict, sym: str, variant: str, rules: Rules) -> Params:
    s = cfg["symbols"][sym]
    base = Params(pv=s["pv"], lot_step=s.get("lot_step", 0.01), min_lot=s.get("min_lot", 0.01),
                  comm_lot=rules.comm_per_lot if variant == "full" else rules.comm_per_lot,
                  risk_money=rules.balance * rules.risk_pct / 100.0, max_lev=s.get("lev", 0), acct=rules.balance)
    return base.for_variant(variant)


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
    a = ap.parse_args(argv)
    out = Path(a.dir)
    cfg = load_config(Path(a.config) if a.config else None)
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

    results, bars15, params_by_var = {}, {}, {}
    sig_rows = []
    for sym in cfg["symbols"]:
        if arch[sym] is None or arch[sym].empty:
            continue
        for variant in ("full", "lite"):
            p = make_params(cfg, sym, variant, rules)
            trades, last = run(arch[sym], p, now=now)
            results[(sym, variant)] = (trades, last)
            params_by_var[(sym, variant)] = p
            if "bars" in last:
                bars15[sym] = last["bars"]
            for t in trades:
                if t["sig_time"] < SIG_FROM:
                    continue
                sig_rows.append({
                    "variante": variant, "symbol": sym, "richtung": "LONG" if t["dir"] == 1 else "SHORT",
                    "art": t["kind"], "signal_zeit": t["sig_time"], "einstieg_zeit": t["entry_time"] or "",
                    "einstieg": "" if t["entry"] != t["entry"] else round(t["entry"], 5), "stop": round(t["sl"], 5),
                    "ziel": round(t["tp"], 5), "ausstieg_zeit": t["exit_time"] or "",
                    "ausstieg": "" if t["exit"] is None or t["exit"] != t["exit"] else round(t["exit"], 5),
                    "grund": t["why"], "r": "" if t["r"] != t["r"] else round(t["r"], 3)})
    sig_rows.sort(key=lambda r: (str(r["signal_zeit"]), r["symbol"], r["variante"]))
    _write(out / "signals.csv", SIG_COLS, sig_rows)

    all_trades, all_days, states = [], [], {}
    for acc in cfg["accounts"]:
        v = acc["variant"]
        trades = {sym: results[(sym, v)][0] for sym in cfg["symbols"] if (sym, v) in results}
        rows, days, state = simulate(acc["name"], v, rules, start, cfg["symbols"], trades, bars15,
                                     {s: params_by_var[(s, v)] for s in trades}, now=now)
        all_trades += rows
        all_days += days
        states[acc["name"]] = state
    all_trades.sort(key=lambda r: (str(r.get("einstieg_zeit")), r.get("konto", "")))
    _write(out / "trades.csv", TRADE_COLS, all_trades)
    _write(out / "stand.csv", DAY_COLS, all_days)

    fresh = {sym: (str(arch[sym].index[-1] + pd.Timedelta(minutes=5)) if arch[sym] is not None and len(arch[sym]) else None)
             for sym in cfg["symbols"]}
    state = {"lauf": str(now), "quelle": quelle, "daten_bis": fresh, "abruffehler": fetch_errors, "luecken": gaps,
             "hinweise": notes, "konten": states,
             "indikator": {f"{s}/{v}": {k: (str(x) if isinstance(x, pd.Timestamp) else x) for k, x in last.items() if k != "bars"}
                           for (s, v), (_, last) in results.items()}}
    (out / "state.json").write_text(json.dumps(state, indent=1, sort_keys=True, default=str), encoding="utf-8")
    (out / "STATUS.md").write_text(status_md(cfg, rules, state, all_trades, sig_rows, now), encoding="utf-8")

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
    return 1 if (fetch_errors and not any(arch.get(s) is not None and len(arch[s]) for s in arch)) else 0


if __name__ == "__main__":
    sys.exit(main())
