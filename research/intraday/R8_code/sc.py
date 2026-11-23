import pandas as pd, numpy as np
from math import sqrt
exec(open("an.py").read().split("periods =")[0])   # reuse load, feats, welch
for s in ["SPY","QQQ","GDAXI","GLD"]:
    d = load(s+".csv"); f = feats(d)
    G = np.where(f.gapatr>=0.25,1,np.where(f.gapatr<=-0.25,-1,0))
    T = np.where((f.t20>0)&(f.t2050>0),1,np.where((f.t20<0)&(f.t2050<0),-1,0))
    f["score"]=G+T
    for pn,a,b in [("1999-2011","1999","2011"),("2012-2019","2012","2019"),("2020-2026","2020","2026"),("alle","1999","2026")]:
        g=f.loc[a:b]
        bull=g.oc[g.score>=2]*1e4; bear=g.oc[g.score<=-2]*1e4; neu=g.oc[(g.score>-2)&(g.score<2)]*1e4
        print(f"{s} {pn}: bull {bull.mean():+.1f}bp Pup {(bull>0).mean():.2f} n{len(bull)} | bear {bear.mean():+.1f}bp Pup {(bear>0).mean():.2f} n{len(bear)} | neutral {neu.mean():+.1f}bp n{len(neu)} | bull-bear t {welch(bull,bear):+.1f}")
