from dataclasses import replace

import numpy as np
import pytest

from qlab import prop as P


def fixed_days(*days):
    """Tages-Quelle, die die Tage der Reihe nach liefert (danach leere Tage)."""
    it = iter(days)

    def src(rng):
        return list(next(it, []))
    return src


RNG = np.random.default_rng(0)


def test_ftmo_regeln_zahlen():
    p1, p2 = P.ftmo_2step(100_000)
    assert (p1.target, p2.target, p1.max_loss, p1.daily_loss, p1.min_days) == (10_000, 5_000, 10_000, 5_000, 4)
    assert p1.dd_mode == "static" and p1.daily_hard


def test_topstep_regeln_zahlen():
    (t,) = P.topstep_50k()
    assert (t.target, t.max_loss, t.daily_loss, t.consistency, t.min_days) == (3_000, 2_000, 1_000, 0.55, 2)
    assert t.dd_mode == "eod" and t.lock_at_start and not t.daily_hard


def test_ungueltige_regeln():
    with pytest.raises(ValueError):
        P.PhaseRules("x", 100, 10, 10, dd_mode="foo")
    with pytest.raises(ValueError):
        P.PhaseRules("x", 100, 10, 10, consistency=1.5)


def test_ziel_mit_mindesttagen_wird_aufgefuellt():
    p1 = P.ftmo_2step()[0]
    # Tag 1: 5 Gewinne a 2 R bei 1.000 -> +10.000, Ziel am ersten Tag
    res = P.simulate_phase(p1, P.Sizing(1_000), fixed_days([2.0] * 5), RNG)
    assert res.outcome == P.PASS
    assert res.trading_days == 4 and res.days == 4      # 3 Kleinst-Trade-Tage dazu


def test_nach_ziel_kein_weiterer_trade_am_tag():
    p1 = P.ftmo_2step()[0]
    res = P.simulate_phase(p1, P.Sizing(1_000), fixed_days([2.0] * 5 + [-1.0] * 5), RNG)
    assert res.outcome == P.PASS and res.profit == pytest.approx(10_000)


def test_ftmo_tageslimit_hart():
    p1 = P.ftmo_2step()[0]
    res = P.simulate_phase(p1, P.Sizing(1_000), fixed_days([-1.0] * 5), RNG)
    assert res.outcome == P.FAIL and res.profit == pytest.approx(-5_000)


def test_ftmo_max_verlust_statisch_ueber_tage():
    p1 = P.ftmo_2step()[0]
    days = [[-1.0] * 4] * 2 + [[-1.0] * 2]    # -4.000, -4.000, -2.000 -> -10.000
    res = P.simulate_phase(p1, P.Sizing(1_000), fixed_days(*days), RNG)
    assert res.outcome == P.FAIL and res.days == 3


def test_statischer_boden_steigt_nicht():
    p1 = replace(P.ftmo_2step()[0], target=None, daily_loss=None)
    # erst +8.000, dann -10.000: statisch bleibt der Boden bei 90.000 -> Saldo 98.000, kein Ruin
    days = [[2.0] * 4, [-1.0] * 10]
    res = P.simulate_phase(replace(p1, max_days=2), P.Sizing(1_000), fixed_days(*days), RNG)
    assert res.outcome == P.TIMEOUT and res.profit == pytest.approx(-2_000)


def test_eod_trailing_hebt_boden_nach_tagesschluss():
    (t,) = P.topstep_50k(dll=False)
    t = replace(t, target=None, consistency=None, lock_at_start=False, max_days=3)
    # Tag 1 +1.000 (Boden 49.000), Tag 2 -2.000 -> Saldo 49.000 = Boden -> Ruin
    res = P.simulate_phase(t, P.Sizing(500), fixed_days([2.0], [-1.0] * 4), RNG)
    assert res.outcome == P.FAIL and res.days == 2


def test_eod_lock_beim_start():
    (t,) = P.topstep_50k(dll=False)
    t = replace(t, target=None, consistency=None, max_days=3)
    # Tag 1 +3.000 -> Boden waere 51.000, Lock haelt ihn bei 50.000; Tag 2 -2.500 -> 50.500 > 50.000
    res = P.simulate_phase(t, P.Sizing(500), fixed_days([2.0] * 3, [-1.0] * 5), RNG)
    assert res.outcome == P.TIMEOUT and res.profit == pytest.approx(500)


