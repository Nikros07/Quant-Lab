import numpy as np
import pandas as pd
import pytest

from qlab import igbt


def test_server_offset_winter_sommer_und_umstellungstage():
    assert igbt.server_offset_hours(pd.Timestamp("2024-01-15")) == 2
    assert igbt.server_offset_hours(pd.Timestamp("2024-07-15")) == 3
    # US-Sommerzeit 2024: 10. März bis 3. November
    assert igbt.server_offset_hours(pd.Timestamp("2024-03-09")) == 2
    assert igbt.server_offset_hours(pd.Timestamp("2024-03-10")) == 3
    assert igbt.server_offset_hours(pd.Timestamp("2024-11-02")) == 3
    assert igbt.server_offset_hours(pd.Timestamp("2024-11-03")) == 2


def test_server_epoch_to_utc():
    w = int(pd.Timestamp("2024-01-15 10:00").timestamp())   # Server-Wanduhr 10:00 im Winter = 08:00 UTC
    s = int(pd.Timestamp("2024-07-15 10:00").timestamp())   # im Sommer = 07:00 UTC
    idx = igbt.server_epoch_to_utc(np.array([w, s]))
    assert idx[0] == pd.Timestamp("2024-01-15 08:00", tz="UTC") and idx[1] == pd.Timestamp("2024-07-15 07:00", tz="UTC")


def test_net_r_wie_im_papierkonto():
    tr = pd.DataFrame({"dir": [1, -1], "entry": [100.0, 100.0], "exit": [90.0, 120.0], "dist": [10.0, 10.0], "pv": [1.0, 1.0],
                       "spread": [1.0, 1.0]})
    r = igbt.net_r(tr)
    assert r.iloc[0] == pytest.approx(-1.0)                         # Stop-Verlust inkl. Spread und Gebühr = Risiko
    lots = 50 / (11 + 5)
    assert r.iloc[1] == pytest.approx(lots * ((-20 - 1) - 5) / 50)  # Short, Kurs läuft gegen uns


def test_bootstrap_p_ist_klein_bei_klarem_vorteil_und_gross_bei_rauschen():
    rng = np.random.default_rng(0)
    t = pd.Series(pd.date_range("2020-01-01", periods=600, freq="1D", tz="UTC"))
    good = pd.Series(rng.normal(0.4, 1.0, 600))
    noise = pd.Series(rng.normal(0.0, 1.0, 600))
    assert igbt.week_bootstrap_p(good, t) < 0.01
    assert igbt.week_bootstrap_p(noise, t) > 0.1


def test_verdict_kriterien():
    base = {"n": 500, "mean": 0.12, "sd": 1.0, "hit": 0.4, "mean_2x": 0.05, "p": 0.001,
            "years": {y: 0.1 for y in range(2019, 2025)}, "half1": 0.1, "half2": 0.1}
    coins = list(np.linspace(-0.3, -0.1, 100))
    assert igbt.verdict(base, coins)["label"] == "VORTEIL (Backtest)"
    assert igbt.verdict({**base, "p": 0.2}, coins)["label"] == "beobachten"
    assert igbt.verdict({**base, "mean": 0.05}, coins)["label"] == "kein Vorteil belegt"
    assert igbt.verdict({**base, "n": 100}, coins)["label"] == "kein Vorteil belegt"
    assert igbt.verdict({**base, "half2": -0.01}, coins)["label"] == "beobachten"
    assert not igbt.verdict(base, [0.5] * 100)["ok"]            # Münzwurf besser
