"""Alle Test-Suiten wie in der CI nacheinander laufen lassen (eine Zusammenfassung, ein Rueckgabewert).

Aufruf:  python scripts/test_all.py            # alle vier Suiten
         python scripts/test_all.py --nur korb  # nur Suiten, deren Name "korb" enthaelt
         python scripts/test_all.py --netz      # auch die Tests mit Netzzugriff (Marker "network")

Gerechnet wird nichts Neues: das Skript ruft nur pytest je Ordner auf (gleiche Aufrufe wie .github/workflows/ci.yml).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (Name, Ordner relativ zum Repo, zusaetzliche pytest-Argumente ohne Netz-Filter)
SUITEN = [
    ("pruefstand", ".", ["tests"]),
    ("alpaca-bot", "deploy/alpaca-bot", ["tests"]),
    ("papier-ig", "deploy/papier-ig", ["tests"]),
    ("papier-korb", "deploy/papier-korb", ["tests"]),
]


def befehl(args: list[str], netz: bool, ordner: str) -> list[str]:
    cmd = [sys.executable, "-m", "pytest", *args, "-q", "-p", "no:cacheprovider"]
    if ordner == "." and not netz:
        cmd += ["-m", "not network"]   # nur der Hauptordner kennt den Marker
    return cmd


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--nur", help="nur Suiten, deren Name diesen Text enthaelt")
    ap.add_argument("--netz", action="store_true", help="auch Tests mit Netzzugriff laufen lassen")
    a = ap.parse_args(argv)

    auswahl = [s for s in SUITEN if not a.nur or a.nur in s[0]]
    if not auswahl:
        print(f"Keine Suite passt zu '{a.nur}'. Vorhanden: {', '.join(s[0] for s in SUITEN)}")
        return 2
    ergebnis = []
    for name, ordner, args in auswahl:
        print(f"\n=== {name} ({ordner}) ===", flush=True)
        t0 = time.time()
        rc = subprocess.run(befehl(args, a.netz, ordner), cwd=ROOT / ordner).returncode
        ergebnis.append((name, rc, time.time() - t0))
    print("\n=== Zusammenfassung ===")
    for name, rc, sek in ergebnis:
        print(f"{'OK    ' if rc == 0 else 'FEHLER'} {name:12s} {sek:6.1f} s")
    return 0 if all(rc == 0 for _, rc, _ in ergebnis) else 1


if __name__ == "__main__":
    sys.exit(main())
