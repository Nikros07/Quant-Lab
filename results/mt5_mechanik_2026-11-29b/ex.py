import sys,re
# ex.py logfile outfile startmarker regex...  : Kopf (erste 8 Zeilen ab Start), Treffer, Ende (8 Zeilen)
src,out,marker=sys.argv[1:4]; pats=sys.argv[4:]
ls=open(src,'rb').read().decode('utf-16',errors='replace').splitlines()
idx=max(i for i,l in enumerate(ls) if marker in l)
# Start des Laufs: letzte Zeile 'login' vor marker
st=max(i for i in range(idx+1) if 'login (build' in ls[i]) if any('login (build' in l for l in ls[:idx+1]) else 0
seg=ls[st:]
rx=re.compile("|".join(pats))
keep=seg[:8]+['--- Treffer ---']+[l for l in seg[8:-8] if rx.search(l)]+['--- Ende ---']+seg[-8:]
open(out,'w',encoding='utf-8').write("\n".join(keep)+"\n")
print(len(seg),'->',len(keep))
