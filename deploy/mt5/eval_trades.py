"""Kennzahlen aus Trade-CSVs des EA (InpDumpTag) in Terminal\\Common\\Files.

Aufruf: python eval_trades.py <tag> [<tag> ...]      einzelne Laeufe
        python eval_trades.py --join <name> <tag> ... mehrere Laeufe aneinanderhaengen (Walk-forward)
"""
import csv
import math
import sys
from pathlib import Path

COMMON = Path(r"C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\Common\Files")


def load(tag):
    p = COMMON / f"QL_{tag}.csv"
    if not p.exists():
        return None
    with p.open(encoding="ascii", errors="replace") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    return [(r["time"], float(r["R"]), float(r["net"])) for r in rows]


def stats(tr):
    n = len(tr)
    if n < 2:
        return dict(n=n, mean=float("nan"), t=float("nan"), win=float("nan"), net=sum(x[2] for x in tr), dd=0.0)
    r = [x[1] for x in tr]
    m = sum(r) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in r) / (n - 1))
    eq = peak = dd = 0.0
    for x in r:
        eq += x
        peak = max(peak, eq)
        dd = min(dd, eq - peak)
    return dict(n=n, mean=m, t=m / sd * math.sqrt(n) if sd > 0 else float("nan"),
                win=sum(1 for x in r if x > 0) / n, net=sum(x[2] for x in tr), dd=dd)


def show(name, tr):
    s = stats(tr)
    print(f"{name}: n={s['n']}  R/Trade={s['mean']:+.3f}  t={s['t']:+.2f}  Trefferquote={s['win']:.0%}  "
          f"Netto={s['net']:+.0f} USD  MaxDD={s['dd']:.1f} R")
    years = sorted({x[0][:4] for x in tr})
    if len(years) > 1:
        parts = []
        for y in years:
            ys = stats([x for x in tr if x[0].startswith(y)])
            parts.append(f"{y}: {ys['mean']:+.2f}R/{ys['n']}")
        print("   je Jahr: " + " | ".join(parts))
        half = len(tr) // 2
        a, b = stats(tr[:half]), stats(tr[half:])
        print(f"   1. Haelfte {a['mean']:+.3f} R (t {a['t']:+.2f}) | 2. Haelfte {b['mean']:+.3f} R (t {b['t']:+.2f})")
    return s


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--join":
        name, tags = args[1], args[2:]
        allt, missing = [], []
        for t in tags:
            d = load(t)
            if d is None:
                missing.append(t)
            else:
                allt += d
        if missing:
            print("fehlend:", ", ".join(missing))
        show(name, sorted(allt))
    else:
        for t in args:
            d = load(t)
            print(f"{t}: CSV fehlt") if d is None else show(t, d)
