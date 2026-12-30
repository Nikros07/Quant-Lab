"""Erzeugt scripts/README.md: eine Zeile je Skript (erste Docstring-Zeile) und prueft, dass die Datei aktuell ist.

Aufruf:  python scripts/make_index.py          # schreibt scripts/README.md neu
         python scripts/make_index.py --check  # Exit 1, wenn die Datei veraltet ist (auch als Test in der CI)
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KOPF = """# Skripte

Automatisch erzeugt von `scripts/make_index.py` (nicht von Hand ändern). Je Skript die erste Zeile seiner Beschreibung.
Läufe, die Hypothesen prüfen (`check_h*.py`), gehören zu einem Eintrag in `docs/HYPOTHESEN.md`; Ergebnisse stehen in `results/`.
Alle Tests auf einmal: `python scripts/test_all.py`.

| Skript | Zweck |
|---|---|
"""


def erste_zeile(pfad: Path) -> str:
    doc = ast.get_docstring(ast.parse(pfad.read_text(encoding="utf-8"))) or "(keine Beschreibung)"
    return doc.strip().splitlines()[0].replace("|", "/")


def inhalt() -> str:
    zeilen = [f"| `{p.name}` | {erste_zeile(p)} |" for p in sorted(HERE.glob("*.py"))]
    return KOPF + "\n".join(zeilen) + "\n"


def main(argv=None) -> int:
    ziel = HERE / "README.md"
    neu = inhalt()
    if argv and "--check" in argv:
        alt = ziel.read_text(encoding="utf-8") if ziel.exists() else ""
        if alt != neu:
            print("scripts/README.md ist veraltet: python scripts/make_index.py")
            return 1
        return 0
    ziel.write_text(neu, encoding="utf-8")
    print(f"{ziel} geschrieben")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
