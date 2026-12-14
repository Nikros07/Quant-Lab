import pytest

from korb.book import Book


def test_no_leverage_allowed():
    with pytest.raises(ValueError):
        Book("x", 1.5, 100.0)
    with pytest.raises(ValueError):
        Book("x", 0.0, 100.0)


def test_trade_costs_and_nav():
    b = Book("x", 1.0, 10_000.0)
    b.mark({"A": ("2026-12-01", 50.0)})
    row = b.trade_to("A", 5_000.0, 10.0)
    assert row["side"] == "KAUF" and row["cost"] == pytest.approx(5.0)
    assert b.units["A"] == pytest.approx(100.0)
    assert b.nav() == pytest.approx(10_000.0 - 5.0)   # Handel kostet nur die Gebühr
    b.mark({"A": ("2026-12-02", 55.0)})
    assert b.nav() == pytest.approx(10_000.0 - 5.0 + 500.0)
    row = b.trade_to("A", 0.0, 10.0)
    assert row["side"] == "VERKAUF" and "A" not in b.units
    assert b.cash == pytest.approx(10_000.0 - 5.0 + 500.0 - 5.5)


def test_older_prices_are_ignored():
    b = Book("x", 1.0, 0.0)
    b.mark({"A": ("2026-12-02", 10.0)})
    b.mark({"A": ("2026-12-01", 99.0)})
    assert b.last_price["A"] == ["2026-12-02", 10.0]


def test_no_short():
    b = Book("x", 1.0, 100.0)
    b.mark({"A": ("2026-12-01", 1.0)})
    with pytest.raises(ValueError):
        b.trade_to("A", -1.0, 10.0)


def test_roundtrip_dict():
    b = Book("x", 0.7, 123.0, units={"A": 2.0}, last_price={"A": ["2026-12-01", 3.0]}, rebalanced={"A": "2026-12"})
    c = Book.from_dict(b.to_dict())
    assert c.to_dict() == b.to_dict()
