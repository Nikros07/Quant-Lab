"""config.json-Pruefung: die echte Konfiguration ist gueltig, typische Tippfehler werden in Klartext gemeldet."""
from __future__ import annotations

import copy
import json

import pytest

from igpaper import __main__ as cli
from igpaper.configcheck import validate


@pytest.fixture()
def cfg():
    return cli.load_config()


def test_echte_config_ist_gueltig(cfg):
    assert validate(cfg) == []


def _mit(cfg, aendere):
    c = copy.deepcopy(cfg)
    aendere(c)
    return validate(c)


@pytest.mark.parametrize("aendere,teil", [
    (lambda c: c.pop("symbols"), "'symbols' fehlt"),
    (lambda c: c.update(start="2026-12-03T00:00:00"), "Zeitzone"),
    (lambda c: c.update(start="gestern"), "keine gueltige Zeit"),
    (lambda c: c["ftmo"].update(balanse=1), "unbekannte Regel"),
    (lambda c: c["ftmo"].update(entry_windows_berlin=[["15:00", "08:30"]]), "Beginn vor Ende"),
    (lambda c: c["ftmo"].update(entry_windows_berlin=[["8:30", "15:00"]]), "HH:MM"),
    (lambda c: c["symbols"]["XAUUSD"].pop("yahoo"), "'yahoo'"),
    (lambda c: c["symbols"]["XAUUSD"].update(pv=0), "pv"),
    (lambda c: c["symbols"]["EURUSD"].pop("pv"), "'pv'"),
    (lambda c: c["accounts"].append(dict(c["accounts"][0])), "Name doppelt"),
    (lambda c: c["accounts"][0].update(variant="mittel"), "variant muss"),
    (lambda c: c["accounts"][0].update(gruppe="test"), "gruppe muss"),
    (lambda c: c["accounts"][0].update(start="2026-12-22"), "Zeitzone"),
    (lambda c: c["accounts"][0].update(params={"atr_mul": 2}), "unbekannte Stellschraube"),
    (lambda c: c["accounts"][0].update(params={"coin_prob": 1.5}), "coin_prob"),
    (lambda c: c["accounts"][0].update(rules={"dd_proz": 5}), "unbekannte Regel"),
])
def test_fehler_werden_benannt(cfg, aendere, teil):
    probleme = _mit(cfg, aendere)
    assert any(teil in p for p in probleme), probleme


def test_main_bricht_bei_ungueltiger_config_mit_code_4_ab(cfg, tmp_path, capsys):
    cfg["accounts"][0]["variant"] = "mittel"
    p = tmp_path / "config.json"
    p.write_text(json.dumps(cfg), encoding="utf-8")
    rc = cli.main(["--dir", str(tmp_path / "log"), "--config", str(p), "--offline"])
    assert rc == 4
    assert "variant muss" in capsys.readouterr().out
    assert not (tmp_path / "log").exists()           # nichts geschrieben


def test_check_config_meldet_in_ordnung(capsys):
    assert cli.main(["--check-config"]) == 0
    assert "in Ordnung" in capsys.readouterr().out
