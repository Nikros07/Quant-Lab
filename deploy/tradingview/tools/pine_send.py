"""Pine-Compiler-Check ohne TradingView-Konto: baut _send/send.html mit den Pine-Quellen.

Ablauf (Claude Code, eingebauter Browser), siehe tools/README.md:
1. python deploy/tradingview/tools/pine_send.py [datei.pine ...]   (ohne Argumente: alle *.pine in deploy/tradingview)
2. preview_start "pine-send" (Desktop/.claude/launch.json, Port 8767, liefert tools/_send aus)
3. browser_batch mit den beiden Schnipseln aus tools/pine_check.js
Der Compiler ist der TradingView-Endpunkt translate_light (Gast-Modus). Er prueft Syntax und Typen,
nicht das Laufzeitverhalten auf dem Chart. Die Pruefsumme (djb2) zeigt, dass der Text unveraendert ankam.
"""
import json
import pathlib
import sys

TV = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).resolve().parent / "_send" / "send.html"


def djb(s: str) -> int:
    h = 5381
    for ch in s:
        h = ((h * 33) ^ ord(ch)) & 0xFFFFFFFF
    return h


def main(args: list[str]) -> None:
    files = [pathlib.Path(a) for a in args] if args else sorted(TV.glob("*.pine"))
    src = {}
    for f in files:
        p = f if f.is_absolute() else (TV / f if (TV / f).exists() else f.resolve())
        src[p.name] = p.read_text(encoding="utf-8")
    meta = {k: {"len": len(v), "djb": djb(v)} for k, v in src.items()}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text('<!doctype html><meta charset="utf-8"><title>pine send</title><script>const SRC = %s; const META = %s;</script>'
                   % (json.dumps(src), json.dumps(meta)), encoding="utf-8")
    for k, v in meta.items():
        print(f"{k}: {v['len']} Zeichen, djb {v['djb']}")
    print(OUT)


if __name__ == "__main__":
    main(sys.argv[1:])
