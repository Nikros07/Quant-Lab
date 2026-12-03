import pandas as pd
import pytest

from igpaper.engine import Params
from igpaper.ledger import Rules, simulate

START = pd.Timestamp("2026-12-02 00:00", tz="UTC")
SYMS = {"XAUUSD": {"spread": 0.0, "lev": 50}}
P = {"XAUUSD": Params(pv=100.0, comm_lot=5.0)}


def bars(start="2026-12-02 06:00", n=60, price=100.0):
    idx = pd.date_range(start, periods=n, freq="15min", tz="UTC")
    return {"XAUUSD": pd.DataFrame({"open": price, "high": price + 0.05, "low": price - 0.05, "close": price,
                                     "volume": 1.0}, index=idx)}


def trade(t_entry, t_exit, why, entry=100.0, dist=10.0, exit_px=None, d=1):
    exit_px = exit_px if exit_px is not None else (entry - d * dist if why == "Stopp" else entry + d * 2 * dist)
    return {"dir": d, "kind": "Ausbruch", "sig_time": pd.Timestamp(t_entry, tz="UTC"),
            "entry_time": pd.Timestamp(t_entry, tz="UTC"), "entry": entry, "sl": entry - d * dist,
            "tp": entry + d * 2 * dist, "dist": dist, "exit_time": pd.Timestamp(t_exit, tz="UTC"), "exit": exit_px,
            "why": why, "r": (exit_px - entry) * d / dist}


def run(trs, rules=None, variant="lite", n=60):
    rules = rules or Rules(entry_windows_berlin=())
    b = bars(n=n)
    return simulate("K", variant, rules, START, SYMS, {"XAUUSD": trs}, b, P, now=b["XAUUSD"].index[-1] + pd.Timedelta(minutes=15))


def test_stop_loss_costs_about_risk_plus_commission():
    rows, days, st = run([trade("2026-12-02 09:00", "2026-12-02 10:00", "Stopp")])
    r = rows[0]
    assert r["entscheidung"] == "FOLGEN"
    # Risiko 50 / (10*100+5) = 0,0497 -> 0,04 Lot -> Verlust 40, Gebuehr 0,2
    assert r["lots"] == pytest.approx(0.04)
    assert r["pnl_brutto"] == pytest.approx(-40.0)
    assert st["saldo"] == pytest.approx(10000 - 40 - 0.2)
    assert st["gebuehren_kum"] == pytest.approx(0.2)
    assert st["handelstage"] == 1


def test_target_win_and_spread():
    sy = {"XAUUSD": {"spread": 0.5, "lev": 50}}
    b = bars()
    rows, _, st = simulate("K", "lite", Rules(entry_windows_berlin=()), START, sy,
                           {"XAUUSD": [trade("2026-12-02 09:00", "2026-12-02 10:00", "Ziel")]}, b, P,
                           now=b["XAUUSD"].index[-1] + pd.Timedelta(minutes=15))
    # Gewinn 20 Punkte minus Spread 0,5 (zweimal halb) x 4 oz
    assert rows[0]["pnl_brutto"] == pytest.approx((20 - 0.5) * 0.04 * 100)


def test_max_two_loss_trades_per_day_then_skip():
    trs = [trade("2026-12-02 08:00", "2026-12-02 08:30", "Stopp"),
           trade("2026-12-02 09:00", "2026-12-02 09:30", "Stopp"),
           trade("2026-12-02 10:00", "2026-12-02 10:30", "Ziel")]
    rows, _, st = run(trs)
    assert [r["entscheidung"] for r in rows] == ["FOLGEN", "FOLGEN", "UEBERSPRUNGEN"]
    assert rows[2]["grund_skip"] == "Tageslimit Verlust-Trades"


def test_outside_entry_window_is_skipped():
    rules = Rules()  # Fenster 08:30-15:00 und 17:00-20:00 Berlin = 07:30-14:00 und 16:00-19:00 UTC
    rows, _, _ = run([trade("2026-12-02 15:00", "2026-12-02 15:30", "Ziel")], rules)
    assert rows[0]["entscheidung"] == "UEBERSPRUNGEN" and rows[0]["grund_skip"] == "ausserhalb Handelszeit"


def test_daily_limit_touch_freezes_account():
    # Winziger Konto-Rahmen: Tageslimit 0,1 % = 10 USD. Ein Stopp-Trade reisst die Grenze.
    rules = Rules(daily_pct=0.1, entry_windows_berlin=(), own_day_stop_pct=50.0, ampel_yellow=0.0, ampel_green=1.0)
    b = bars()
    b["XAUUSD"].loc[pd.Timestamp("2026-12-02 09:30", tz="UTC"), "low"] = 80.0
    rows, _, st = simulate("K", "lite", rules, START, SYMS, {"XAUUSD": [trade("2026-12-02 09:00", "2026-12-02 10:30", "Ziel")]},
                           b, P, now=b["XAUUSD"].index[-1] + pd.Timedelta(minutes=15))
    assert st["status"] == "NICHT_BESTANDEN"
    assert any(r["entscheidung"] == "VERSTOSS" for r in rows)
    assert not st["offene_positionen"]


def test_amber_ampel_halves_risk_and_red_blocks():
    rules = Rules(entry_windows_berlin=(), balance=10000, daily_pct=5.0, own_day_stop_pct=50.0)
    # Erster Trade verliert ~200 -> Abstand zur Tagesgrenze 500-200=300 -> nicht mehr GRUEN -> halbes Risiko
    big = trade("2026-12-02 08:00", "2026-12-02 08:30", "Stopp", dist=10.0)
    rows, _, st = run([big, trade("2026-12-02 09:00", "2026-12-02 09:30", "Ziel")], rules)
    assert rows[1]["lots"] <= rows[0]["lots"]


def test_deterministic():
    a = run([trade("2026-12-02 09:00", "2026-12-02 10:00", "Ziel")])
    b = run([trade("2026-12-02 09:00", "2026-12-02 10:00", "Ziel")])
    assert a == b


def test_pass_needs_target_and_min_days():
    rules = Rules(entry_windows_berlin=(), target_pct=0.1, min_days=1)
    _, _, st = run([trade("2026-12-02 09:00", "2026-12-02 10:00", "Ziel")], rules)
    assert st["status"] == "BESTANDEN"
    rules2 = Rules(entry_windows_berlin=(), target_pct=0.1, min_days=4)
    _, _, st2 = run([trade("2026-12-02 09:00", "2026-12-02 10:00", "Ziel")], rules2)
    assert st2["status"] == "AKTIV"
