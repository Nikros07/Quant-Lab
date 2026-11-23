"""Wertet einen MT5-Optimierungsbericht (XML + .forward.xml) nach der Regel H-ID1-OPT aus.

Aufruf: python eval_opt.py <basis-pfad ohne .xml> [risiko_usd=500]
Kandidat = hoechster In-Sample-t-Wert (Spalte Custom/Result). Danach dessen Forward-Werte.
"""
import sys
import math
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {"ss": "urn:schemas-microsoft-com:office:spreadsheet"}


def read_rows(path):
    root = ET.parse(path).getroot()
    rows = []
    for r in root.iterfind(".//ss:Worksheet/ss:Table/ss:Row", NS):
        rows.append([(d.text or "") for d in r.iterfind("ss:Cell/ss:Data", NS)])
    head, body = rows[0], rows[1:]
    out = []
    for b in body:
        rec = {}
        for k, v in zip(head, b):
            try:
                rec[k] = float(v)
            except ValueError:
                rec[k] = v
        out.append(rec)
    return head, out


def spearman(a, b):
    def ranks(x):
        order = sorted(range(len(x)), key=lambda i: x[i])
        r = [0.0] * len(x)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2.0
            i = j + 1
        return r
    ra, rb = ranks(a), ranks(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = math.sqrt(sum((x - ma) ** 2 for x in ra))
    vb = math.sqrt(sum((y - mb) ** 2 for y in rb))
    return cov / (va * vb) if va and vb else float("nan")


PARAMS = ["InpAtrMult", "InpRR", "InpEntry", "InpOrMin", "InpPreset", "InpDayDir",
          "InpMinLeft", "InpMaxHold", "InpBoFresh", "InpPbMin", "InpMaxExt", "InpNbMult",
          "InpHtfLen", "InpFastMin", "InpSlowMin", "InpUseAdx", "InpAdxThr", "InpUseBias",
          "InpVwapMode", "InpStopMode", "InpExitMode", "InpBeAt", "InpMaxSig", "InpUseLunch"]


def describe(rec, head):
    return ", ".join(f"{p[3:]}={rec[p]:g}" if isinstance(rec[p], float) else f"{p[3:]}={rec[p]}"
                     for p in PARAMS if p in head)


def main():
    base = Path(sys.argv[1])
    risk = float(sys.argv[2]) if len(sys.argv) > 2 else 500.0
    head, back = read_rows(base.with_suffix(".xml"))
    fpath = Path(str(base) + ".forward.xml")
    fhead, fwd = read_rows(fpath) if fpath.exists() else ([], [])
    crit = "Custom" if "Custom" in head else "Result"
    if "reg" in sys.argv[3:]:
        # nur das vorab eingetragene Raster: Session US/London, Tagesrichtung laufend/aus
        keep = lambda r: r["InpPreset"] in (0.0, 2.0) and r["InpDayDir"] in (0.0, 3.0)
        print(f"Filter Vorab-Raster: {sum(1 for r in back if keep(r))} von {len(back)}")
        back = [r for r in back if keep(r)]
        fwd = [r for r in fwd if keep(r)]
    print(f"In-Sample-Laeufe: {len(back)}  | Forward-Laeufe: {len(fwd)}")
    back.sort(key=lambda r: r[crit], reverse=True)
    print("\nTop 5 In-Sample (nach t-Wert):")
    for r in back[:5]:
        print(f"  Pass {int(r['Pass'])}: t={r[crit]:.2f} Gewinn={r['Profit']:.0f} Trades={int(r['Trades'])} "
              f"R/Trade={r['Expected Payoff'] / risk:+.3f} PF={r['Profit Factor']:.2f} | {describe(r, head)}")
    pos = sum(1 for r in back if r["Profit"] > 0)
    print(f"\nIn-Sample positiv: {pos}/{len(back)}  | t>2: {sum(1 for r in back if r[crit] > 2)}")
    n_eff = max(len(back), 2)
    print(f"Erwartetes Maximum von {n_eff} Zufalls-t-Werten ~ {math.sqrt(2 * math.log(n_eff)):.2f}")
    if not fwd:
        return
    fmap = {int(r["Pass"]): r for r in fwd}
    cand = back[0]
    f = fmap.get(int(cand["Pass"]))
    print("\n=== Kandidat (bester In-Sample-t-Wert) ===")
    print(f"  {describe(cand, head)}")
    print(f"  In-Sample: t={cand[crit]:.2f}, Gewinn={cand['Profit']:.0f}, Trades={int(cand['Trades'])}, "
          f"R/Trade={cand['Expected Payoff'] / risk:+.3f}")
    if f is None:
        print("  Kandidat wurde von MT5 NICHT vorwaerts getestet -> separat nachtesten")
    else:
        fr = f.get("Forward Result", f.get("Custom", float("nan")))
        print(f"  Forward:   t={fr:.2f}, Gewinn={f['Profit']:.0f}, Trades={int(f['Trades'])}, "
              f"R/Trade={f['Expected Payoff'] / risk:+.3f}, PF={f['Profit Factor']:.2f}")
    # Diagnose ueber alle vorwaerts getesteten Laeufe
    bmap = {int(r["Pass"]): r for r in back}
    pairs = [(bmap[p][crit], fmap[p].get("Forward Result", float("nan")), fmap[p]["Profit"])
             for p in fmap if p in bmap]
    if pairs:
        rho = spearman([a for a, _, _ in pairs], [b for _, b, _ in pairs])
        fpos = sum(1 for _, _, pr in pairs if pr > 0)
        print(f"\nRangkorrelation In-Sample-t vs Forward-t (n={len(pairs)}): {rho:+.2f}")
        print(f"Forward positiv: {fpos}/{len(pairs)}")
        med = sorted(pr for _, _, pr in pairs)[len(pairs) // 2]
        print(f"Median Forward-Gewinn: {med:.0f}")


if __name__ == "__main__":
    main()
