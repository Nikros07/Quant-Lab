"""Versuchs-Register und Hypothesenregister: Dateiform und Regel 3 (Hypothese vor Test) als Dauerpruefung."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from qlab import trials

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"


def test_ledger_form_und_werte():
    df = trials.load_trials()
    assert list(df.columns) == trials.COLUMNS
    assert len(df) > 0
    assert not df.duplicated(["hypothesis", "strategy", "variant"]).any(), "doppelte Variante im Register"
    assert np.isfinite(df["sharpe"].astype(float)).all()
    assert (df["n_obs"].astype(int) >= 1).all()
    assert df[["hypothesis", "strategy", "variant"]].apply(lambda c: c.astype(str).str.strip().ne("")).all().all()
    pd.to_datetime(df["recorded_at"], utc=True, format="%Y-%m-%dT%H:%M:%SZ")      # jede Zeit parsebar


def test_backfill_hat_dieselben_spalten_wie_das_ledger():
    bf = pd.read_csv(RES / "trials_backfill.csv")
    assert list(bf.columns) == trials.COLUMNS
    assert not bf.duplicated(["hypothesis", "strategy", "variant"]).any()


def test_manuelle_zaehlung_hat_gueltige_zahlen():
    man = pd.read_csv(RES / "trials_manual.csv")
    assert list(man.columns) == ["hypothesis", "count", "reason", "source"]
    assert (man["count"].astype(int) >= 0).all()


def test_jede_getestete_hypothese_steht_im_hypothesenregister():
    """Regel 3: Hypothese vor Test. Wer im Versuchsregister steht, muss in docs/HYPOTHESEN.md vorkommen (Ausnahme: der Sammellauf run_all)."""
    reg = (ROOT / "docs" / "HYPOTHESEN.md").read_text(encoding="utf-8")
    fehlt = sorted(h for h in trials.load_trials()["hypothesis"].unique() if h != "run_all" and h not in reg)
    assert not fehlt, f"im Versuchsregister, aber nicht in docs/HYPOTHESEN.md: {fehlt}"
