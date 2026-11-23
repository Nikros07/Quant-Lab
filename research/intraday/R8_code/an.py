import pandas as pd, numpy as np
from math import sqrt
def load(s):
    d = pd.read_csv(s, index_col=0, parse_dates=True)[["Open","High","Low","Close"]].dropna()
    d = d[(d.High>d.Low)]
    return d
def feats(d):
    f = pd.DataFrame(index=d.index)
    pc = d.Close.shift(1)
    f["oc"] = d.Close/d.Open-1
    f["gap"] = d.Open/pc-1
    tr = pd.concat([d.High-d.Low,(d.High-pc).abs(),(d.Low-pc).abs()],axis=1).max(axis=1)
    atr = tr.rolling(14).mean().shift(1)           # known before open
    f["gapatr"] = (d.Open-pc)/atr
    f["clv"] = ((d.Close-d.Low)/(d.High-d.Low)).shift(1)
    f["inside"] = ((d.High<=d.High.shift(1))&(d.Low>=d.Low.shift(1))).shift(1)
    f["outside"] = ((d.High>d.High.shift(1))&(d.Low<d.Low.shift(1))).shift(1)
    sma20 = d.Close.rolling(20).mean(); sma50 = d.Close.rolling(50).mean()
    f["t20"] = np.sign(pc - sma20.shift(1))
    f["t2050"] = np.sign(sma20.shift(1)-sma50.shift(1))
    f["pret"] = np.sign(d.Close.shift(1)/d.Close.shift(2)-1)
    # fill
    up = f.gap>0
    f["fill"] = np.where(up, d.Low<=pc, d.High>=pc)
    return f.dropna(subset=["gapatr","clv","t20","t2050","pret"])
def welch(a,b):
    if len(a)<10 or len(b)<10: return np.nan
    return (a.mean()-b.mean())/sqrt(a.var()/len(a)+b.var()/len(b))
periods = [("1999-2011","1999","2011"),("2012-2019","2012","2019"),("2020-2026","2020","2026"),("alle","1999","2026")]
out=[]
for s in ["SPY","QQQ","GDAXI","GLD"]:
    f = feats(load(s+".csv"))
    for pn,a,b in periods:
        g = f.loc[a:b]
        if len(g)<100: continue
        row = {"sym":s,"per":pn,"n":len(g),"P(up)":round((g.oc>0).mean(),3),"mean_oc_bp":round(g.oc.mean()*1e4,1)}
        def cmp(name, hi, lo):
            x,y = g.oc[hi]*1e4, g.oc[lo]*1e4
            row[name]=f"{x.mean():+.1f}/{y.mean():+.1f}bp (n {len(x)}/{len(y)}, t {welch(x,y):+.1f}) Pup {(x>0).mean():.2f}/{(y>0).mean():.2f}"
        cmp("gap>0.25ATR vs <-0.25ATR", g.gapatr>0.25, g.gapatr<-0.25)
        cmp("clv>.67 vs <.33", g.clv>0.67, g.clv<0.33)
        cmp("close>SMA20 vs <", g.t20>0, g.t20<0)
        cmp("SMA20>SMA50 vs <", g.t2050>0, g.t2050<0)
        cmp("prev up vs down", g.pret>0, g.pret<0)
        # fill rates by gap size
        for lab,lo,hi in [("0.1-0.25",0.1,0.25),("0.25-0.5",0.25,0.5),("0.5-1",0.5,1.0),(">1",1.0,99)]:
            m = (g.gapatr.abs()>=lo)&(g.gapatr.abs()<hi)
            row["fill "+lab]=f"{g.fill[m].mean():.2f} (n {int(m.sum())})"
        row["inside P(up)"]=f"{(g.oc[g.inside==True]>0).mean():.2f} n{int((g.inside==True).sum())} absoc {g.oc[g.inside==True].abs().mean()*1e4:.0f}bp vs {g.oc.abs().mean()*1e4:.0f}bp"
        out.append(row)
pd.set_option("display.width",250); pd.set_option("display.max_colwidth",80)
for r in out:
    print("\n==",r["sym"],r["per"],"n",r["n"],"P(up)",r["P(up)"],"mean oc",r["mean_oc_bp"],"bp")
    for k,v in r.items():
        if k not in ("sym","per","n","P(up)","mean_oc_bp"): print("  ",k,":",v)
