import re, sys
# cmp.py: Deals je Lauf (v3.11 vs v3.12) aus _full_<lauf>.log ziehen und inhaltlich vergleichen.
# Inhalt = Zeit, Richtung, Volumen, Symbol, Preis; Log-Praefix und Versionsstring bleiben aussen vor.
def load(n):
    b = open(f"_full_{n}.log", "rb").read()
    t = b.decode("utf-16", errors="replace") if b[:2] == b"\xff\xfe" else b.replace(b"\0", b"").decode("utf-8", "replace")
    return t.splitlines()
rx = re.compile(r"(\d{4}\.\d\d\.\d\d \d\d:\d\d:\d\d)\s+deal #\d+ (buy|sell) ([\d.]+) (\S+) at ([\d.]+) done")
out = []
for r in ("r1", "r2", "r3"):
    res = {}
    for v in ("v311", "v312"):
        ls = load(f"{r}_{v}")
        deals = [m.groups() for l in ls if (m := rx.search(l))]
        fb = [re.search(r"final balance ([\d.]+)", l).group(1) for l in ls if "final balance" in l]
        # Inhalts-Log: alles nach dem Zeitstempel des Experten, Versionsstring normalisiert
        body = []
        for l in ls:
            m = re.search(r"Core 1\t(\d{4}\.\d\d\.\d\d \d\d:\d\d:\d\d\s.*)$", l)
            if m and "deal #" not in m.group(1)[:30]:
                body.append(re.sub(r"v3\.1[12]", "vX", m.group(1)))
        res[v] = (deals, fb, body, ls)
        open(f"{r}_{v}.deals.txt", "w", encoding="utf-8").write("\n".join(" | ".join(d) for d in deals) + "\n")
    a, b = res["v311"], res["v312"]
    gleich = a[0] == b[0]
    out.append(f"{r}: Deals v3.11={len(a[0])} v3.12={len(b[0])} gleich={gleich}; Endsaldo {a[1][-1:]} / {b[1][-1:]}")
    # Log-Inhalt vergleichen
    sa, sb = set(a[2]), set(b[2])
    out.append(f"   Logzeilen nur v3.11: {len(sa-sb)}, nur v3.12: {len(sb-sa)}")
    for l in sorted(sa - sb)[:15]: out.append("   -311: " + l[:200])
    for l in sorted(sb - sa)[:15]: out.append("   +312: " + l[:200])
    if not gleich:
        for x, y in zip(a[0], b[0]):
            if x != y: out.append(f"   erste Abweichung: {x} vs {y}"); break
open("deals_vergleich.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
