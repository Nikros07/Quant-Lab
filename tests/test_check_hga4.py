import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("check_hga4", Path(__file__).resolve().parent.parent / "scripts" / "check_hga4.py")
m = importlib.util.module_from_spec(spec)
sys.modules["check_hga4"] = m
spec.loader.exec_module(m)


def test_gross_r_is_move_over_stop():
    tr = pd.DataFrame({"entry": [100.0, 100.0], "exit": [102.0, 99.0], "dir": [1, 1], "dist": [1.0, 2.0]})
    assert np.allclose(m.gross_r(tr), [2.0, -0.5])
    tr["dir"] = [-1, -1]
    assert np.allclose(m.gross_r(tr), [-2.0, 0.5])


def test_pct_above_ignores_nan():
    assert m.pct_above(1.0, [0.0, 2.0, float("nan"), 0.5]) == 2 / 3 * 100


def test_holdout_flag_requires_smoke(tmp_path):
    sys.argv = ["x", "--data", str(tmp_path), "--ga3-cache", str(tmp_path), "--folds-json", "[]", "--out", str(tmp_path / "o")]
    assert m.main() == 2
