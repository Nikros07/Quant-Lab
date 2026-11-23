import math

import pytest

from qlab import trials


def test_empty_or_missing_ledger(tmp_path):
    p = tmp_path / "ledger.csv"
    assert trials.n_trials(p) == 0
    assert math.isnan(trials.sharpe_variance(p))
    df = trials.load_trials(p)
    assert list(df.columns) == trials.COLUMNS
    assert len(df) == 0


def test_count_and_variance(tmp_path):
    p = tmp_path / "ledger.csv"
    assert trials.record_trial("H5", "s", "a", 0.5, 100, "x", path=p)
    assert trials.record_trial("H5", "s", "b", 1.0, 100, "x", path=p)
    assert trials.record_trial("H5", "s", "c", 1.5, 100, "x", path=p)
    assert trials.n_trials(p) == 3
    assert trials.sharpe_variance(p) == pytest.approx(0.25)


def test_duplicate_is_not_written_twice(tmp_path):
    p = tmp_path / "ledger.csv"
    assert trials.record_trial("H5", "s", "a", 0.5, 100, "x", path=p) is True
    assert trials.record_trial("H5", "s", "a", 0.9, 100, "x", path=p) is False
    assert trials.n_trials(p) == 1


def test_count_filtered_by_hypothesis(tmp_path):
    p = tmp_path / "ledger.csv"
    trials.record_trial("H5", "s", "a", 0.5, 100, "x", path=p)
    trials.record_trial("H5", "s", "b", 0.7, 100, "x", path=p)
    trials.record_trial("H6", "s", "a", 0.1, 100, "x", path=p)
    assert trials.n_trials(p, hypothesis="H5") == 2
    assert trials.n_trials(p, hypothesis="H6") == 1
    assert trials.n_trials(p) == 3


def test_invalid_inputs_raise(tmp_path):
    p = tmp_path / "ledger.csv"
    with pytest.raises(ValueError):
        trials.record_trial("", "s", "v", 1.0, 10, "x", path=p)
    with pytest.raises(ValueError):
        trials.record_trial("H", "s", "v", float("nan"), 10, "x", path=p)
    with pytest.raises(ValueError):
        trials.record_trial("H", "s", "v", 1.0, 0, "x", path=p)
    with pytest.raises(ValueError):
        trials.record_trial("H", "s", "a,b", 1.0, 10, "x", path=p)
    with pytest.raises(ValueError):
        trials.record_trial("H", "s", "v", 1.0, 10, 'x"y', path=p)
    with pytest.raises(ValueError):
        trials.record_trial("H", "s", "v", 1.0, 10, "x\ny", path=p)
    assert trials.n_trials(p) == 0


def test_timestamp_is_written_as_given(tmp_path):
    p = tmp_path / "ledger.csv"
    trials.record_trial("H5", "s", "a", 0.5, 100, "x", path=p, now="2026-11-23T10:00:00Z")
    text = p.read_text(encoding="utf-8")
    assert text.splitlines()[0] == ",".join(trials.COLUMNS)
    assert "2026-11-23T10:00:00Z" in text.splitlines()[1]
    df = trials.load_trials(p)
    assert df["sharpe"].iloc[0] == pytest.approx(0.5)
    assert int(df["n_obs"].iloc[0]) == 100
