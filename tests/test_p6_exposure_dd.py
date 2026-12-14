import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_p5_dd_perzentile as p5  # noqa: E402
import check_p6_exposure_dd as p6  # noqa: E402


def _df(n=400, seed=0):
    rng = np.random.default_rng(seed)
    r = rng.normal(0.0004, 0.01, n)
    d = pd.DataFrame({"date": pd.date_range("2000-01-03", periods=n, freq="B")})
    for k, v in enumerate("ABCD"):
        d[f"{v}_base1x"] = r * (1.0 + 0.5 * k)   # Varianten bewusst verschieden
        d[f"{v}_bh"] = r * 1.5
    return d


def test_cagr_konstante_rendite():
    assert p6.cagr(np.full(252, 0.0), 252) == pytest.approx(0.0)
    assert p6.cagr(np.full(252, 0.001)) == pytest.approx(1.001 ** 252 - 1)


def test_cagr_exponent_bei_anderer_laenge():
    # n != 252: 504 Tage mit 0,05 % -> nav^(252/504) - 1 (ohne Exponent waere es nav - 1)
    r = np.full(504, 0.0005)
    assert p6.cagr(r) == pytest.approx(1.0005 ** 252 - 1)
    assert p6.cagr(r) != pytest.approx(1.0005 ** 504 - 1)
    r2 = np.full(126, 0.001)
    assert p6.cagr(r2) == pytest.approx(1.001 ** 252 - 1)


def test_f_eins_gleich_p5_zahlen_variante_b():
    df = _df()
    base, _, _, _ = p5.variante_serien(df, "B")
    base_a, _, _, _ = p5.variante_serien(df, "A")
    assert not np.allclose(base, base_a)  # Fixture unterscheidet A und B
    res = p6.rechne(df, n_pfade=30, fraktionen=(1.0,), blocklaengen=(21,))
    mb, _ = p5.bootstrap_maxdd(base, base, 21, len(base), 30, p6.SEED)
    k = p5.kennzahlen(mb)
    eins = res[(res.horizont_tage == len(base))].iloc[0]
    for spalte in ("p50", "p95", "p99", "anteil_unter_minus20"):
        assert eins[spalte] == pytest.approx(k[spalte], abs=1e-12), spalte
    assert eins.maxdd_historisch == pytest.approx(-p5.max_drawdown(base) * 100.0, abs=1e-12)
    assert eins.cagr_historisch == pytest.approx(p6.cagr(base) * 100.0, abs=1e-12)


def test_gepaarte_ziehung_f_halb_gleich_direkter_lauf_mit_skalierter_reihe():
    df = _df()
    base, _, _, _ = p5.variante_serien(df, "B")
    res = p6.rechne(df, n_pfade=25, fraktionen=(1.0, 0.5), blocklaengen=(21,))
    # gleiche Indexvektoren: Bootstrap der vorab skalierten Reihe muss dasselbe liefern
    mb, _ = p5.bootstrap_maxdd(0.5 * base, base, 21, len(base), 25, p6.SEED)
    k = p5.kennzahlen(mb)
    halb = res[(res.f == 0.5) & (res.horizont_tage == len(base))].iloc[0]
    for spalte in ("p50", "p95", "p99", "anteil_unter_minus20"):
        assert halb[spalte] == pytest.approx(k[spalte], abs=1e-12), spalte


def test_kleineres_f_kleinerer_drawdown_gepaart():
    df = _df()
    res = p6.rechne(df, n_pfade=40, fraktionen=(1.0, 0.5), blocklaengen=(21,))
    for hz, g in res.groupby("horizont_tage"):
        a = g[g.f == 1.0].iloc[0]
        b = g[g.f == 0.5].iloc[0]
        assert b.p95 < a.p95 and b.p50 < a.p50


def test_groesstes_f_grenzfall_gleich_20_zaehlt_mit():
    res = pd.DataFrame({"f": [0.8, 0.7], "blocklaenge": [21, 21], "horizont_tage": [10, 10], "p95": [20.0015, 20.0]})
    assert p6.groesstes_f(res).iloc[0].f_max == 0.7   # p95 == 20 zaehlt (<=)
    res.loc[1, "p95"] = 20.0015
    assert np.isnan(p6.groesstes_f(res).iloc[0].f_max)


def test_groesstes_f_und_kein_treffer():
    res = pd.DataFrame({"f": [1.0, 0.5, 1.0, 0.5], "blocklaenge": [21, 21, 63, 63], "horizont_tage": [10, 10, 10, 10],
                        "p95": [30.0, 15.0, 30.0, 25.0]})
    gf = p6.groesstes_f(res).set_index("blocklaenge")
    assert gf.loc[21, "f_max"] == 0.5
    assert np.isnan(gf.loc[63, "f_max"])


def test_holdout_sperre_ueber_p5(tmp_path):
    d = _df(10)
    d.loc[5, "date"] = pd.Timestamp("2023-02-01")
    p = tmp_path / "holdout.csv"
    d.to_csv(p, index=False)
    with pytest.raises(SystemExit):
        p5.lade(p)


