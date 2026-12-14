import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_h22_dd20 as h


def _ret(n=400, seed=1):
    rng = np.random.default_rng(seed)
    return pd.Series(rng.normal(0.0004, 0.01, n), index=pd.bdate_range("2000-01-03", periods=n))


def test_vol_gewicht_ohne_hebel_und_kausal():
    r = _ret()
    w = h.vol_gewicht(r, 0.05)
    assert w.max() <= 1.0 and w.min() > 0
    r2 = r.copy()
    r2.iloc[300:] = 0.05  # Zukunft aendern darf fruehere Gewichte nicht aendern
    assert np.allclose(h.vol_gewicht(r2, 0.05).iloc[:301], w.iloc[:301])


def test_konstantes_gewicht_skaliert_ohne_kosten():
    r = _ret()
    out = h.mit_gewicht(r, pd.Series(0.6, index=r.index))
    assert np.allclose(out, 0.6 * r)


def test_kosten_bei_gewichtswechsel():
    r = pd.Series([0.0, 0.0, 0.0], index=pd.bdate_range("2000-01-03", periods=3))
    w = pd.Series([1.0, 0.5, 0.5], index=r.index)
    out = h.mit_gewicht(r, w)
    assert out.iloc[1] == pytest.approx(-0.5 * 5 / 1e4)
    assert out.iloc[0] == 0 and out.iloc[2] == 0


def test_holdout_gesperrt(tmp_path):
    p = tmp_path / "x.csv"
    pd.DataFrame({"date": ["2023-01-02"], "base1x": [0.0]}).to_csv(p, index=False)
    with pytest.raises(SystemExit):
        h.lade(p)


def test_bootstrap_skalierung_senkt_schaden():
    r = _ret(1000)
    R = np.column_stack([r.to_numpy(), 0.5 * r.to_numpy()])
    m = h.bootstrap(R, 21, 500, n_pfade=200)
    assert (m[:, 1] >= m[:, 0] - 1e-12).all()  # MaxDD negativ: kleinerer Schaden = groesserer Wert
