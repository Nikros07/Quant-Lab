"""Auswertung H-ID3 (IG v6). Regeln stehen in docs/HYPOTHESEN.md, Block H-ID3.

  python eval_v6.py is     In-Sample-Tabelle, schreibt v6_combo.txt (Kombination oder "none")
  python eval_v6.py pick   In-Sample-Tabelle inkl. combo, schreibt v6_pick.txt (Kandidat)
  python eval_v6.py oos    Out-of-Sample: Basis, Kandidat, Muenzwurf, Annahmeregeln
"""
import csv
import math
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

T = Path(__file__).parent
COMMON = Path(os.environ.get("QL_COMMON", r"C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\Common\Files"))
DATA = Path(os.environ.get("QL_DATA", r"C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\E2545764F63985F1684C30ACC04A8B31"))
SYMS = ["eu", "gbp", "jpy", "aud", "cad", "chf", "xau", "us5"]
VARS = {"base": "", "f1s": "InpSweepMode=2", "f1a": "InpSweepMode=1", "f2": "InpVolOn=true",
        "f3": "InpAdrOn=true", "f4": "InpLvlRoomOn=true"}
SPLIT = "2022.01.01"
RISK = 500.0
NS = {"ss": "urn:schemas-microsoft-com:office:spreadsheet"}
nan = float("nan")


def load(tag, lo="0000", hi="9999"):
    p = COMMON / f"QL_{tag}.csv"
    if not p.exists():
        return None
    with p.open(encoding="ascii", errors="replace") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    return [(r["time"], float(r["R"])) for r in rows if lo <= r["time"] < hi]


def tval(x):
    n = len(x)
    if n < 2:
        return nan, nan
    m = sum(x) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1))
    return m, (m / sd * math.sqrt(n) if sd > 0 else nan)


def pooled(prefix, lo="0000", hi="9999"):
    """-> je Symbol (n, Mittel, erster Trade), alle Trades, fehlende Symbole"""
    per, allt, missing = {}, [], []
    for s in SYMS:
        d = load(f"{prefix}_{s}", lo, hi)
        if d is None:
            missing.append(s)
            continue
        m, _ = tval([r for _, r in d])
        per[s] = (len(d), m, d[0][0][:10] if d else "-")
        allt += d
    return per, allt, missing


def summary(allt):
    r = [x for _, x in allt]
    m, t = tval(r)
    days = {}
    for tm, x in allt:
        days[tm[:10]] = days.get(tm[:10], 0.0) + x
    _, td = tval(list(days.values()))
    return dict(n=len(r), mean=m, t=t, tday=td)


def row(name, per, allt, missing, min_n=30):
    s = summary(allt)
    pos = sum(1 for k in per if per[k][0] >= min_n and per[k][1] > 0)
    cells = " ".join(f"{k}:{per[k][1]:+.3f}/{per[k][0]}" if k in per and per[k][0] > 1 else f"{k}:-"
                     for k in SYMS)
    print(f"{name:6s} n={s['n']:5d} R/Trade={s['mean']:+.4f} t={s['t']:+.2f} t_Tag={s['tday']:+.2f} "
          f"positiv={pos}/{len(SYMS)} | {cells}" + (f" | FEHLT: {','.join(missing)}" if missing else ""))
    return s, pos


def is_table(with_combo):
    names = list(VARS) + (["combo"] if with_combo else [])
    out = {}
    print(f"In-Sample (Trades vor {SPLIT}), gepoolt ueber alle Maerkte. Zellen: Markt:R/Trades")
    for v in names:
        per, allt, missing = pooled(f"v6_is_{v}", hi=SPLIT)
        if not allt:
            print(f"{v:6s} keine Trades" + (f" | FEHLT: {','.join(missing)}" if missing else ""))
            continue
        out[v] = row(v, per, allt, missing)[0]
        if v == "base":
            print("       erster Trade je Markt: " + " ".join(f"{k}:{per[k][2]}" for k in per))
    return out


def cmd_is():
    res = is_table(False)
    base = res.get("base")
    parts = []
    if base:
        for v in ("f1a", "f2", "f3", "f4"):
            if v in res and res[v]["n"] >= 300 and res[v]["mean"] > base["mean"]:
                parts.append(VARS[v])
    txt = " ".join(parts) if len(parts) >= 2 else "none"
    (T / "v6_combo.txt").write_text(txt + "\n", encoding="ascii")
    print(f"\ncombo = {txt}")