def test_regression_bricht_bei_abweichung(tmp_path):
    ref = pd.DataFrame({"variante": ["B"], "serie": ["base1x"], "seed": [50], "blocklaenge": [21], "horizont_tage": [100],
                        "p50": [1.0], "p95": [2.0], "p99": [3.0], "anteil_unter_minus20": [0.0], "maxdd_historisch": [5.0]})
    p = tmp_path / "p5.csv"
    ref.to_csv(p, index=False)
    res = pd.DataFrame({"f": [1.0], "blocklaenge": [21], "horizont_tage": [100], "p50": [1.0], "p95": [2.5],
                        "p99": [3.0], "anteil_unter_minus20": [0.0], "maxdd_historisch": [5.0]})
    with pytest.raises(SystemExit):
        p6.pruefe_regression(res, p)
    res.loc[0, "p95"] = 2.0
    p6.pruefe_regression(res, p)


def test_regression_bricht_bei_fehlender_f_eins_zeile(tmp_path):
    ref = pd.DataFrame({"variante": ["B"], "serie": ["base1x"], "seed": [50], "blocklaenge": [21], "horizont_tage": [100],
                        "p50": [1.0], "p95": [2.0], "p99": [3.0], "anteil_unter_minus20": [0.0], "maxdd_historisch": [5.0]})
    p = tmp_path / "p5.csv"
    ref.to_csv(p, index=False)
    ohne_eins = pd.DataFrame({"f": [0.5], "blocklaenge": [21], "horizont_tage": [100], "p50": [1.0], "p95": [2.0],
                              "p99": [3.0], "anteil_unter_minus20": [0.0], "maxdd_historisch": [5.0]})
    with pytest.raises(SystemExit):
        p6.pruefe_regression(ohne_eins, p)


# --- Unabhaengige Referenz (2026-12-12 Nachtschicht): eigener Code statt der P5-Funktionen, damit auch Fehler in
# den gemeinsam genutzten Funktionen (Perzentil, MaxDD, Blockziehung) und in der Verdrahtung (Seed, L, Horizont)
# auffallen. Jede Zeile bewusst als einfache Schleife geschrieben.

def _idx_ref(n_src, n_out, L, rng):
    """Stationaerer Block-Bootstrap: gleiche Reihenfolge der Zufallszahlen wie P5 (erst random, dann integers)."""
    u = rng.random(n_out)
    starts = rng.integers(0, n_src, n_out)
    out = np.empty(n_out, dtype=int)
    cur = 0
    for t in range(n_out):
        if t == 0 or u[t] < 1.0 / L:
            cur = int(starts[t])
        else:
            cur = (cur + 1) % n_src
        out[t] = cur
    return out


def _maxdd_ref(ret):
    """Tiefster Abstand zum bisherigen Hoechststand (negativ), NAV ohne Anfangswert 1 wie P5."""
    nav, peak, worst = 1.0, -np.inf, 0.0
    for r in ret:
        nav *= 1.0 + r
        peak = max(peak, nav)
        worst = min(worst, nav / peak - 1.0)
    return worst


