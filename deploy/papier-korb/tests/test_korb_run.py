import ast
from datetime import date
from pathlib import Path

import pytest

from korb import run as R
from korb.__main__ import _read, write_logs
from korb_helpers import falling, make_bars, rising

D1 = date(2026, 12, 1)
D2 = date(2026, 12, 2)
N = len(R.MARKETS)
LONG = set(R.MARKETS[:10])          # 10 long, 7 cash


def universe(today=D1, price=None, skip=(), current=True):
    out = {}
    for t in R.MARKETS:
        if t in skip:
            continue
        closes = rising() if t in LONG else falling()
        cur = [(today, price if price is not None else closes[-1])] if current else []
        out[t] = make_bars(2025, 10, closes, current=cur)
    return out


def book(state, name):
    return R.Book.from_dict(state["books"][name])


def test_seventeen_markets_without_oil():
    assert N == 17 and "CL=F" not in R.MARKETS and len(set(R.MARKETS)) == 17


def test_first_run_invests_long_markets_with_weight_07():
    st, navs, trades, sigs, notes = R.run_day(R.new_state(D1), universe(), D1)
    s, b = book(st, R.STRATEGY), book(st, R.BENCH)
    assert set(s.units) == LONG
    assert s.invested() == pytest.approx(0.7 * len(LONG) / N, rel=1e-3)
    assert s.cash > 0
    assert set(b.units) == set(R.MARKETS) and b.invested() == pytest.approx(1.0, abs=2e-3)
    assert b.cash >= 0   # kein Hebel, auch nicht für die Kosten
    assert len(sigs) == N and {r["signal"] for r in sigs} == {"LONG", "CASH"}
    assert all(r["side"] == "KAUF" for r in trades)
    assert len([r for r in trades if r["book"] == R.STRATEGY]) == len(LONG)


def test_second_run_same_day_is_idempotent():
    st, navs, *_ = R.run_day(R.new_state(D1), universe(), D1)
    st2, navs2, trades2, sigs2, _ = R.run_day(st, universe(), D1)
    assert trades2 == [] and sigs2 == []
    assert navs2 == navs


def test_no_trade_without_price_from_new_month():
    """Neuer Monat, aber noch kein Kurs aus dem neuen Monat: nicht zum alten Kurs handeln."""
    st, _, trades, sigs, _ = R.run_day(R.new_state(D1), universe(current=False), D1)
    assert trades == [] and len(sigs) == N
    assert book(st, R.STRATEGY).nav() == R.START_CASH


def test_too_few_valid_signals_means_no_trade():
    skip = R.MARKETS[: N - R.MIN_VALID + 1]
    st, _, trades, _, notes = R.run_day(R.new_state(D1), universe(skip=skip), D1)
    assert trades == [] and any("kein Handel" in n for n in notes)


def test_market_without_signal_is_not_traded():
    skip = (R.MARKETS[0],)
    st, _, trades, _, _ = R.run_day(R.new_state(D1), universe(skip=skip), D1)
    assert R.MARKETS[0] not in {r["ticker"] for r in trades}
    assert R.MARKETS[1] in {r["ticker"] for r in trades}


def test_mark_to_market_next_day():
    st, navs, *_ = R.run_day(R.new_state(D1), universe(), D1)
    s = book(st, R.STRATEGY)
    t = sorted(LONG)[0]
    held = s.units[t] * s.last_price[t][1]
    u = universe()
    u[t] = u[t] + [(D2, u[t][-1][1] * 1.10)]
    st2, navs2, trades2, *_ = R.run_day(st, u, D2)
    assert trades2 == []
    assert book(st2, R.STRATEGY).nav() == pytest.approx(s.nav() + 0.10 * held)


def test_next_month_flip_to_cash_sells_once():
    st, *_ = R.run_day(R.new_state(D1), universe(), D1)
    t = sorted(LONG)[0]
    jan = date(2027, 1, 4)
    u = {}
    for m in R.MARKETS:
        closes = (rising() if m in LONG else falling()) + [113.0 if m in LONG else 187.0]
        if m == t:
            closes = rising() + [50.0]                     # Dezemberschluss weit unter MA12
        u[m] = make_bars(2025, 10, closes, current=[(jan, closes[-1])])
    st2, _, trades, sigs, _ = R.run_day(st, u, jan)
    sells = [r for r in trades if r["book"] == R.STRATEGY and r["ticker"] == t]
    assert len(sells) == 1 and sells[0]["side"] == "VERKAUF" and sells[0]["signal"] == "CASH"
    assert t not in book(st2, R.STRATEGY).units
    assert all(r["month"] == "2026-12" for r in sigs) and len(sigs) == N
    _, _, again, _, _ = R.run_day(st2, u, date(2027, 1, 5))
    assert again == []


def test_write_logs_replaces_same_day(tmp_path: Path):
    st, navs, trades, sigs, _ = R.run_day(R.new_state(D1), universe(), D1)
    write_logs(tmp_path, st, navs, trades, sigs)
    write_logs(tmp_path, st, navs, [], [])
    assert len(_read(tmp_path / "nav.csv")) == 2
    assert len(_read(tmp_path / "trades.csv")) == len(trades)
    assert len(_read(tmp_path / "signals.csv")) == N
    assert (tmp_path / "state.json").exists()


def test_paper_only_no_broker_code():
    """Nur Papiergeld: kein Broker-, Order- oder Schlüssel-Code im Paket."""
    pkg = Path(R.__file__).resolve().parent
    banned_imports = {"requests", "alpaca", "alpaca_trade_api", "MetaTrader5", "ccxt", "ib_insync"}
    for f in pkg.glob("*.py"):
        src = f.read_text(encoding="utf-8")
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] + ([node.module] if getattr(node, "module", None) else [])
                assert not (set(n.split(".")[0] for n in names) & banned_imports), f
        low = src.lower()
        for word in ("api_key", "secret", "os.environ", "submit_order", "place_order"):
            assert word not in low, (f.name, word)
