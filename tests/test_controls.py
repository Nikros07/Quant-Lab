import numpy as np
import pandas as pd
import pytest

from qlab import controls
from qlab.calendar import month_end_flags
from qlab.data import Panel


def _profile(w: pd.DataFrame, grid: pd.Index) -> tuple[int, int]:
    """Investierte Rasterpunkte und Wechsel (Einstiege + Ausstiege, ab Cash) der vorwärts gefüllten Ziele."""
    gross = w.dropna(how="all").fillna(0.0).abs().sum(axis=1)
    inv = (gross.reindex(grid, method="ffill").fillna(0.0) > 1e-12).to_numpy().astype(int)
    return int(inv.sum()), int(np.abs(np.diff(np.concatenate(([0], inv)))).sum())


def _runs(pattern: list[tuple[float, int]], index: pd.Index, col: str = "SPY") -> pd.DataFrame:
    vals = np.concatenate([[float(v)] * n for v, n in pattern])
    return pd.DataFrame({col: vals}, index=index)


def _monthly() -> pd.DataFrame:
    """Monats-Timing mit Halte-Zeilen (jedes Monatsende ein Signal), Vorlauf draußen, endet investiert."""
    idx = pd.date_range("2000-01-31", periods=240, freq="ME")
    pattern = [(0, 6), (1, 30), (0, 4), (1, 12), (0, 15), (1, 50), (0, 2), (1, 8), (0, 10), (1, 40), (0, 25), (1, 38)]
    return _runs(pattern, idx)


def _tom_like() -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    """Kalender-Timing, das nur Wechsel meldet: alle 21 Handelstage 4 Tage investiert (wie TOM)."""
    days = pd.bdate_range("2010-01-04", periods=1500)
    on = ((np.arange(len(days)) - 3) % 21) < 4
    change = np.concatenate(([True], on[1:] != on[:-1]))
    return pd.DataFrame({"SPY": on.astype(float)}, index=days)[change], days


def test_random_entries_keep_quota_and_switches_on_signal_dates():
    w = _monthly()
    target = _profile(w, w.index)
    # Herleitung: investiert 30+12+50+8+40+38 = 178 Monate; 6 Einstiege und 5 Ausstiege (endet investiert) = 11.
    assert target == (178, 11)
    for seed in range(1, 31):
        c = controls.random_exposure_matched(w, seed)
        assert c.index.isin(w.index).all()                     # wechselt nur an Signaltagen der Strategie
        assert _profile(c, w.index) == target
        assert set(np.unique(c.to_numpy())) <= {0.0, 1.0}
        assert not c.equals(w)                                   # anderer Verlauf als die Strategie


def test_random_entries_same_seed_same_result_other_seed_other_result():
    w = _monthly()
    a, b = controls.random_exposure_matched(w, 7), controls.random_exposure_matched(w, 7)
    pd.testing.assert_frame_equal(a, b)
    assert not a.equals(controls.random_exposure_matched(w, 8))


def test_random_entries_change_only_strategy_uses_trading_days():
    w, days = _tom_like()
    wd = w.reindex(days)                                         # Handelstage als Raster, leere Zeilen = kein Signal
    target = _profile(w, days)
    n_windows = int(np.ceil((len(days) - 3) / 21))
    # Herleitung: 4 von 21 Tagen investiert, ab Tag 3; das letzte Fenster (Tag 1494-1497) liegt ganz im Index.
    assert target == (4 * n_windows, 2 * n_windows)
    for seed in range(1, 21):
        c = controls.random_exposure_matched(wd, seed)
        assert c.index.isin(days).all()
        assert _profile(c, days) == target
        assert (~c.index.isin(w.index)).any()                    # Termine liegen nicht nur auf den Strategie-Wechseln


def _monthly_switch() -> tuple[pd.DataFrame, pd.DatetimeIndex, pd.DatetimeIndex]:
    """Monats-Timing, das nur Wechsel meldet (wie xtsmom_us_switch_longcash): Muster von _monthly() auf den
    240 Monatsenden 2000-2019 der Handelstage, nur Zeilen, die sich vom Vormonat unterscheiden."""
    days = pd.bdate_range("2000-01-03", "2019-12-31")
    month_ends = days[month_end_flags(days).to_numpy()]
    full = _monthly().set_axis(month_ends)
    v = full["SPY"].to_numpy()
    return full[np.concatenate(([True], v[1:] != v[:-1]))], days, month_ends


