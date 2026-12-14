"""Tests fuer scripts/check_p7_risikogleich.py (P7, risikogleicher Vergleich)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import check_p7_risikogleich as p7


def _reihe(seed: int = 1, n: int = 3000, mu: float = 0.0004, sd: float = 0.012) -> np.ndarray:
    return np.random.default_rng(seed).normal(mu, sd, n)


def test_mix_endpunkte_und_linear():
    r, rf = _reihe(), np.full(3000, 0.0001)
    assert np.allclose(p7.mix(r, rf, 1.0), r)
    assert np.allclose(p7.mix(r, rf, 0.0), rf)
    assert np.allclose(p7.mix(r, rf, 0.3), 0.3 * r + 0.7 * rf)


def test_max_dd_bekanntes_beispiel():
    # nav 1.1, 0.88, 0.968 -> Spitze 1.1, Tief 0.88 -> -20 %
    assert p7.max_dd(np.array([0.1, -0.2, 0.1])) == pytest.approx(-0.2)
    assert p7.max_dd(np.array([0.01, 0.02])) == 0.0


def test_max_dd_wie_qlab_metrics():
    from qlab import metrics
    r = _reihe(3)
    nav = pd.Series(np.cumprod(1 + r))
    assert p7.max_dd(r) == pytest.approx(float(metrics.drawdown(nav).min()), abs=1e-14)


@pytest.mark.parametrize("ziel", [-0.05, -0.12, -0.25])
def test_match_w_trifft_ziel(ziel):
    r, rf = _reihe(2, sd=0.015), np.full(3000, 0.0001)
    w, capped = p7.match_w(r, rf, ziel)
    assert not capped
    assert 0.0 < w < 1.0
    assert p7.max_dd(p7.mix(r, rf, w)) == pytest.approx(ziel, abs=p7.TOL)


def test_match_w_deckel_wenn_benchmark_flacher():
    r, rf = _reihe(4, sd=0.002), np.full(3000, 0.0001)
    assert p7.max_dd(r) > -0.5
    w, capped = p7.match_w(r, rf, -0.5)
    assert (w, capped) == (1.0, True)


def test_monoton_auf_zufallsreihe():
    r, rf = _reihe(5), np.full(3000, 0.0001)
    assert p7.check_monoton(r, rf)


def test_returns_on_zinst_luecken_auf_und_meldet_fehlende():
    idx = pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-03"])
    lv = pd.Series([100.0, 110.0, 121.0], index=idx)
    out = p7.returns_on(lv, idx[[0, 2]])
    assert out.iloc[0] == pytest.approx(0.21)
    with pytest.raises(ValueError):
        p7.returns_on(lv, pd.DatetimeIndex(list(idx) + [pd.Timestamp("2020-01-06")]))


def _df(d_haupt: float) -> pd.DataFrame:
    rows = []
    for z in ("1991-2022", "1991-2006"):
        for f in p7.F_GRID:
            for b in p7.BENCH:
                rows.append({"zeitraum": z, "f": f, "vergleich": b, "d_cagr": 0.05})
    df = pd.DataFrame(rows)
    m = (df["zeitraum"] == "1991-2022") & (df["f"] == 1.0) & (df["vergleich"] == p7.HAUPT)
    df.loc[m, "d_cagr"] = d_haupt
    return df


def test_gegenfall_nimmt_hauptsicht():
    assert p7.gegenfall(_df(-0.001)) == (-0.001, "Erfolgsfall 2 nach Risiko NICHT belegt")
    assert p7.gegenfall(_df(0.0))[1] == "Erfolgsfall 2 nach Risiko NICHT belegt"
    assert p7.gegenfall(_df(0.02))[1] == "beschreibend vorn (kein Beleg)"


def test_rechne_synthetisch_paart_und_differenz():
    idx = pd.bdate_range("1991-03-01", periods=8000)
    idx = idx[idx <= p7.END]
    n = len(idx)
    R = pd.DataFrame({"Korb": _reihe(6, n, 0.0003, 0.006)}, index=idx)
    for i, b in enumerate(p7.BENCH):
        R[b] = _reihe(10 + i, n, 0.0004, 0.012)
    rf = pd.Series(0.0001, index=idx)
    df = p7.rechne(R, rf)
    assert len(df) == len(p7.PERIODS) * len(p7.F_GRID) * len(p7.BENCH)
    assert np.allclose(df["d_cagr"], df["cagr_korb"] - df["cagr_vergleich"])
    ok = ~df["gedeckelt"]
    assert np.allclose(df.loc[ok, "maxdd_korb"], df.loc[ok, "maxdd_vergleich"], atol=1e-6)
    # kleineres f -> flacherer Korb -> kleineres w beim selben Vergleich
    full = df[(df["zeitraum"] == "1991-2022") & (df["vergleich"] == p7.BENCH[0])].set_index("f")
    assert full.loc[0.5, "w"] < full.loc[0.7, "w"] < full.loc[1.0, "w"]


def test_ergebnisdatei_falls_vorhanden():
    if not p7.OUT_CSV.exists():
        pytest.skip("P7 noch nicht gerechnet")
    df = pd.read_csv(p7.OUT_CSV)
    assert len(df) == 27
    assert (pd.to_datetime(df["ende"]) <= p7.END).all()
    assert pd.to_datetime(df["start"]).min() >= p7.START
    ok = ~df["gedeckelt"]
    assert np.allclose(df.loc[ok, "maxdd_korb"], df.loc[ok, "maxdd_vergleich"], atol=1e-6)
    assert np.allclose(df["d_cagr"], df["cagr_korb"] - df["cagr_vergleich"])


# --- Haertung nach der Gegenpruefung 2026-12-12 (ueberlebende Mutanten M4, M6, M8-M13, M15, M16) ---

def _synth_R(seed: int = 7) -> tuple[pd.DataFrame, pd.Series]:
    idx = pd.bdate_range("1991-03-01", "2022-12-30")
    rng = np.random.default_rng(seed)
    n = len(idx)
    R = pd.DataFrame({"Korb": rng.normal(0.0003, 0.006, n)}, index=idx)
    for i, b in enumerate(p7.BENCH):
        R[b] = rng.normal(0.0003, 0.011 + 0.002 * i, n)
    # rf zeitvariabel und mit Vorlauf, damit eine Ausrichtung nach Position statt Datum auffaellt
    ridx = pd.bdate_range("1990-01-01", "2022-12-30")
    rf = pd.Series(0.00005 + 0.00015 * (np.sin(np.arange(len(ridx)) / 500.0) + 1.0), index=ridx)
    return R, rf


@pytest.fixture(scope="module")
def synth_df():
    R, rf = _synth_R()
    return R, rf, p7.rechne(R, rf)


def test_hauptsicht_literal():
    assert p7.HAUPT == "US-Markt mit Dividenden"
    assert p7.HAUPT in p7.BENCH


def test_zellen_unabhaengig_nachgerechnet(synth_df):
    from qlab import metrics
    R, rf, df = synth_df
    for _, row in df.iterrows():
        sub = R.loc[row["start"]:row["ende"]]
        rfs = rf.reindex(sub.index)
        korb = row["f"] * sub["Korb"] + (1 - row["f"]) * rfs
        bench = row["w"] * sub[row["vergleich"]] + (1 - row["w"]) * rfs
        mk, mb = metrics.summarize(korb, rfs), metrics.summarize(bench, rfs)
        assert row["maxdd_korb"] == pytest.approx(mk["max_dd"], abs=1e-12)
        assert row["cagr_korb"] == pytest.approx(mk["cagr"], abs=1e-12)
        assert row["cagr_vergleich"] == pytest.approx(mb["cagr"], abs=1e-12)
        assert row["sharpe_korb"] == pytest.approx(mk["sharpe"], abs=1e-9)
        assert row["sharpe_vergleich"] == pytest.approx(mb["sharpe"], abs=1e-9)
        assert row["maxdd_vergleich"] == pytest.approx(row["maxdd_korb"], abs=p7.TOL)


def test_sharpe_nutzt_rf(synth_df):
    from qlab import metrics
    R, rf, df = synth_df
    z = df[(df["zeitraum"] == "1991-2022") & (df["f"] == 1.0)].iloc[0]
    ohne = metrics.summarize(R["Korb"], pd.Series(0.0, index=R.index))["sharpe"]
    assert abs(z["sharpe_korb"] - ohne) > 1e-3


def test_haelften_grenzen_und_neuer_abgleich(synth_df):
    _, _, df = synth_df
    a = df[df["zeitraum"] == "1991-2006"]
    b = df[df["zeitraum"] == "2007-2022"]
    full = df[df["zeitraum"] == "1991-2022"]
    assert len(a) == len(b) == len(full) == 9
    assert pd.to_datetime(a["ende"]).max() <= pd.Timestamp("2006-12-31")
    assert pd.to_datetime(b["start"]).min() >= pd.Timestamp("2007-01-01")
    assert pd.to_datetime(a["ende"]).max() < pd.to_datetime(b["start"]).min()
    # neuer Abgleich je Haelfte: w der Haelften weicht vom vollen Zeitraum ab
    key = ["f", "vergleich"]
    m = full.set_index(key)["w"].to_frame("w_full").join(a.set_index(key)["w"].to_frame("w_a"))
    assert (abs(m["w_full"] - m["w_a"]) > 1e-6).any()


def test_check_monoton_erkennt_nicht_monoton():
    # Vergleich, der mit w > 0 den Drawdown verkleinert (rf faellt stark, r steigt): MaxDD nicht monoton fallend
    n = 200
    r = np.full(n, 0.001)
    rf = np.r_[np.full(100, -0.01), np.full(100, 0.0)]
    assert p7.check_monoton(r, rf) is False


def test_pruefe_fenster():
    ok = pd.bdate_range("1991-03-01", "2022-12-30")
    p7.pruefe_fenster(ok)
    with pytest.raises(AssertionError):
        p7.pruefe_fenster(pd.bdate_range("2022-12-01", "2023-01-05"))
    with pytest.raises(AssertionError):
        p7.pruefe_fenster(pd.bdate_range("1990-01-01", "1991-06-01"))


def test_lade_reihen_synthetisch(monkeypatch, tmp_path):
    import qlab.data as qd
    import strategies.trend_ma12_us_equity_cash as tm
    idx = pd.bdate_range("1990-06-01", "2023-03-31")
    rng = np.random.default_rng(3)
    korb = pd.DataFrame({"date": idx, "A_base1x": rng.normal(0, 0.01, len(idx)),
                         "B_base1x": rng.normal(0, 0.005, len(idx))})
    csv = tmp_path / "ret.csv"
    korb.to_csv(csv, index=False)
    monkeypatch.setattr(p7, "IN_RET", csv)
    gspc = pd.Series(np.linspace(100, 300, len(idx)), index=idx)
    msci = pd.DataFrame({"Close": np.linspace(50, 90, len(idx) - 1)}, index=idx.delete(10))  # ein Tag fehlt
    ff = pd.DataFrame({"Mkt-RF": rng.normal(0, 0.01, len(idx)), "RF": 0.0001}, index=idx)
    monkeypatch.setattr(tm, "_load_gspc_long", lambda: gspc)
    monkeypatch.setattr(qd, "load_ticker", lambda *a, **k: msci)
    monkeypatch.setattr(qd, "french", lambda *a, **k: ff)
    monkeypatch.setattr(qd, "risk_free_daily", lambda i: pd.Series(0.0001, index=i))
    R, rf = p7.lade_reihen()
    assert list(R.columns) == ["Korb", *p7.BENCH]
    assert R.index[0] > p7.START and R.index[-1] <= p7.END
    assert idx[10] not in R.index  # Schnittmenge
    k = korb.set_index("date")["B_base1x"]
    assert np.allclose(R["Korb"].loc["1995-01-02":"1995-03-01"], k.loc["1995-01-02":"1995-03-01"])
    mkt = ff["Mkt-RF"] + ff["RF"]
    assert np.allclose(R[p7.HAUPT].loc["1995-01-02":"1995-03-01"], mkt.loc["1995-01-02":"1995-03-01"])
    assert rf.index.equals(R.index)
