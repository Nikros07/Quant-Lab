"""Tests fuer den Python-Nachbau der EA-Lot-Rechnung (scripts/check_ea_lot_path.py)."""
import importlib.util
import pathlib
import sys

import pytest

_p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "check_ea_lot_path.py"
_spec = importlib.util.spec_from_file_location("check_ea_lot_path", _p)
m = importlib.util.module_from_spec(_spec)
sys.modules["check_ea_lot_path"] = m
_spec.loader.exec_module(m)  # type: ignore[union-attr]


def spec(vmin=0.01, vstep=0.01, vmax=100.0, ask=1000.0):
    # Notional je Lot = ask (tick_value/tick_size = 1)
    return m.SymbolSpec(vmin=vmin, vmax=vmax, vstep=vstep, ask=ask, tick_value=1.0, tick_size=1.0)


def test_rundet_ab_auf_schritt():
    # Soll 1.239 Lot -> 1.23
    assert m.calc_lots(spec(), equity=1239.0) == pytest.approx(1.23)


def test_epsilon_verhindert_float_abrundung():
    # 0.29/0.01 = 28.999999999999996 ohne Epsilon -> 0.28; mit Epsilon 0.29
    assert m.calc_lots(spec(), equity=290.0) == pytest.approx(0.29)


def test_genau_minimum():
    assert m.calc_lots(spec(), equity=10.0) == pytest.approx(0.01)


def test_knapp_unter_minimum_aufrunden_erlaubt():
    # Soll 0.009 Lot, Minimum 0.01 = 111 % des Solls (<= 125 %) -> aufrunden auf 0.01
    assert m.calc_lots(spec(), equity=9.0) == pytest.approx(0.01)


def test_grenze_125_prozent_gerade_noch_erlaubt():
    # Soll 0.008 Lot: Minimum = 125 % -> nicht "groesser als" -> Kauf mit 0.01
    assert m.calc_lots(spec(), equity=8.0) == pytest.approx(0.01)


def test_unter_125_prozent_kein_kauf():
    # Soll 0.0079 Lot: Minimum = 126.6 % -> kein Kauf
    assert m.calc_lots(spec(), equity=7.9) == 0.0


def test_deutlich_unter_minimum_kein_kauf():
    assert m.calc_lots(spec(), equity=1.0) == 0.0


def test_equity_null_kein_kauf():
    assert m.calc_lots(spec(), equity=0.0) == 0.0


def test_hoechstlot_kappt():
    assert m.calc_lots(spec(vmax=5.0), equity=100_000.0) == pytest.approx(5.0)


def test_schritt_0_1():
    # Soll 0.57 -> 0.5 ; Minimum 0.1
    assert m.calc_lots(spec(vmin=0.1, vstep=0.1), equity=570.0) == pytest.approx(0.5)


def test_schritt_0_1_unter_minimum():
    # Soll 0.05, Minimum 0.1 = 200 % -> kein Kauf
    assert m.calc_lots(spec(vmin=0.1, vstep=0.1), equity=50.0) == 0.0
    # Soll 0.09 -> 111 % -> 0.1
    assert m.calc_lots(spec(vmin=0.1, vstep=0.1), equity=90.0) == pytest.approx(0.1)


def test_schritt_1():
    # Soll 3.9 -> 3 ; Minimum 1
    assert m.calc_lots(spec(vmin=1.0, vstep=1.0), equity=3900.0) == pytest.approx(3.0)


def test_schritt_1_unter_minimum():
    # Soll 0.7 -> Minimum 1 = 143 % -> kein Kauf ; Soll 0.85 -> 118 % -> 1
    assert m.calc_lots(spec(vmin=1.0, vstep=1.0), equity=700.0) == 0.0
    assert m.calc_lots(spec(vmin=1.0, vstep=1.0), equity=850.0) == pytest.approx(1.0)


def test_gewicht_und_exposure_skalieren():
    assert m.calc_lots(spec(), equity=10_000.0, weight=0.5, exposure=1.0) == pytest.approx(5.0)
    assert m.calc_lots(spec(), equity=10_000.0, weight=1.0, exposure=0.5) == pytest.approx(5.0)


def test_fixed_lots_unter_minimum_schutz_v311():
    # v3.11 (D): feste Lots 0.03, Minimum 0.1 = 333 % -> kein Kauf
    assert m.calc_lots(spec(vmin=0.1, vstep=0.1), equity=1.0, fixed_lots=0.03) == 0.0
    # Befund aus dem Tester: 0.001 bei Minimum 0.1 -> kein Kauf
    assert m.calc_lots(spec(vmin=0.1, vstep=0.1), equity=1.0, fixed_lots=0.001) == 0.0


def test_fixed_lots_knapp_unter_minimum_aufrunden_erlaubt():
    # 0.09 -> Minimum 0.1 = 111 % -> 0.1 ; 0.08 -> genau 125 % -> noch erlaubt ; 0.079 -> 126.6 % -> kein Kauf
    assert m.calc_lots(spec(vmin=0.1, vstep=0.1), equity=1.0, fixed_lots=0.09) == pytest.approx(0.1)
    assert m.calc_lots(spec(vmin=0.1, vstep=0.1), equity=1.0, fixed_lots=0.08) == pytest.approx(0.1)
    assert m.calc_lots(spec(vmin=0.1, vstep=0.1), equity=1.0, fixed_lots=0.079) == 0.0


def test_lot_schritt_0_001():
    # E: Schritt 0.001 -> 3 Stellen, nicht auf 2 gerundet
    s3 = spec(vmin=0.001, vstep=0.001)
    assert m.lot_digits(0.001) == 3
    assert m.calc_lots(s3, equity=1234.0) == pytest.approx(1.234)
    assert m.calc_lots(s3, equity=1.0, fixed_lots=0.0057) == pytest.approx(0.005)
    assert m.calc_lots(s3, equity=0.0, fixed_lots=0.123) == pytest.approx(0.123)


def test_lot_digits():
    assert [m.lot_digits(x) for x in (1.0, 0.1, 0.01, 0.001, 0.05, 0.0)] == [0, 1, 2, 3, 2, 2]


def test_fixed_lots_rundet_ab_und_kappt():
    assert m.calc_lots(spec(), equity=1.0, fixed_lots=0.237) == pytest.approx(0.23)
    assert m.calc_lots(spec(vmax=2.0), equity=1.0, fixed_lots=5.0) == pytest.approx(2.0)


def test_ungueltige_symboldaten():
    assert m.calc_lots(spec(ask=0.0), equity=1000.0) == 0.0
    s = m.SymbolSpec(0.01, 100.0, 0.01, 1000.0, 0.0, 1.0)
    assert m.calc_lots(s, equity=1000.0) == 0.0


def test_step_null_keine_rundung_nur_normalize():
    # vstep=0: keine Schrittrundung, dann NormalizeDouble(.,2)
    s = m.SymbolSpec(0.01, 100.0, 0.0, 1000.0, 1.0, 1.0)
    assert m.calc_lots(s, equity=1239.0) == pytest.approx(1.24)


def test_normalize_double_rundet_kaufmaennisch():
    assert m.normalize_double(0.125, 2) == pytest.approx(0.13)
    assert m.normalize_double(1.234, 2) == pytest.approx(1.23)