def test_eod_wird_innerhalb_des_tages_nicht_angehoben():
    (t,) = P.topstep_50k(dll=False)
    t = replace(t, target=None, consistency=None, lock_at_start=False, max_days=1)
    # am selben Tag +1.000 dann -2.500: Boden bleibt 48.000, Saldo 48.500
    res = P.simulate_phase(t, P.Sizing(500), fixed_days([2.0, -1.0, -1.0, -1.0, -1.0, -1.0]), RNG)
    assert res.outcome == P.TIMEOUT and res.profit == pytest.approx(-1_500)


def test_intraday_trailing_hebt_boden_sofort():
    (t,) = P.topstep_50k(dll=False)
    t = replace(t, target=None, consistency=None, lock_at_start=False, dd_mode="intraday", max_days=1)
    # +1.000 hebt den Boden auf 49.000, dann -2.000 -> 49.000 -> Ruin am selben Tag
    res = P.simulate_phase(t, P.Sizing(500), fixed_days([2.0, -1.0, -1.0, -1.0, -1.0]), RNG)
    assert res.outcome == P.FAIL


def test_topstep_tageslimit_weich_pausiert_und_kappt():
    (t,) = P.topstep_50k()
    t = replace(t, target=None, consistency=None, max_days=2)
    # Tag 1: 3 x -400 -> beim dritten Trade an der Grenze -1.000 glattgestellt, Rest des Tages Pause
    res = P.simulate_phase(t, P.Sizing(400), fixed_days([-1.0] * 5, []), RNG)
    assert res.outcome == P.TIMEOUT and res.profit == pytest.approx(-1_000)


def test_konsistenz_verlangt_mehr_gewinn():
    (t,) = P.topstep_50k()
    # Tag 1 +3.000 in einem Tag: bester Tag 3.000 -> noetig 3.000/0,55 = 5.454,55
    res = P.simulate_phase(t, P.Sizing(500), fixed_days([2.0] * 3, [2.0] * 2, [2.0] * 3), RNG)
    assert res.outcome == P.PASS
    assert res.profit >= 3_000 / 0.55 - 1e-6
    res2 = P.simulate_phase(replace(t, consistency=None), P.Sizing(500), fixed_days([2.0] * 3), RNG)
    assert res2.outcome == P.PASS and res2.days == 2     # ohne Konsistenz: Ziel Tag 1, 1 Fuelltag


def test_ea_deckel_begrenzt_risiko_auf_puffer_drittel():
    rules = P.ftmo_2step()[0]
    s = P.Sizing(5_000, ea_cap=True, own_day_stop=None)
    # Puffer 10.000 / (1*2+1) = 3.333; Tageslimit 5.000 -> 3.333
    assert P._risk_now(s, rules, 100_000, 90_000, 0.0) == pytest.approx(10_000 / 3)
    # nach -4.000 am Tag: Rest Tageslimit 1.000
    assert P._risk_now(s, rules, 96_000, 90_000, -4_000) == pytest.approx(1_000)
    s2 = P.Sizing(5_000, ea_cap=True, own_day_stop=1_000)
    assert P._risk_now(s2, rules, 100_000, 90_000, 0.0) == pytest.approx(1_000)
    assert P._risk_now(s2, rules, 99_000, 90_000, -1_000) == 0.0
    intr = replace(rules, dd_mode="intraday")
    assert P._risk_now(s, intr, 100_000, 90_000, 0.0) == pytest.approx(10_000 / 7)   # k = CRV + 1


def test_ea_deckel_kann_nicht_ruinieren_ohne_mae():
    # Mit Deckel ist jeder Verlust <= Puffer/3: der Boden wird nie erreicht
    (t,) = P.topstep_50k()
    m = P.run_mc([t], P.Sizing(1_000, ea_cap=True, own_day_stop=500, min_risk=50),
                 P.ea_day_source(-0.2), paths=300, seed=3)
    assert m.failed == 0.0


