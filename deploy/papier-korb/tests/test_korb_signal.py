from datetime import date

import pytest

from korb.signal import DataError, decide, month_closes
from korb_helpers import falling, make_bars, rising

TODAY = date(2026, 12, 1)   # abgeschlossene Monate bis 2026-11; Start 2025-10 -> 14 Monate


def test_long_when_close_above_ma():
    s = decide("X", make_bars(2025, 10, rising()), TODAY)
    assert s.long and s.month == "2026-11"
    assert s.month_close == 113.0
    assert s.ma == pytest.approx(sum(range(102, 114)) / 12)


def test_cash_when_close_below_ma():
    assert not decide("X", make_bars(2025, 10, falling()), TODAY).long


def test_equal_to_ma_is_long():
    assert decide("X", make_bars(2025, 10, [50.0] * 14), TODAY).long


def test_current_month_is_ignored():
    """Kein Blick in die Zukunft: Kurse des laufenden Monats ändern das Signal nie."""
    base = make_bars(2025, 10, rising())
    a = decide("X", base, TODAY)
    b = decide("X", base + [(date(2026, 12, 1), 1.0)], TODAY)
    c = decide("X", base + [(date(2026, 12, 1), 1e9)], TODAY)
    assert a == b == c


def test_too_few_months():
    with pytest.raises(DataError):
        decide("X", make_bars(2026, 1, rising(11)), TODAY)


def test_missing_month_raises():
    bars = [b for b in make_bars(2025, 10, rising()) if not (b[0].year == 2026 and b[0].month == 5)]
    with pytest.raises(DataError, match="fehlt"):
        decide("X", bars, TODAY)


def test_stale_month_end_raises():
    bars = [b for b in make_bars(2025, 10, rising()) if not (b[0].year == 2026 and b[0].month == 11 and b[0].day > 20)]
    with pytest.raises(DataError, match="letzter Kurs"):
        decide("X", bars, TODAY)


def test_last_month_missing_raises():
    with pytest.raises(DataError, match="nicht direkt vor"):
        decide("X", make_bars(2025, 9, rising()), TODAY)   # endet 2026-10


def test_bad_prices_raise():
    bars = make_bars(2025, 10, rising())
    with pytest.raises(DataError):
        month_closes(bars[:5] + [(bars[5][0], float("nan"))] + bars[6:], TODAY)
    with pytest.raises(DataError):
        month_closes(list(reversed(bars)), TODAY)
