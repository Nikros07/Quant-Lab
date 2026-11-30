import re
rx = re.compile(r"(\d{4}\.\d\d\.\d\d \d\d:\d\d:\d\d)\s+deal #\d+ (buy|sell) ([\d.]+) (\S+) at ([\d.]+) done")
def load(n):
    b=open(f"_full_{n}.log","rb").read()
    t=b.decode("utf-16",errors="replace") if b[:2]==b"\xff\xfe" else b.replace(b"\0",b"").decode("utf-8","replace")
    return t.splitlines()
out=[]
for r,old in (("r1","v311"),("r3","v311")):
    A=load(f"{r}_{old}"); B=load(f"{r}_v312_r2"); C=load(f"{r}_v312")
    d=lambda L:[m.groups() for l in L if (m:=rx.search(l))]
    fb=lambda L:[re.search(r"final balance ([\d.]+)",l).group(1) for l in L if "final balance" in l][-1:]
    def body(L):
        s=set()
        for l in L:
            m=re.search(r"Core 1\t(\d{4}\.\d\d\.\d\d \d\d:\d\d:\d\d\s.*)$",l)
            if m and "deal #" not in m.group(1)[:30]: s.add(re.sub(r"v3\.1[12]","vX",m.group(1)))
        return s
    ver=sorted({x for l in B for x in re.findall(r"v3\.1\d[\w.]*",l)})
    out.append(f"{r}: ref v3.11 Deals={len(d(A))} Saldo={fb(A)} | v3.12 R2 Deals={len(d(B))} Saldo={fb(B)} | R2==ref: {d(A)==d(B)} | R2==R1(v3.12): {d(B)==d(C)} | Logzeilen nur ref {len(body(A)-body(B))}, nur R2 {len(body(B)-body(A))} | Versionsstrings R2: {ver[:5]}")
    open(f"{r}_v312_r2.deals.txt","w").write("\n".join(" | ".join(x) for x in d(B))+"\n")
open("deals_vergleich_r2.txt","w").write("\n".join(out)+"\n"); print("\n".join(out))
