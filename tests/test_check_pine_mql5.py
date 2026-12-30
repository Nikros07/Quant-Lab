"""Der Struktur-Check fuer Pine/MQL5 (.github/scripts/check_pine_mql5.py) selbst: erkennt er die Fehler, die er erkennen soll?"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_pine_mql5", ROOT / ".github" / "scripts" / "check_pine_mql5.py")
chk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chk)

PINE_OK = '//@version=6\nindicator("x")\nplot(close)\n'


def _datei(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


def test_gueltiges_pine_hat_keine_fehler(tmp_path):
    assert chk.check_file(_datei(tmp_path, "a.pine", PINE_OK)) == []


def test_kommentare_vor_der_versionszeile_sind_erlaubt(tmp_path):
    assert chk.check_file(_datei(tmp_path, "a.pine", "// Kopf\n\n//@version=5\nstrategy(\"s\")\n")) == []


@pytest.mark.parametrize("text,teil", [
    ('//@version=6\nindicator("x"\nplot(close)\n', "nie geschlossen"),
    ('//@version=6\nindicator("x"))\n', "ohne öffnende"),
    ('//@version=6\nindicator("x"]\n', "passt nicht"),
    ('//@version=6\nindicator("x)\n', "String nicht geschlossen"),
    ('indicator("x")\n', "version"),
    ('//@version=4\nindicator("x")\n', "version"),
    ('//@version=6\nplot(close)\n', "indicator()"),
])
def test_pine_fehler_werden_erkannt(tmp_path, text, teil):
    fehler = chk.check_file(_datei(tmp_path, "a.pine", text))
    assert any(teil in f for f in fehler), fehler


def test_klammern_in_strings_und_kommentaren_zaehlen_nicht(tmp_path):
    text = '//@version=6\nindicator("a ( b")  // ] kommentar {\nplot(close)\n'
    assert chk.check_file(_datei(tmp_path, "a.pine", text)) == []


def test_mql5_braucht_einstiegsfunktion(tmp_path):
    assert chk.check_file(_datei(tmp_path, "a.mq5", "int OnInit(){return 0;}\nvoid OnTick(){}\n")) == []
    assert chk.check_file(_datei(tmp_path, "b.mq5", "void OnStart(){}\n")) == []
    assert any("OnInit" in f for f in chk.check_file(_datei(tmp_path, "c.mq5", "int x = 1;\n")))


def test_mql5_blockkommentar_offen_wird_gemeldet(tmp_path):
    fehler = chk.check_file(_datei(tmp_path, "a.mq5", "/* offen\nint OnInit(){return 0;}\n"))
    assert any("Blockkommentar" in f for f in fehler)


def test_main_exit_code_und_leeres_repo(tmp_path, capsys):
    (tmp_path / "deploy").mkdir()
    assert chk.main(["x", str(tmp_path)]) == 1                  # keine Dateien gefunden ist ein Fehler
    _datei(tmp_path / "deploy", "ok.pine", PINE_OK)
    assert chk.main(["x", str(tmp_path)]) == 0
    _datei(tmp_path / "deploy", "kaputt.pine", "indicator(\n")
    assert chk.main(["x", str(tmp_path)]) == 1
    assert "::error file=deploy/kaputt.pine" in capsys.readouterr().out


def test_alle_echten_dateien_im_repo_bestehen():
    assert chk.main(["x", str(ROOT)]) == 0
