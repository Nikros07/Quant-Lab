"""Wertet mehrere MT5-Testlaeufe nacheinander aus (Optimierung und Handelsliste); Pfade gelten fuer Evelins Rechner."""
import csv
import subprocess
import sys
from pathlib import Path

H = Path(__file__).parent
sys.path.insert(0, str(H))
from eval_opt import read_rows  # noqa: E402
from eval_trades import load, show  # noqa: E402

D = r"C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\E2545764F63985F1684C30ACC04A8B31\QL_"
C = Path(r"C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\Common\Files")

print("== c. Rollende Forward-Optimierung")
for tag, n in (("eu", 14), ("jpy", 14), ("xau", 6)):
    tr, miss = [], []
    for k in range(n):
        d = load(f"wfo_{tag}_{k}")
        if d is None:
            miss.append(k)
        else:
            tr += d
    if miss:
        print(f"  {tag}: fehlende Fenster {miss}")
    show(f"WFO {tag}", sorted(tr))

print("\n== e. Plateau (Nachbarschaft um den Kandidaten)")
try:
    _, b = read_rows(D + "nb_eu.xml")
    _, f = read_rows(D + "nb_eu.forward.xml")
    pos_is = sum(1 for r in b if r["Profit"] > 0)
    fr = sorted(r["Expected Payoff"] / 500 for r in f)
    print(f"  In-Sample positiv {pos_is}/{len(b)} | Forward getestet {len(f)}, positiv "
          f"{sum(1 for x in fr if x > 0)}/{len(f)}, Median {fr[len(fr) // 2]:+.3f} R")
except Exception as e:  # noqa: BLE001
    print("  fehlt:", e)

print("\n== f. Genetisch USDJPY")
subprocess.run([sys.executable, str(H / "eval_opt.py"), D + "opt2_jpy", "500"])

print("\n== g. Prop-Simulation (Math calculations): bestanden % | gescheitert % | Zeit um % | Tage")
rows = []
for p in sorted(C.glob("QL_mc_*.csv")):
    with p.open(encoding="ascii", errors="replace") as fh:
        for r in csv.reader(fh, delimiter=";"):
            rows.append(r)
for src in sorted({r[0] for r in rows}):
    print(f"  Quelle {src} (Schnitt {float([r for r in rows if r[0] == src][0][7]):+.3f} R):")
    for r in sorted((r for r in rows if r[0] == src), key=lambda r: (r[2], float(r[1]))):
        print(f"    Risiko {r[1]}% {'Vorteil=0' if r[2] == '1' else 'echt     '}: bestanden {r[3]}% | "
              f"gescheitert {r[4]}% | Zeit um {r[5]}% | {r[6]} Tage")
