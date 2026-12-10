import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import auswertung_h_id5 as ev  # noqa: E402


def _rows(konto, rs, start="2026-12-11 09:00"):
    t0 = pd.Timestamp(start, tz="UTC")
    out = []
    for i, r in enumerate(rs):
        out.append({"konto": konto, "entscheidung": "FOLGEN", "status": "geschlossen",
                    "einstieg_zeit": str(t0 + pd.Timedelta(days=i // 2, hours=i % 2)), "pnl_netto": r * ev.RISK_USD})
    return out


def test_too_few_trades_gives_no_verdict():
    df = pd.DataFrame(_rows("Cloud-Full-B", [1.0] * 10) + _rows("Cloud-Full", [0.0] * 10))
    r = ev.evaluate(df)
    assert r["urteil"].startswith("noch keine Aussage") and r["n_b"] == 10


def test_clear_win_passes_and_equal_lines_fail():
    rng = np.random.default_rng(0)
    base = rng.normal(0.0, 0.5, 80)
    good = pd.DataFrame(_rows("Cloud-Full-B", base + 0.5) + _rows("Cloud-Full", base))
    assert ev.evaluate(good)["urteil"] == "bestanden"
    same = pd.DataFrame(_rows("Cloud-Full-B", base) + _rows("Cloud-Full", base))
    assert ev.evaluate(same)["urteil"] == "verworfen"


def test_negative_half_fails_criterion_c():
    rng = np.random.default_rng(1)
    base = rng.normal(0, 0.3, 80)
    b = base + 0.6
    b[:40] -= 1.5                        # erste Haelfte negativ
    r = ev.evaluate(pd.DataFrame(_rows("Cloud-Full-B", b) + _rows("Cloud-Full", base)))
    assert r["c"] is False and r["urteil"] == "verworfen"


def test_open_and_skipped_trades_ignored():
    rows = _rows("Cloud-Full-B", [2.0] * 5)
    rows[0]["status"] = "offen"
    rows[1]["entscheidung"] = "UEBERSPRUNGEN"
    r = ev.evaluate(pd.DataFrame(rows))
    assert r["n_b"] == 3