def _perz_ref(x, q):
    """Lineares Perzentil (numpy-Standard), von Hand: Position q/100*(n-1), zwischen Nachbarn interpoliert."""
    s = sorted(x)
    pos = q / 100.0 * (len(s) - 1)
    lo = int(np.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def _cagr_ref(ret):
    nav = 1.0
    for r in ret:
        nav *= 1.0 + r
    return nav ** (252.0 / len(ret)) - 1.0


def test_maxdd_ist_maximum_nicht_endwert():
    r = np.array([0.10, -0.50, 0.20])          # NAV 1,10 / 0,55 / 0,66: tiefster Punkt -50 %, Ende nur -40 %
    assert p5.max_drawdown(r) == pytest.approx(-0.5)
    assert _maxdd_ref(r) == pytest.approx(-0.5)
    assert p5.max_drawdown(0.5 * r) == pytest.approx(_maxdd_ref(0.5 * r))


def test_perzentile_gegen_handrechnung():
    # Schaden S = 1..101 %: p50 = 51, p95 = 96, p99 = 100 (linear, exakt auf Stuetzstellen)
    maxdd = -np.arange(1, 102) / 100.0
    k = p5.kennzahlen(maxdd)
    assert (k["p50"], k["p95"], k["p99"]) == pytest.approx((51.0, 96.0, 100.0))
    # Zwischen den Stuetzstellen: 0..10 -> p95 = 9,5
    k2 = p5.kennzahlen(-np.arange(0, 11) / 100.0)
    assert k2["p95"] == pytest.approx(9.5)
    assert k2["anteil_unter_minus20"] == 0.0
    assert p5.kennzahlen(np.array([-0.25, -0.35, -0.10, -0.20]))["anteil_unter_minus20"] == 0.5  # -20 % zaehlt nicht


@pytest.mark.parametrize("L,seed", [(5, 7), (63, 11)])
def test_rechne_gegen_unabhaengige_referenz(L, seed):
    """Volle Kette mit eigenem Code: andere Blocklaenge, anderer Seed, beide Horizonte, zwei f, alle Spalten."""
    df = _df(300, seed=3)
    base = df["B_base1x"].to_numpy(float)
    n_pf, fr = 30, (1.0, 0.6)
    res = p6.rechne(df, n_pfade=n_pf, seed=seed, fraktionen=fr, blocklaengen=(L,))
    assert sorted(res.horizont_tage.unique()) == sorted({len(base), p5.HORIZONT_10J})
    anteile = []
    for hz in (len(base), p5.HORIZONT_10J):
        dd = {f: [] for f in fr}
        cg = {f: [] for f in fr}
        for b in range(n_pf):
            idx = _idx_ref(len(base), hz, L, np.random.default_rng([seed, L, b]))
            r = base[idx]
            for f in fr:
                dd[f].append(_maxdd_ref(f * r))
                cg[f].append(_cagr_ref(f * r))
        for f in fr:
            z = res[(res.f == f) & (res.horizont_tage == hz)]
            assert len(z) == 1
            z = z.iloc[0]
            s = [-x * 100.0 for x in dd[f]]
            for spalte, q in (("p50", 50), ("p95", 95), ("p99", 99)):
                assert z[spalte] == pytest.approx(_perz_ref(s, q), abs=1e-9), (spalte, f, hz)
            anteil = sum(x < -0.20 for x in dd[f]) / n_pf
            anteile.append(anteil)
            assert z.anteil_unter_minus20 == pytest.approx(anteil, abs=1e-12), (f, hz)
            assert z.median_cagr_bootstrap == pytest.approx(np.median(cg[f]) * 100.0, abs=1e-9), (f, hz)
            assert z.maxdd_historisch == pytest.approx(-_maxdd_ref(f * base) * 100.0, abs=1e-9), f
            assert z.cagr_historisch == pytest.approx(_cagr_ref(f * base) * 100.0, abs=1e-9), f
            assert (z.blocklaenge, z.seed, z.n_pfade, z.n_zeilen) == (L, seed, n_pf, len(base))
    assert any(0.0 < a < 1.0 for a in anteile)   # Fixture trifft die -20-%-Grenze in mindestens einer Zelle


def test_regression_toleranz_streng(tmp_path):
    ref = pd.DataFrame({"variante": ["B"], "serie": ["base1x"], "seed": [50], "blocklaenge": [21], "horizont_tage": [100],
                        "p50": [1.0], "p95": [2.0], "p99": [3.0], "anteil_unter_minus20": [0.1], "maxdd_historisch": [5.0]})
    p = tmp_path / "p5.csv"
    ref.to_csv(p, index=False)
    ok = ref.drop(columns=["variante", "serie", "seed"]).assign(f=1.0)
    p6.pruefe_regression(ok, p)
    for spalte in ("p50", "p95", "p99", "anteil_unter_minus20", "maxdd_historisch"):
        fast = ok.copy()
        fast.loc[0, spalte] += 1e-12            # Rundungsrauschen: geht durch
        p6.pruefe_regression(fast, p)
        schlecht = ok.copy()
        schlecht.loc[0, spalte] += 1e-6         # echte Abweichung: muss abbrechen, fuer jede Spalte
        with pytest.raises(SystemExit):
            p6.pruefe_regression(schlecht, p)


def test_gespeichertes_ergebnis_konsistent():
    """Nur lesend: results/P6_exposure_dd.csv passt zu P5 (f = 1,0) und zur Kurzfassung im SUMMARY."""
    if not p6.OUT_CSV.exists() or not p6.P5_CSV.exists():
        pytest.skip("Ergebnisdateien fehlen")
    res = pd.read_csv(p6.OUT_CSV)
    assert len(res) == len(p6.FRAKTIONEN) * len(p6.BLOCKLAENGEN) * 2
    p6.pruefe_regression(res)
    gf = p6.groesstes_f(res).set_index(["blocklaenge", "horizont_tage"]).f_max.to_dict()
    assert gf == {(21, 8046): 0.5, (21, 2520): 0.7, (63, 8046): 0.6, (63, 2520): 0.7}


def test_regression_prueft_p99_und_maxdd_historisch(tmp_path):
    ref = pd.DataFrame({"variante": ["B"], "serie": ["base1x"], "seed": [50], "blocklaenge": [21], "horizont_tage": [100],
                        "p50": [1.0], "p95": [2.0], "p99": [3.0], "anteil_unter_minus20": [0.0], "maxdd_historisch": [5.0]})
    p = tmp_path / "p5.csv"
    ref.to_csv(p, index=False)
    ok = pd.DataFrame({"f": [1.0], "blocklaenge": [21], "horizont_tage": [100], "p50": [1.0], "p95": [2.0],
                       "p99": [3.0], "anteil_unter_minus20": [0.0], "maxdd_historisch": [5.0]})
    p6.pruefe_regression(ok, p)
    for spalte, wert in (("p99", 3.5), ("maxdd_historisch", 6.0)):
        schlecht = ok.copy()
        schlecht.loc[0, spalte] = wert
        with pytest.raises(SystemExit):
            p6.pruefe_regression(schlecht, p)
