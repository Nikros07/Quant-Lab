#!/usr/bin/env python3
"""Leichter Struktur-Check für Pine- und MQL5-Dateien (kein Compiler!).

Es gibt keinen Pine- oder MetaEditor-Compiler für Linux-CI. Dieser Check fängt nur grobe Fehler:
  * Klammern ( ) [ ] { } sind ausgewogen (Strings und Kommentare werden ignoriert)
  * Strings sind geschlossen
  * Pine: `//@version=N` (N >= 5) steht vor dem ersten Code und es gibt indicator()/strategy()/library()
  * MQL5-EA: OnInit/OnTick vorhanden (Indikatoren: OnCalculate); Skripte (OnStart) sind erlaubt
Er ersetzt NICHT den echten Compiler-Lauf in TradingView bzw. MetaEditor.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PAIRS = {")": "(", "]": "[", "}": "{"}


def strip_code(src: str, kind: str) -> tuple[str, list[str]]:
    """Entfernt Kommentare und String-Inhalte. Gibt (bereinigter Text, Fehler) zurück."""
    out, errs = [], []
    i, n, line = 0, len(src), 1
    while i < n:
        c = src[i]
        two = src[i:i + 2]
        if two == "//":
            while i < n and src[i] != "\n":
                i += 1
        elif two == "/*" and kind == "mql5":
            end = src.find("*/", i + 2)
            if end < 0:
                errs.append(f"Zeile {line}: Blockkommentar nicht geschlossen")
                break
            line += src.count("\n", i, end)
            out.append("\n" * src.count("\n", i, end))
            i = end + 2
        elif c in "\"'":
            q, start, j = c, line, i + 1
            while j < n and src[j] != q:
                if src[j] == "\\":
                    j += 1
                if j < n and src[j] == "\n":
                    break
                j += 1
            if j >= n or src[j] != q:
                if not (kind == "mql5" and q == "'"):  # MQL5: 'a' / D'2020.01.01' sind selten, aber erlaubt
                    errs.append(f"Zeile {start}: String nicht geschlossen")
                out.append(c)
                i += 1
            else:
                out.append(q + q)
                i = j + 1
        else:
            if c == "\n":
                line += 1
            out.append(c)
            i += 1
    return "".join(out), errs


def check_brackets(clean: str) -> list[str]:
    errs, stack = [], []
    line = 1
    for c in clean:
        if c == "\n":
            line += 1
        elif c in "([{":
            stack.append((c, line))
        elif c in PAIRS:
            if not stack:
                errs.append(f"Zeile {line}: '{c}' ohne öffnende Klammer")
            elif stack[-1][0] != PAIRS[c]:
                errs.append(f"Zeile {line}: '{c}' passt nicht zu '{stack[-1][0]}' aus Zeile {stack[-1][1]}")
                stack.pop()
            else:
                stack.pop()
    errs += [f"Zeile {ln}: '{c}' nie geschlossen" for c, ln in stack]
    return errs


def check_file(path: Path) -> list[str]:
    kind = "pine" if path.suffix == ".pine" else "mql5"
    src = path.read_text(encoding="utf-8-sig", errors="replace")
    clean, errs = strip_code(src, kind)
    errs += check_brackets(clean)
    if kind == "pine":
        # Die Versionszeile darf nach Kommentarzeilen stehen, aber vor dem ersten Code.
        ver = None
        for l in src.splitlines():
            t = l.strip()
            if not t:
                continue
            m = re.match(r"//\s*@version\s*=\s*(\d+)", t)
            if m:
                ver = int(m.group(1))
                break
            if not t.startswith("//"):
                break
        if ver is None or ver < 5:
            errs.append("`//@version=5` (oder höher) fehlt vor dem ersten Code")
        if not re.search(r"^\s*(indicator|strategy|library)\s*\(", clean, re.M):
            errs.append("kein indicator()/strategy()/library()-Aufruf")
    else:
        has = lambda name: re.search(rf"\b{name}\s*\(", clean)  # noqa: E731
        if not (has("OnInit") or has("OnStart") or has("OnCalculate") or has("OnTick")):
            errs.append("kein OnInit/OnTick/OnCalculate/OnStart gefunden")
    return errs


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(".")
    files = sorted(list((root / "deploy").rglob("*.pine")) + list((root / "deploy").rglob("*.mq5")))
    bad = 0
    for f in files:
        errs = check_file(f)
        rel = f.relative_to(root)
        if errs:
            bad += 1
            for e in errs:
                print(f"::error file={rel}::{e}")
        else:
            print(f"ok  {rel}")
    print(f"{len(files)} Dateien geprüft, {bad} mit Fehlern")
    return 1 if bad or not files else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