def cmd_pick():
    cf = T / "v6_combo.txt"
    combo = cf.read_text(encoding="ascii").strip() if cf.exists() else "none"
    res = is_table(combo != "none")
    cands = [(s["t"], v) for v, s in res.items() if v != "base" and s["n"] >= 300 and not math.isnan(s["t"])]
    if not cands:
        print("KEIN Kandidat (keine Variante mit >= 300 In-Sample-Trades)")
        sys.exit(1)
    t, v = max(cands)
    args = combo if v == "combo" else VARS[v]
    (T / "v6_pick.txt").write_text(f"{v}\n{args}\n", encoding="ascii")
    print(f"\nKandidat = {v} ({args})  In-Sample R/Trade={res[v]['mean']:+.4f} t={t:+.2f}")
    if res[v]["mean"] <= 0:
        print("ACHTUNG: In-Sample-Mittel <= 0 -> H-ID3 gilt als verworfen, Out-of-Sample nur beschreibend.")


def read_xml(path):
    rows = []
    for r in ET.parse(path).getroot().iterfind(".//ss:Worksheet/ss:Table/ss:Row", NS):
        rows.append([(d.text or "") for d in r.iterfind("ss:Cell/ss:Data", NS)])
    head = rows[0]
    return [dict(zip(head, b)) for b in rows[1:]]


def cmd_oos():
    pick = (T / "v6_pick.txt").read_text(encoding="ascii").split("\n")
    print(f"Out-of-Sample (Trades ab {SPLIT}). Kandidat = {pick[0]} ({pick[1]}). Zellen: Markt:R/Trades")
    row("base", *pooled("v6_oos_base", lo=SPLIT))
    per, allt, missing = pooled("v6_oos_pick", lo=SPLIT)
    s, pos = row("pick", per, allt, missing)
    # Muenzwurf: je Startwert Gewinn und Trades ueber alle Maerkte summieren
    prof, trd, cmiss = {}, {}, []
    for k in SYMS:
        p = DATA / f"QL_v6_coin_{k}.xml"
        if not p.exists():
            cmiss.append(k)
            continue
        for r in read_xml(p):
            seed = int(float(r["InpCoinSeed"]))
            prof[seed] = prof.get(seed, 0.0) + float(r["Profit"])
            trd[seed] = trd.get(seed, 0.0) + float(r["Trades"])
    coin = sorted(prof[k] / (RISK * trd[k]) for k in prof if trd[k] > 0)
    p975 = nan
    if coin and not cmiss:
        p975 = coin[max(0, math.ceil(0.975 * len(coin)) - 1)]
        better = sum(1 for c in coin if c >= s["mean"])
        print(f"Muenzwurf: {len(coin)} Startwerte, Mittel {sum(coin) / len(coin):+.4f} R, "
              f"97,5-%-Perzentil {p975:+.4f} R, besser/gleich als Kandidat: {better}/{len(coin)}")
    else:
        print("Muenzwurf: fehlt fuer " + ",".join(cmiss or SYMS))
    _, isall, _ = pooled(f"v6_is_{pick[0]}", hi=SPLIT)
    ism = summary(isall)["mean"] if isall else nan
    tmin = min(s["t"], s["tday"])
    rules = [
        ("1 Mittel >= +0,10 R", s["mean"] >= 0.10, f"{s['mean']:+.4f}"),
        ("2 t >= 2 (kleinerer von Trade/Tag)", tmin >= 2, f"{s['t']:+.2f} / {s['tday']:+.2f}"),
        ("3 >= 5 von 8 Maerkten positiv", pos >= 5 and not missing, f"{pos}/8"),
        ("4 ueber 97,5-%-Perzentil Muenzwurf", (not math.isnan(p975)) and s["mean"] > p975, f"{p975:+.4f}"),
        ("5 In-Sample-Mittel > 0", ism > 0, f"{ism:+.4f}"),
    ]
    print()
    for name, ok, val in rules:
        print(f"  Regel {name}: {'ERFUELLT' if ok else 'NICHT erfuellt'} ({val})")
    print("\nURTEIL H-ID3: " + ("BESTANDEN" if all(ok for _, ok, _ in rules) else "VERWORFEN"))


if __name__ == "__main__":
    {"is": cmd_is, "pick": cmd_pick, "oos": cmd_oos}[sys.argv[1]]()
