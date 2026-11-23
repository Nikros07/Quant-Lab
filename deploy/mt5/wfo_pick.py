"""Walk-forward: bester In-Sample-Lauf (hoechster t-Wert) eines Fensters -> Eingaben fuer den Vorwaerts-Lauf.

Aufruf: python wfo_pick.py <bericht-basis ohne .xml> <logdatei>
Gibt die Eingaben als key=value (eine Zeile, mit Leerzeichen getrennt) aus.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from eval_opt import read_rows  # noqa: E402

KEYS = ["InpPreset", "InpEntry", "InpOrMin", "InpAtrMult", "InpRR", "InpDayDir"]


def fmt(k, v):
    return f"{k}={v:g}" if k in ("InpAtrMult", "InpRR") else f"{k}={int(v)}"


base, logf = Path(sys.argv[1]), Path(sys.argv[2])
head, rows = read_rows(base.with_suffix(".xml"))
best = max(rows, key=lambda r: r["Custom"])
picks = " ".join(fmt(k, best[k]) for k in KEYS)
with logf.open("a", encoding="utf-8") as f:
    f.write(f"{base.name}\tIS t={best['Custom']:.2f}\tGewinn={best['Profit']:.0f}\tTrades={int(best['Trades'])}"
            f"\tLaeufe={len(rows)}\t{picks}\n")
print(picks)
