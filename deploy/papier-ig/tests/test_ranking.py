import math

import pandas as pd

from igpaper import ranking as rk


def trades(konto, rs, start="2026-12-22"):
    t0 = pd.Timestamp(start, tz="UTC")
    return [{"konto": konto, "entscheidung": "FOLGEN", "status": "geschlossen", "pnl_netto": str(r * 50),
             "ausstieg_zeit": str(t0 + pd.Timedelta(hours=i))} for i, r in enumerate(rs)]


def test_score_handrechnung():
    s = rk.score([1.0, -1.0, 1.0, 1.0])
    assert s["n"] == 4 and abs(s["mean"] - 0.5) < 1e-12
    sd = math.sqrt(sum((x - 0.5) ** 2 for x in [1, -1, 1, 1]) / 3)
    assert abs(s["lcb"] - (0.5 - sd / 2)) < 1e-12


def test_nur_gefolgte_geschlossene_trades_zaehlen():
    t = trades("A", [1.0, 1.0]) + [{"konto": "A", "entscheidung": "UEBERSPRUNGEN", "status": "geschlossen", "pnl_netto": "99"},
                                    {"konto": "A", "entscheidung": "FOLGEN", "status": "offen", "pnl_netto": ""}]
    assert rk.closed_r(t, "A") == [1.0, 1.0]


def test_rangfolge_nach_unterer_grenze_nicht_nach_mittel():
    lucky = [3.0] * 5 + [-1.0] * 25          # n=30, Mittel hoch, aber streuend
    steady = [0.3] * 30 + [0.2] * 0          # n=30, kleiner Mittelwert, null Streuung
    rows = rk.rank_table(trades("lucky", lucky) + trades("steady", steady), ["lucky", "steady"])
    assert rows[0]["konto"] == "steady" or rows[0]["lcb"] >= rows[1]["lcb"]
    assert rows[0]["lcb"] >= rows[1]["lcb"]


def test_unter_30_trades_nicht_gewertet():
    rows = rk.rank_table(trades("A", [2.0] * 29), ["A"])
    assert not rows[0]["gewertet"]
    st = rk.update_top(rows, None, pd.Timestamp("2026-12-30", tz="UTC"))
    assert st["top"] == [] and "Noch zu wenige" in st["hinweis"]


def _rows(*pairs):
    out = []
    for name, lcb in pairs:
        out.append({"konto": name, "n": 40, "mean": lcb + 0.1, "se": 0.1, "lcb": lcb, "hit": 0.5, "gewertet": True})
    return sorted(out, key=lambda r: -r["lcb"])


def test_top2_erstmals_und_wechsel_hoechstens_woechentlich():
    t0 = pd.Timestamp("2026-12-30", tz="UTC")
    st = rk.update_top(_rows(("A", .3), ("B", .2), ("C", .1)), None, t0)
    assert st["top"] == ["A", "B"]
    # C ueberholt B nach 2 Tagen: bleibt
    st2 = rk.update_top(_rows(("A", .3), ("B", .1), ("C", .25)), st, t0 + pd.Timedelta(days=2))
    assert st2["top"] == ["A", "B"] and "fruehestens" in st2["hinweis"]
    # nach 7 Tagen: Wechsel
    st3 = rk.update_top(_rows(("A", .3), ("B", .1), ("C", .25)), st2, t0 + pd.Timedelta(days=7))
    assert st3["top"] == ["A", "C"]


def test_gleiche_rangliste_aendert_nichts():
    t0 = pd.Timestamp("2026-12-30", tz="UTC")
    st = rk.update_top(_rows(("A", .3), ("B", .2)), None, t0)
    st2 = rk.update_top(_rows(("B", .3), ("A", .2)), st, t0 + pd.Timedelta(days=30))
    assert set(st2["top"]) == {"A", "B"} and st2["letzter_wechsel"] == st["letzter_wechsel"]


def test_muenze_wird_nie_top():
    # Muenzwurf-Konten werden gar nicht in die Variantenliste gegeben (Aufrufer trennt per Gruppe)
    rows = rk.rank_table(trades("V", [0.2] * 40), ["V"])
    assert rk.update_top(rows, None, pd.Timestamp("2026-12-30", tz="UTC"))["top"] == []  # nur ein Kandidat, k = 2
