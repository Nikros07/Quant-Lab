import sys,re
n=sys.argv[1]
b=open(f"_full_{n}.log","rb").read().replace(b"\0",b"").decode("utf-8","replace").splitlines()
i=max(k for k,l in enumerate(b) if "expert file added" in l)
s=b[i-6:]
open(f"{n}.seg.txt","w",encoding="utf-8").write("\n".join(s)+"\n")
print(n,len(s),[l[:150] for l in s if "expert file added" in l or "final balance" in l])
