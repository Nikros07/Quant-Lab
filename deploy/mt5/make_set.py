"""Schreibt eine MT5-Eingabedatei (.set, UTF-16) fuer IG_v5_Full_EA: alle Standardwerte, dazu feste Eingaben.

Aufruf: python make_set.py <ziel.set> "<Titelzeile>" [key=value ...]
Format wie make_ini.py ([TesterInputs]-Zeilen), damit Tester und Live-Chart dieselben Werte bekommen.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from make_ini import DEFAULTS, line  # noqa: E402


def write_set(path: Path, title: str, extra: list[str]) -> None:
    inputs = dict(DEFAULTS)
    for kv in extra:
        k, v = kv.split("=", 1)
        if k not in inputs:
            raise SystemExit(f"unbekannte Eingabe: {k}")
        inputs[k] = v
    rows = [f"; {title}"] + [line(k, inputs[k]) for k, _ in DEFAULTS]
    path.write_text("\r\n".join(rows) + "\r\n", encoding="utf-16")
    print(path)


if __name__ == "__main__":
    write_set(Path(sys.argv[1]), sys.argv[2], sys.argv[3:])
