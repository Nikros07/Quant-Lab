"""Logik-Schalter fuer H-GA4: Standard unveraendert, Abschalten wirkt wie gedacht."""
import pandas as pd
import pytest

from igpaper.engine import Params, run
from test_coin import _long_history


@pytest.fixture(scope="module")
def df():
    return _long_history(days=60, seed=11)


def key(tr):
    return [(t["sig_time"], t["dir"], t["entry"], t["exit"], t["kind"]) for t in tr]


def test_standard_unveraendert(df):
    a, _ = run(df, Params(pv=100.0))
    b, _ = run(df, Params(pv=100.0, use_htf=True, use_dref=True, use_vwap=True, allow_bo=True, allow_pb=True))
    assert key(a) == key(b)


def test_ohne_filter_mehr_signale(df):
    base, _ = run(df, Params(pv=100.0))
    free, _ = run(df, Params(pv=100.0, use_htf=False, use_dref=False, use_vwap=False))
    assert len(free) >= len(base)


def test_nur_ausbruch_und_nur_ruecksetzer(df):
    bo, _ = run(df, Params(pv=100.0, allow_pb=False, use_htf=False))
    pb, _ = run(df, Params(pv=100.0, allow_bo=False, use_htf=False))
    assert all(t["kind"] == "Ausbruch" for t in bo)
    assert all(t["kind"] == "Ruecksetzer" for t in pb)
    both, _ = run(df, Params(pv=100.0, use_htf=False))
    assert len(both) >= max(len(bo), len(pb))


def test_beide_ausloeser_aus_gibt_keinen_trade(df):
    tr, _ = run(df, Params(pv=100.0, allow_bo=False, allow_pb=False))
    assert tr == []