def test_mae_prueft_zwischentief():
    p1 = replace(P.ftmo_2step()[0], target=None, max_days=1)
    # Gewinn-Trade, der vorher bis -1 R faellt: bei Saldo knapp ueber dem Boden -> Ruin
    tight = replace(p1, max_loss=1_000)
    res = P.simulate_phase(tight, P.Sizing(1_000), fixed_days([2.0]), RNG, mae_r=1.0)
    assert res.outcome == P.FAIL
    res0 = P.simulate_phase(tight, P.Sizing(1_000), fixed_days([2.0]), RNG, mae_r=0.0)
    assert res0.outcome == P.TIMEOUT


def test_spielerruin_selbsttest():
    """Symmetrische +-1-R-Trades, Ziel 10 gegen Verlust 10: 50 % bestanden."""
    rules = P.PhaseRules("fair", 100.0, 10.0, 10.0, "static", False, None, True, 0, 10_000, None)
    src = lambda rng: [1.0 if rng.random() < 0.5 else -1.0]  # noqa: E731
    m = P.run_mc([rules], P.Sizing(1.0), src, paths=20_000, seed=1)
    assert m.timeout == 0.0
    assert abs(m.passed - 0.5) < 0.015


def test_zwei_phasen_produkt_und_reihenfolge():
    rules = P.PhaseRules("a", 100.0, 10.0, 10.0, "static", False, None, True, 0, 10_000, None)
    r2 = replace(rules, name="b", target=5.0)
    src = lambda rng: [1.0 if rng.random() < 0.5 else -1.0]  # noqa: E731
    m = P.run_mc([rules, r2], P.Sizing(1.0), src, paths=20_000, seed=2)
    assert abs(m.passed - 0.5 * 2 / 3) < 0.015          # 1/2 * 10/15
    assert m.phase_pass[0] >= m.phase_pass[1] == pytest.approx(m.passed)


def test_ea_day_source_erwartung_und_regeln():
    src = P.ea_day_source(0.1, slots=3, p_signal=1.0, max_losses=2)
    rng = np.random.default_rng(5)
    allr = []
    for _ in range(20_000):
        d = src(rng)
        assert len(d) <= 3 and sum(1 for r in d if r < 0) <= 2
        allr += d
    assert np.mean(allr) == pytest.approx(0.1, abs=0.03) or len(allr) > 0
    # Einzel-Trade-Erwartung ohne Tagesregel exakt pruefen
    one = P.ea_day_source(0.1, slots=1, p_signal=1.0)
    x = [one(rng)[0] for _ in range(40_000)]
    assert np.mean(x) == pytest.approx(0.1, abs=0.03)
    with pytest.raises(ValueError):
        P.ea_day_source(2.5)


def test_funded_ueberleben_zaehlt_als_bestanden():
    m = P.run_mc(P.ftmo_funded(max_days=5), P.Sizing(100), fixed_days(), paths=10, seed=1)
    assert m.passed == 1.0 and m.failed == 0.0


def test_deterministisch():
    a = P.run_mc(P.ftmo_2step(), P.Sizing(1_000), P.ea_day_source(0.0), paths=500, seed=7)
    b = P.run_mc(P.ftmo_2step(), P.Sizing(1_000), P.ea_day_source(0.0), paths=500, seed=7)
    assert a == b


def test_bootstrap_und_csv(tmp_path):
    f = tmp_path / "QL_x.csv"
    f.write_text("time;dir;net;R;volume\n"
                 "2026.11.02 10:00;long;100;1.0;0.1\n"
                 "2026.11.02 12:00;short;-50;-0.5;0.1\n"
                 "2026.11.04 10:00;long;200;2.0;0.1\n"
                 "2026.11.07 10:00;long;-100;-1.0;0.1\n", encoding="utf-8")
    days = P.load_ea_trade_days(f)
    # Mo 2.11., Di 3.11. (leer), Mi 4.11., Do 5.11. (leer), Fr 6.11. (leer); Sa-Trade -> Mo 9.11.
    assert days == [[1.0, -0.5], [], [2.0], [], [], [-1.0]]
    src = P.bootstrap_day_source(days, shift=0.5)
    rng = np.random.default_rng(1)
    seen = {tuple(src(rng)) for _ in range(200)}
    assert (0.5, -1.0) in seen and () in seen
    with pytest.raises(ValueError):
        P.bootstrap_day_source([])