def test_random_entries_change_only_monthly_strategy_stays_on_month_ends():
    w, days, month_ends = _monthly_switch()
    wd = w.reindex(days)                                         # wie run_all.py: Handelstage, leere Zeilen = kein Signal
    target = _profile(w, month_ends)
    # Herleitung: 12 Abschnitte im Muster von _monthly(), also 12 Wechsel-Zeilen, keine gleich der vorigen. Vorwärts
    # gefüllt auf den Monatsenden: investiert 30+12+50+8+40+38 = 178, Wechsel 6 Einstiege + 5 Ausstiege = 11.
    assert len(w) == 12 and target == (178, 11)
    paths = []
    for seed in (1, 2):
        c = controls.random_exposure_matched(wd, seed)
        assert c.index.isin(month_ends).all()                    # ein- und aussteigen nur an Monatsenden
        assert _profile(c, month_ends) == target
        gross = c.abs().sum(axis=1).reindex(month_ends, method="ffill").fillna(0.0)
        paths.append((gross > 1e-12).to_numpy())
    assert not np.array_equal(paths[0], paths[1])                # Seed 1 und Seed 2: verschiedene Pfade
    for idx in (days, days[:-3]):                                # endet am Monatsende bzw. mitten im Monat
        assert np.array_equal(controls._month_end_mask(idx), month_end_flags(idx).to_numpy())


def test_random_entries_hold_only_the_latest_known_target():
    idx = pd.date_range("2005-01-31", periods=120, freq="ME")
    w = _runs([(0, 3), (1, 20), (0, 10), (1, 30), (0, 17), (1, 40)], idx, col="A")
    w["B"] = 0.0
    later = w.index >= idx[60]                                   # ab Monat 60 hält die Strategie B statt A
    w.loc[later, "B"], w.loc[later, "A"] = w.loc[later, "A"] * 0.6, 0.0
    first_in = w.index[(w.abs().sum(axis=1) > 0).to_numpy()][0]
    inv_rows = w[w.abs().sum(axis=1) > 0]
    for seed in range(1, 21):
        c = controls.random_exposure_matched(w, seed)
        on = c[c.abs().sum(axis=1) > 0]
        assert on.index.min() >= first_in                        # vor dem ersten Einstieg der Strategie draußen
        known = inv_rows.reindex(on.index, method="ffill")       # letztes investiertes Ziel bis zu diesem Tag
        pd.testing.assert_frame_equal(on, known, check_freq=False)


def test_random_entries_without_exit_return_the_strategy():
    idx = pd.date_range("2001-01-31", periods=60, freq="ME")
    w = pd.DataFrame({"A": np.linspace(0.2, 1.0, 60), "B": 0.5}, index=idx)
    w.iloc[:5] = 0.0                                             # erst draußen, dann immer investiert
    for seed in (1, 2):
        pd.testing.assert_frame_equal(controls.random_exposure_matched(w, seed), w, check_freq=False)


def _panel() -> Panel:
    idx = pd.bdate_range("2015-01-01", periods=300)
    rng = np.random.default_rng(5)
    close = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (300, 3)), axis=0)), index=idx,
                         columns=["A", "B", "C"])
    close.iloc[:80, 2] = np.nan                                  # C beginnt später
    return Panel(close.copy(), close)


def test_equal_weight_rows_sum_to_one():
    p = _panel()
    w = controls.equal_weight(p, ["A", "B", "C"])
    assert np.allclose(w.sum(axis=1), 1.0)
    before = w.index < p.close["C"].first_valid_index()
    assert before.any() and (~before).any()
    assert np.allclose(w.loc[before, ["A", "B"]], 0.5) and (w.loc[before, "C"] == 0.0).all()
    assert np.allclose(w.loc[~before], 1.0 / 3.0)


def test_equal_weight_equals_fixed_mix_without_gaps():
    p = _panel()
    pd.testing.assert_frame_equal(controls.equal_weight(p, ["A", "B"]),
                                  controls.fixed_mix(p, {"A": 0.5, "B": 0.5}), check_freq=False)
    annual = controls.equal_weight(p, ["A", "B"], rebalance="annual")
    assert len(annual) >= 1 and (annual.index.month == 12).all()
    with pytest.raises(ValueError):
        controls.equal_weight(p, ["A"], rebalance="weekly")
