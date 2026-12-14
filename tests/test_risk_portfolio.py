"""Tests für qlab/risk_portfolio.py (H-RK): nur synthetische Daten, kein Netz."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from qlab import risk_portfolio as rp


def _panel(T=900, N=4, seed=1, start="2000-01-03"):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=T)
    S = pd.DataFrame(rng.normal(0.0003, 0.01, (T, N)), index=idx, columns=[f"m{i}" for i in range(N)])
    M = pd.DataFrame(rng.normal(0.0003, 0.01, (T, N)), index=idx, columns=S.columns)
    rf = pd.Series(0.0, index=idx)
    return S, M, rf


# --- Bausteine --------------------------------------------------------------------------------------------------

def test_kelly_formel_kappung_und_negativ():
    f = rp.fractional_kelly([0.01, -0.01, 0.5, 0.01], [0.04, 0.04, 0.04, 0.0], fraction=0.5, cap=1.0)
    assert f[0] == pytest.approx(0.125)
    assert f[1] == 0.0            # negativer Vorteil -> kein Trade
    assert f[2] == 1.0            # gekappt, kein Hebel
    assert f[3] == 0.0            # Varianz 0 -> nicht definiert -> 0


def test_cvar_handrechnung():
    r = np.array([-0.05, -0.03, 0.0, 0.01, 0.02, 0.01, 0.0, 0.01, 0.02, 0.03] * 2)  # n = 20
    assert rp.historical_cvar(r, 0.80) == pytest.approx(0.04)  # schlechteste 4: -0.05, -0.05, -0.03, -0.03
    assert rp.historical_cvar(r, 0.90) == pytest.approx(0.05)  # schlechteste 2: -0.05, -0.05
    assert np.isnan(rp.historical_cvar([np.nan], 0.95))


def test_cvar_scale():
    assert rp.cvar_scale(0.02, 0.01) == pytest.approx(0.5)
    assert rp.cvar_scale(0.005, 0.01) == 1.0
    assert rp.cvar_scale(-0.001, 0.01) == 1.0
    assert rp.cvar_scale(np.nan, 0.01) == 1.0


def test_aggregate_returns_vom_ende():
    df = pd.DataFrame({"a": np.arange(1.0, 8.0)})  # 1..7
    out = rp.aggregate_returns(df, 3)
    assert out["a"].tolist() == [1.0, 2 + 3 + 4.0, 5 + 6 + 7.0]


def test_cluster_findet_zwei_gruppen_und_limit():
    rng = np.random.default_rng(0)
    f1, f2 = rng.normal(size=500), rng.normal(size=500)
    X = pd.DataFrame({"a": f1 + 0.1 * rng.normal(size=500), "b": f1 + 0.1 * rng.normal(size=500),
                      "c": f1 + 0.1 * rng.normal(size=500), "d": f2 + 0.1 * rng.normal(size=500)})
    lab = rp.correlation_clusters(X, 0.5)
    assert lab[0] == lab[1] == lab[2] != lab[3]
    w = rp.cap_clusters([0.25, 0.25, 0.25, 0.25], lab, 0.35)
    assert w[:3].sum() == pytest.approx(0.35)
    assert w[3] == pytest.approx(0.25)       # Überschuss geht in Cash, nicht umverteilt


def test_dd_exposure_stufen():
    assert rp.dd_exposure([0.0, 0.0999, 0.10, 0.149, 0.15, 0.199, 0.20, 0.6]).tolist() == \
        [1.0, 1.0, 0.75, 0.75, 0.5, 0.5, 0.35, 0.35]


def test_dd_bremse_wirkt_erst_nach_lag():
    r = np.zeros(10)
    r[3] = -0.30
    out, e = rp.apply_dd_layer(r, lag=2, cost_bp=0.0)
    assert e[:5].tolist() == [1.0] * 5          # Verlust an Tag 3, Bremse erst ab Tag 5
    assert e[5] == pytest.approx(0.35)
    assert out[3] == pytest.approx(-0.30)


def test_dd_bremse_pfade_wie_einzeln():
    rng = np.random.default_rng(3)
    R = rng.normal(-0.002, 0.02, (300, 3))
    G = rng.uniform(0.5, 1.0, (300, 3))
    out, _ = rp.apply_dd_layer(R, G, cost_bp=5.0)
    for j in range(3):
        o1, _ = rp.apply_dd_layer(R[:, j], G[:, j], cost_bp=5.0)
        np.testing.assert_allclose(out[:, j], o1)


def test_lag_null_verboten():
    with pytest.raises(ValueError):
        rp.apply_dd_layer(np.zeros(5), lag=0)


# --- Zeitachse --------------------------------------------------------------------------------------------------

def test_ohne_steuerung_gleich_korbmittel():
    S, M, rf = _panel()
    res = rp.run(S, M, rf, rp.RiskConfig(), c=1.0)
    np.testing.assert_allclose(res["ret"].to_numpy(), S.mean(axis=1).to_numpy(), atol=1e-15)
    assert (res["exposure"] == 1.0).all()


def test_konstante_skalierung_wie_scale():
    S, M, rf = _panel()
    res = rp.run(S, M, rf, rp.RiskConfig(), c=0.7)
    np.testing.assert_allclose(res["ret"].to_numpy(), 0.7 * S.mean(axis=1).to_numpy(), atol=1e-15)


@pytest.mark.parametrize("cfg", [rp.RiskConfig(kelly=True), rp.RiskConfig(cvar=True), rp.RiskConfig(cluster=True),
                                 rp.RiskConfig(dd=True),
                                 rp.RiskConfig(kelly=True, cvar=True, cluster=True, dd=True)])
def test_kausal_kein_blick_in_die_zukunft(cfg):
    """Daten nach Tag k ändern nichts an Renditen und Gewichten bis Tag k."""
    S, M, rf = _panel(T=1000, seed=5)
    k = 700
    full = rp.run(S, M, rf, cfg, c=0.8)
    S2, M2 = S.copy(), M.copy()
    S2.iloc[k + 1:] = S2.iloc[k + 1:] * -5.0 + 0.03
    M2.iloc[k + 1:] = M2.iloc[k + 1:] * 3.0
    alt = rp.run(S2, M2, rf, cfg, c=0.8)
    pd.testing.assert_frame_equal(full.iloc[:k + 1], alt.iloc[:k + 1])


def test_kein_hebel_und_ohne_daten_kein_trade():
    S, M, rf = _panel()
    res = rp.run(S, M, rf, rp.RiskConfig(kelly=True, cluster=True), c=50.0)
    assert res["exposure"].max() <= 1.0 + 1e-12
    S_nan = S.copy()
    S_nan.iloc[:] = np.nan
    res0 = rp.run(S_nan, M, rf, rp.RiskConfig(kelly=True, cvar=True, cluster=True, dd=True), c=1.0)
    assert (res0["exposure"] == 0.0).all() and (res0["ret"] == 0.0).all()


def test_kelly_stellt_verlierer_auf_null():
    S, M, rf = _panel(T=800, N=3)
    S["m0"] = -0.002 + 0.001 * np.sin(np.arange(len(S)))   # dauerhaft negativ
    res = rp.run(S, M, rf, rp.RiskConfig(kelly=True), c=1.0)
    prep = rp.prepare(S, M, rf, rp.RiskConfig(kelly=True))
    W = rp.build_weights(S, prep, rp.RiskConfig(kelly=True), 1.0)
    assert W[-1, 0] == 0.0
    assert res["exposure"].iloc[-1] < 1.0


def test_kalibrierung_trifft_ziel():
    S, M, rf = _panel(T=900)
    cfg = rp.RiskConfig(dd=True, cvar=True)
    mask = np.zeros(len(S), bool)
    mask[:600] = True
    c, got = rp.calibrate(S, M, rf, cfg, mask, target=0.7)
    assert got == pytest.approx(0.7, abs=1e-3)
    assert rp.run(S, M, rf, cfg, c)["exposure"].to_numpy()[mask].mean() == pytest.approx(0.7, abs=1e-3)


def test_fehlender_sleeve_wird_auf_vorhandene_verteilt():
    """Feiertag in einem Sleeve: Korbrendite = Mittel der vorhandenen (wie basket()), nicht Summe/n."""
    S, M, rf = _panel(T=300, N=4)
    S.iloc[100, 2] = np.nan
    res = rp.run(S, M, rf, rp.RiskConfig(), c=1.0)
    assert res["ret"].iloc[100] == pytest.approx(S.iloc[100].mean(skipna=True), abs=1e-15)
    res7 = rp.run(S, M, rf, rp.RiskConfig(), c=0.7)
    assert res7["ret"].iloc[100] == pytest.approx(0.7 * S.iloc[100].mean(skipna=True), abs=1e-15)
