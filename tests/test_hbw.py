"""Kausalitaets- und Handrechnungstests fuer scripts/check_hbw.py (H-BW1, H-BW2)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_hbw as h  # noqa: E402


def _matrix(tage=400, seed=0, effekt=None, start="2024-01-01"):
    idx = pd.bdate_range(start, periods=tage, tz="UTC")
    rng = np.random.default_rng(seed)
    a = rng.normal(0, 10, size=(tage, 24))
    if effekt:
        for hh, v in effekt.items():
            a[:, hh] += v
    return pd.DataFrame(a, index=idx, columns=range(24))


def test_waehle_stunde_findet_klaren_effekt_und_vorzeichen():
    m = _matrix(effekt={5: -6.0})
    st, sgn, t = h.waehle_stunde(m.iloc[:200].to_numpy())
    assert st == 5 and sgn == -1.0 and abs(t) >= 2.5


def test_kein_handel_bei_reinem_rauschen_ohne_streuung():
    m = pd.DataFrame(np.zeros((300, 24)), index=pd.bdate_range("2024-01-01", periods=300, tz="UTC"), columns=range(24))
    assert len(h.bw1_trades(m, holdout_start=pd.Timestamp("2030-01-01", tz="UTC"))) == 0


def test_handrechnung_netto_ist_brutto_minus_kosten():
    m = _matrix(tage=420, effekt={7: 12.0})
    tr = h.bw1_trades(m, cost_bp=1.2, holdout_start=pd.Timestamp("2030-01-01", tz="UTC"))
    assert len(tr) > 50 and set(tr.stunde) == {7} and set(tr.richtung) == {1.0}
    assert np.allclose(tr.netto_bp, tr.brutto_bp - 1.2)
    assert np.allclose(tr.brutto_bp.to_numpy(), m.loc[tr.tag, 7].to_numpy())


def test_auswahl_kausal_testmonat_aendert_auswahl_nicht():
    m = _matrix(tage=420, effekt={7: 12.0}, seed=3)
    ho = pd.Timestamp("2030-01-01", tz="UTC")
    a = h.bw1_trades(m, holdout_start=ho)
    letzter = a.monat.iloc[-1]
    m2 = m.copy()
    per = pd.DatetimeIndex(m2.index).tz_localize(None).to_period("M").astype(str)
    m2.loc[per == letzter, :] = m2.loc[per == letzter, :] * -50 + 999   # Testmonat voellig veraendern
    b = h.bw1_trades(m2, holdout_start=ho)
    assert a[a.monat == letzter].stunde.iloc[0] == b[b.monat == letzter].stunde.iloc[0]
    assert (a[a.monat == letzter].richtung.iloc[0]) == (b[b.monat == letzter].richtung.iloc[0])


def test_holdout_gesperrt():
    m = _matrix(tage=700, start="2024-01-01")
    tr = h.bw1_trades(m, holdout_start=pd.Timestamp("2025-06-01", tz="UTC"))
    assert pd.Timestamp(tr.tag.max()) < pd.Timestamp("2025-06-01", tz="UTC") or len(tr) == 0


def test_placebo_haelt_tageswerte_zusammen_und_zerstoert_effekt():
    m = _matrix(tage=300, effekt={5: 20.0})
    p = h.placebo_matrix(m, np.random.default_rng(1))
    assert np.allclose(np.sort(m.to_numpy(), axis=1), np.sort(p.to_numpy(), axis=1))
    assert abs(p[5].mean()) < 5 < m[5].mean()


def _spy_tage(werte, tz="America/New_York"):
    """werte: Liste (vortag_schluss_erste_kerze, erste_close, letzte_open, letzte_close) je Tag."""
    rows = []
    for i, (fc, lo, lc) in enumerate(werte):
        tag = pd.Timestamp("2025-03-03") + pd.Timedelta(days=i)
        for k, hm in enumerate(["09:30", "10:30", "11:30", "12:30", "13:30", "14:30", "15:30"]):
            ts = pd.Timestamp(f"{tag:%Y-%m-%d} {hm}", tz=tz)
            if hm == "09:30":
                o, c = 100.0, fc
            elif hm == "15:30":
                o, c = lo, lc
            else:
                o, c = 100.0, 100.0
            rows.append((ts, o, c))
    d = pd.DataFrame(rows, columns=["ts", "Open", "Close"]).set_index("ts")
    return d


def test_bw2_signal_nur_aus_erster_stunde_und_vortag_handrechnung():
    # Tag0: Schluss der letzten Kerze 100 -> Tag1 erste Kerze Schluss 101 (+1 %) -> Long, letzte Kerze 100 -> 100.1 (+10 bp)
    d = _spy_tage([(100.0, 100.0, 100.0), (101.0, 100.0, 100.1)])
    d.index = d.index.tz_convert("UTC")
    tr = h.bw2_trades(d, cost_bp=1.2, holdout_start=pd.Timestamp("2030-01-01", tz="UTC"))
    assert len(tr) == 1
    assert tr.richtung.iloc[0] == 1.0
    assert abs(tr.netto_bp.iloc[0] - (10.0 - 1.2)) < 1e-6


def test_bw2_signal_kausal_letzte_kerze_aendert_signal_nicht():
    d1 = _spy_tage([(100.0, 100.0, 100.0), (99.0, 100.0, 100.5)])
    d2 = _spy_tage([(100.0, 100.0, 100.0), (99.0, 100.0, 90.0)])
    for d in (d1, d2):
        d.index = d.index.tz_convert("UTC")
    t1 = h.bw2_trades(d1, holdout_start=pd.Timestamp("2030-01-01", tz="UTC"))
    t2 = h.bw2_trades(d2, holdout_start=pd.Timestamp("2030-01-01", tz="UTC"))
    assert t1.richtung.iloc[0] == t2.richtung.iloc[0] == -1.0


def test_bw2_schwelle_no_trade_und_umgekehrt():
    d = _spy_tage([(100.0, 100.0, 100.0), (100.05, 100.0, 100.1)])   # +0,05 % < 0,1 %
    d.index = d.index.tz_convert("UTC")
    assert len(h.bw2_trades(d, holdout_start=pd.Timestamp("2030-01-01", tz="UTC"))) == 0
    d = _spy_tage([(100.0, 100.0, 100.0), (101.0, 100.0, 100.1)])
    d.index = d.index.tz_convert("UTC")
    u = h.bw2_trades(d, umgekehrt=True, holdout_start=pd.Timestamp("2030-01-01", tz="UTC"))
    assert u.richtung.iloc[0] == -1.0


def test_urteil_verwirft_ohne_trades():
    assert h.urteil_bw1({"n": 0}, 0).startswith("verworfen")
    assert h.urteil_bw2({"n": 0}, 0).startswith("verworfen")
