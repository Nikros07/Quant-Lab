"""Konsistenz-Pruefungen fuer Workflows, Test-Skript und Doku (keine Rechnung, nur Dateien lesen)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


def _text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_workflows_haben_name_on_und_jobs():
    wf = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
    assert wf, "keine Workflows gefunden"
    for f in wf:
        t = f.read_text(encoding="utf-8")
        assert "\t" not in t, f"{f.name}: Tabulator in YAML"
        assert re.search(r"^name: ", t, re.M), f.name
        assert re.search(r"^on:", t, re.M), f.name
        assert re.search(r"^jobs:", t, re.M), f.name
        assert re.search(r"timeout-minutes:", t), f"{f.name}: kein Job-Timeout"


def test_netz_tests_haben_einen_eigenen_workflow():
    """CI laeuft mit "not network"; ohne den woechentlichen Datenquellen-Check wuerde ein Quellenbruch unbemerkt bleiben."""
    t = _text(".github/workflows/datenquellen.yml")
    assert "-m network" in t and "workflow_dispatch" in t


def test_papier_ig_zeitplan_passt_zur_kette():
    """Die Ketten-Wartezeit im Job 'weiter' muss dieselben Minuten benutzen wie der Zeitplan (sonst faellt ein Termin aus)."""
    t = _text(".github/workflows/papier-ig.yml")
    crons = re.findall(r'^\s*- cron: "([^"]+)"', t, re.M)
    assert crons, "kein Zeitplan"
    plan_minuten = {int(m) for c in crons for m in c.split()[0].split(",")}
    kette = re.search(r"in \(\(([\d, ]+)\) if in_hours else \((\d+),\)\)", t)
    assert kette, "Minutenliste der Kette nicht gefunden"
    kette_minuten = {int(x) for x in kette.group(1).split(",")} | {int(kette.group(2))}
    assert plan_minuten == kette_minuten, (plan_minuten, kette_minuten)


def test_ci_fuehrt_alle_paket_tests_aus():
    ci = _text(".github/workflows/ci.yml")
    for paket in ("papier-ig", "papier-korb"):
        assert paket in ci, f"CI testet {paket} nicht"
        assert (ROOT / "deploy" / paket / "tests").is_dir()
    assert "alpaca-bot" in ci


def test_test_all_kennt_nur_vorhandene_ordner():
    import test_all
    names = [s[0] for s in test_all.SUITEN]
    assert len(names) == len(set(names))
    for name, ordner, args in test_all.SUITEN:
        assert (ROOT / ordner).is_dir(), name
        for a in args:
            assert (ROOT / ordner / a).exists(), (name, a)


def test_test_all_netz_filter_nur_im_hauptordner():
    import test_all
    assert "not network" in test_all.befehl(["tests"], False, ".")
    assert "not network" not in test_all.befehl(["tests"], True, ".")
    assert "not network" not in test_all.befehl(["tests"], False, "deploy/papier-ig")


def test_relative_doku_links_zeigen_auf_vorhandene_dateien():
    """Markdown-Links [text](pfad) in README, CLAUDE.md und docs/*.md (ohne Web-Links und Anker)."""
    dateien = [ROOT / "README.md", ROOT / "CLAUDE.md", *sorted((ROOT / "docs").glob("*.md"))]
    kaputt = []
    for f in dateien:
        for ziel in re.findall(r"\]\(([^)\s]+)\)", f.read_text(encoding="utf-8")):
            if re.match(r"^(https?:|mailto:|#)", ziel):
                continue
            pfad = ziel.split("#")[0]
            if pfad and not (f.parent / pfad).exists():
                kaputt.append(f"{f.relative_to(ROOT)} -> {ziel}")
    assert not kaputt, "kaputte Links:\n" + "\n".join(kaputt)


def test_docs_index_nennt_jede_doku_datei():
    index = _text("docs/README.md")
    fehlt = [f.name for f in sorted((ROOT / "docs").glob("*.md")) if f.name != "README.md" and f"]({f.name})" not in index]
    assert not fehlt, f"nicht in docs/README.md aufgefuehrt: {fehlt}"


def test_workflows_doku_nennt_jeden_workflow():
    doc = _text("docs/WORKFLOWS.md")
    fehlt = [f.name for f in sorted((ROOT / ".github" / "workflows").glob("*.yml")) if f"`{f.name}`" not in doc]
    assert not fehlt, f"nicht in docs/WORKFLOWS.md beschrieben: {fehlt}"


def test_alle_py_dateien_kompilieren_ohne_warnung():
    """Syntaxfehler und kuenftig fehlerhafte Escape-Folgen (SyntaxWarning) fallen sofort auf, auch in Skripten ohne eigenen Test."""
    import warnings
    skip = {".git", ".venv", "__pycache__", "data_cache", ".ruff_cache", ".pytest_cache"}
    probleme = []
    for f in sorted(ROOT.rglob("*.py")):
        if skip & set(f.relative_to(ROOT).parts):
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            try:
                compile(f.read_text(encoding="utf-8"), str(f), "exec")
            except (SyntaxError, UnicodeDecodeError, ValueError) as e:  # SyntaxWarning wird hier zum Fehler
                probleme.append(f"{f.relative_to(ROOT)}: {e}")
    assert not probleme, "\n".join(probleme)


def test_skript_index_ist_aktuell():
    import make_index
    assert make_index.main(["--check"]) == 0, "python scripts/make_index.py ausfuehren und scripts/README.md committen"
    assert "(keine Beschreibung)" not in (ROOT / "scripts" / "README.md").read_text(encoding="utf-8"), "Skript ohne Docstring"


def test_workflows_sind_gueltiges_yaml_mit_timeout_je_job():
    yaml = __import__("pytest").importorskip("yaml")      # steht in requirements-dev.txt
    dateien = sorted((ROOT / ".github" / "workflows").glob("*.yml")) + [ROOT / ".github" / "dependabot.yml"]
    for f in dateien:
        d = yaml.safe_load(f.read_text(encoding="utf-8"))
        assert isinstance(d, dict), f.name
        for name, job in (d.get("jobs") or {}).items():
            assert "timeout-minutes" in job, f"{f.name}: Job {name} ohne timeout-minutes"
            assert job.get("steps"), f"{f.name}: Job {name} ohne Schritte"
