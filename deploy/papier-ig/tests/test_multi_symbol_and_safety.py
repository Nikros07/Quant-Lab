import json

import pandas as pd
import pytest

from igpaper import __main__ as cli
from igpaper import data
from igpaper.engine import Params
from igpaper.ledger import Rules, simulate
from igpaper.report import equity_svg
from helpers import breakout_day, trend_history
from test_ledger import START, bars, trade


def test_usdjpy_value_per_lot_follows_price_and_pnl_in_usd():
    p = Params(pv=100000.0, pv_jpy=True, comm_lot=5.0)
    assert p.pv_at(160.0) == pytest.approx(625.0)
    assert Params(pv=100.0).pv_at(3700.0) == 100.0          # Nicht-JPY: fest
    sy = {"USDJPY": {"spread": 0.0, "lev": 100}}
    b = bars(price=160.0)
    b = {"USDJPY": b["XAUUSD"]}
    t = trade("2026-12-02 09:00", "2026-12-02 10:00", "Stopp", entry=160.0, dist=0.2)
    rows, _, st = simulate("K", "lite", Rules(entry_windows_berlin=()), START, sy, {"USDJPY": [t]}, b,
                           {"USDJPY": p}, now=b["USDJPY"].index[-1] + pd.Timedelta(minutes=15))
    # Risiko 50 / (0,2 x 625 + 5) = 0,38 Lot; Verlust 0,2 JPY x 0,38 x 100000 JPY / 159,8 = ca. 47,5 USD
    assert rows[0]["lots"] == pytest.approx(0.38)
    assert rows[0]["pnl_brutto"] == pytest.approx(-0.2 * 0.38 * 100000 / 159.8, abs=0.05)


def _setup(tmp_path, monkeypatch, accounts=None, now="2026-12-02T18:00:00"):
    hist = trend_history()
    frame = pd.concat([hist, breakout_day(hist)])
    cfg = cli.load_config()
    cfg["start"] = "2026-11-30T00:00:00+01:00"
    cfg["symbols"] = {k: dict(v, oanda=None) for k, v in cfg["symbols"].items() if k in ("XAUUSD", "EURUSD")}
    if accounts is not None:
        cfg["accounts"] = accounts
    cfgp = tmp_path / "config.json"
    cfgp.write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setattr(data, "fetch_yahoo", lambda *a, **k: frame)
    monkeypatch.delenv("OANDA_TOKEN", raising=False)
    return ["--dir", str(tmp_path / "log"), "--config", str(cfgp), "--now", now]


def test_account_params_and_start_override_and_selfcheck(tmp_path, monkeypatch):
    accs = [{"name": "A", "variant": "full"},
            {"name": "B", "variant": "full", "start": "2026-12-03T00:00:00+01:00", "params": {"rr": 1.5, "or_min": 15}}]
    args = _setup(tmp_path, monkeypatch, accs)
    assert cli.main(args) in (0, 2)
    st = json.loads((tmp_path / "log" / "state.json").read_text(encoding="utf-8"))
    assert st["selbstpruefung"] == {"A": True, "B": True}
    assert st["konten"]["B"]["saldo"] == 10000.0          # B startet erst am 03.12.: noch nichts gebucht
    assert (tmp_path / "log" / "equity.svg").read_text(encoding="utf-8").startswith("<svg")
    assert "Kurzfassung" in (tmp_path / "log" / "STATUS.md").read_text(encoding="utf-8")


def test_stale_data_in_trading_hours_returns_error_code(tmp_path, monkeypatch):
    args = _setup(tmp_path, monkeypatch, now="2026-12-02T12:00:00")     # Daten enden 18:00 des Vortags? -> Testdaten enden um 18:00
    # Rechenzeit mitten in der Handelszeit, Daten enden aber lange davor
    args[-1] = "2026-12-03T12:00:00"
    assert cli.main(args) == 2
    st = json.loads((tmp_path / "log" / "state.json").read_text(encoding="utf-8"))
    assert st["veraltet"]
    assert "DATEN VERALTET" in (tmp_path / "log" / "STATUS.md").read_text(encoding="utf-8")


def test_equity_svg_without_trades_and_with_trades():
    assert "Noch keine" in equity_svg([], Rules(), ["A"])
    tr = [{"konto": "A", "entscheidung": "FOLGEN", "status": "geschlossen", "ausstieg_zeit": "2026-12-02 10:00:00+00:00",
           "pnl_netto": "-50"}]
    svg = equity_svg(tr, Rules(), ["A"])
    assert "polyline" in svg and "Boden" in svg


