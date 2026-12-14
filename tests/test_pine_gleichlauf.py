"""Gleichlauf- und Text-Checks fuer den Intraday Guide v5.2 (Pine, ohne Compiler).

R3-10: Was Lite und Full teilen (Markt-Erkennung, Geldwert, Groesse, Alarmtext), steht in
`// ==== GEMEINSAM: ... ====`-Bloecken und muss in beiden Dateien Zeichen fuer Zeichen gleich sein.
Dazu Befunde aus dem Chart-Check 2026-11-30, die sich am Quelltext pruefen lassen.
"""
import re
from pathlib import Path

import pytest

TV = Path(__file__).resolve().parents[1] / "deploy" / "tradingview"
FULL = (TV / "Intraday_Guide_v5_Full.pine").read_text(encoding="utf-8")
LITE = (TV / "Intraday_Guide_v5_Lite.pine").read_text(encoding="utf-8")
BLOCK = re.compile(r"// ==== GEMEINSAM: (.+?) ====\n(.*?)// ==== ENDE GEMEINSAM ====", re.S)


def _blocks(src: str) -> dict[str, str]:
    return dict(BLOCK.findall(src))


def test_shared_blocks_identical():
    full, lite = _blocks(FULL), _blocks(LITE)
    assert set(full) == set(lite) and len(full) >= 4
    for name in full:
        assert full[name] == lite[name], f"GEMEINSAM-Block '{name}' weicht zwischen Lite und Full ab"


def test_size_text_has_unit():
    """Chart-Check 2026-11-30: hinter der Positionsgroesse fehlte die Einheit."""
    shared = _blocks(FULL)["Groesse (f_sizeInfo)"]
    assert '" Lot"' in shared and '" Kontrakte"' in shared
    assert re.search(r"f_qTxt\(float q, string why\) =>\n\s+q > 0 and why == \"ok\" \? fmtQU\(q\)", shared)
    # Status und Trade-Zeile in Full nutzen ebenfalls die Einheit
    assert 'q > 0 ? " | " + fmtQU(q)' in FULL
    assert "fmtQU(trd.qty)" in FULL


@pytest.mark.parametrize("src", [FULL, LITE], ids=["full", "lite"])
def test_no_lower_tf_requests_on_forbidden_timeframe(src):
    """Auf 4 h usw. keine 5-min-Abfrage mehr (Zeitlimit in TradingView Gratis statt ROT)."""
    assert re.search(r"tfAllow\s+= chartOk and timeframe\.isminutes and timeframe\.multiplier <= 60", src)
    assert 'coreTf   = not tfAllow or chartMin <= 5 ? timeframe.period : "5"' in src
    # Keine request.security mit festem "5" oder "15" mehr: alles ueber die abgesicherten Variablen
    assert not re.search(r'request\.security\(syminfo\.tickerid, "(5|15)"', src)


def test_full_status_not_on_table_by_default():
    assert re.search(r'stAtPx\s+= input\.bool\(false,', FULL)
    assert "position.bottom_center" in FULL and "position.top_center" in FULL


def test_full_table_rows_fit_gap():
    """Leerzeilen (max 6) + bisher hoechstens 32 Zeilen muessen in die Tabelle passen."""
    m = re.search(r"var table tb = table\.new\(tPos, 2, (\d+),", FULL)
    gap = re.search(r'tblGap\s+= input\.int\(\d+, "[^"]+", minval = 0, maxval = (\d+)', FULL)
    assert m and gap and int(m.group(1)) >= 32 + int(gap.group(1))
    assert f"table.clear(tb, 0, 0, 1, {int(m.group(1)) - 1})" in FULL


def test_full_caps_lower_tf_history():
    """Nachtest 2026-11-30: Full auf Gold 1 h am Zeitlimit -> Abfragen auf 5/15 min begrenzen."""
    assert FULL.count("calc_bars_count = coreCap") == 3
    assert re.search(r'coreCap = input\.int\(8000,', FULL)


def test_full_red_text_names_timeframe_before_daily_check():
    i_tf = FULL.index('not tfOk ? "ROT - Zeiteinheit')
    i_day = FULL.index('not dailyOk ? "ROT - Tagescheck fehlt')
    assert i_tf < i_day