def test_run_gap_note_only_within_same_trading_day():
    now = pd.Timestamp("2026-12-10T14:03:00Z")
    assert cli.run_gap_note("2026-12-10 08:19:00+00:00", now) is not None           # 5,7 h Luecke am selben Handelstag
    assert cli.run_gap_note("2026-12-10 13:33:00+00:00", now) is None               # 30 min: normal
    assert cli.run_gap_note("2026-12-09 19:17:00+00:00", pd.Timestamp("2026-12-10T06:03:00Z")) is None   # ueber Nacht
    assert cli.run_gap_note("2026-12-11 08:00:00+00:00", pd.Timestamp("2026-12-11T09:45:00Z")) is not None
    assert cli.run_gap_note("2026-12-12 08:00:00+00:00", pd.Timestamp("2026-12-12T12:00:00Z")) is None   # Samstag
    assert cli.run_gap_note(None, now) is None and cli.run_gap_note("kaputt", now) is None


def test_workflow_chain_is_main_only_and_uses_dispatch_not_cron_changes():
    import pathlib
    yaml = pytest.importorskip("yaml")
    wf = yaml.safe_load((pathlib.Path(__file__).resolve().parents[3] / ".github/workflows/papier-ig.yml").read_text(encoding="utf-8"))
    job = wf["jobs"]["weiter"]
    assert job["needs"] == "papierhandel"
    assert "refs/heads/main" in job["if"] and "inputs.kette" in job["if"]
    assert job["permissions"]["actions"] == "write"
    assert wf["jobs"]["papierhandel"]["concurrency"]["cancel-in-progress"] is False
    on = wf.get("on") or wf[True]
    assert on["schedule"] and "kette" in on["workflow_dispatch"]["inputs"]


def test_varianten_muenze_und_rangliste_ende_zu_ende(tmp_path, monkeypatch):
    accs = [{"name": "Haupt", "variant": "full"},
            {"name": "Var-1", "variant": "full", "gruppe": "variante", "params": {"rr": 1.5}},
            {"name": "Var-2", "variant": "full", "gruppe": "variante", "params": {"atr_mult": 2.0}},
            {"name": "Muenze-1", "variant": "full", "gruppe": "muenze", "params": {"coin_prob": 0.05, "coin_seed": 1}}]
    args = _setup(tmp_path, monkeypatch, accs)
    assert cli.main(args) in (0, 2)
    log = tmp_path / "log"
    st = json.loads((log / "state.json").read_text(encoding="utf-8"))
    assert set(st["konten"]) == {"Haupt", "Var-1", "Var-2", "Muenze-1"}      # alle laufen und stehen im Zustand
    assert st["rangliste"]["top"] == []                                       # noch keine 30 Trades
    status = (log / "STATUS.md").read_text(encoding="utf-8")
    assert "Haupt" in status and "Muenze-1" in status
    assert "| Var-1 |" not in status and "| Var-2 |" not in status           # Varianten ohne Top-Platz nicht in der Anzeige
    assert "Noch keine Top 2" in status
    rl = (log / "RANGLISTE.md").read_text(encoding="utf-8")
    assert "Var-1" in rl and "Var-2" in rl and "Muenze-1" in rl
    # zweiter Lauf behaelt den Zustand der Rangliste
    assert cli.main(args) in (0, 2)
    assert json.loads((log / "state.json").read_text(encoding="utf-8"))["rangliste"]["top"] == []


def test_hauptkonten_ergebnis_unveraendert_durch_weitere_konten(tmp_path, monkeypatch):
    base = [{"name": "Haupt", "variant": "full"}]
    args = _setup(tmp_path, monkeypatch, base)
    cli.main(args)
    a = (tmp_path / "log" / "trades.csv").read_text(encoding="utf-8")
    t2 = tmp_path / "zwei"
    t2.mkdir()
    args2 = _setup(t2, monkeypatch, base + [{"name": "V", "variant": "full", "gruppe": "variante", "params": {"rr": 1.2}},
                                           {"name": "M", "variant": "full", "gruppe": "muenze", "params": {"coin_prob": 0.05}}])
    cli.main(args2)
    rows = [r for r in (t2 / "log" / "trades.csv").read_text(encoding="utf-8").splitlines()
            if r.startswith("Haupt,") or r.startswith("konto,")]
    assert "\n".join(rows) + "\n" == "\n".join(r for r in a.splitlines() if r.startswith("Haupt,") or r.startswith("konto,")) + "\n"


def test_selbstpruefung_toleriert_rundung_vieler_trades_aber_keinen_echten_fehler(tmp_path, monkeypatch):
    # Lauf mit vielen Trades (Muenzwurf, hohe Wahrscheinlichkeit): Rundung auf Cent darf die Pruefung nicht rot faerben
    accs = [{"name": "M", "variant": "full", "gruppe": "muenze", "params": {"coin_prob": 0.3, "coin_seed": 4}, "rules": {}}]
    args = _setup(tmp_path, monkeypatch, accs)
    assert cli.main(args) in (0, 2)
    st = json.loads((tmp_path / "log" / "state.json").read_text(encoding="utf-8"))
    assert st["selbstpruefung"]["M"] is True
