import pandas as pd, numpy as np
def load(s):
    d = pd.read_csv(s, index_col=0, parse_dates=True)[["Open","High","Low","Close"]].dropna()
    return d[d.High>d.Low]
for s in ["SPY","QQQ","GDAXI","GLD"]:
    d = load(s+".csv"); pc=d.Close.shift(1)
    tr = pd.concat([d.High-d.Low,(d.High-pc).abs(),(d.Low-pc).abs()],axis=1).max(axis=1)
    atr = tr.rolling(14).mean().shift(1)
    gap = d.Open-pc; ga = gap/atr
    up = gap>0
    toward = np.where(up, d.Low<=pc, d.High>=pc)
    away = np.where(up, d.High>=d.Open+gap.abs(), d.Low<=d.Open-gap.abs())
    df = pd.DataFrame({"ga":ga.abs(),"toward":toward,"away":away,"per":np.where(d.index.year>=2012,"2012+","<2012")}).dropna()
    print("==",s)
    for per in ["<2012","2012+","all"]:
        g = df if per=="all" else df[df.per==per]
        parts=[]
        for lo,hi in [(0.1,0.25),(0.25,0.5),(0.5,1.0),(1.0,99)]:
            m=(g.ga>=lo)&(g.ga<hi)
            parts.append(f"{lo}-{hi}: fill {g.toward[m].mean():.2f} / away {g.away[m].mean():.2f} (n {int(m.sum())})")
        print(" ",per," | ".join(parts))
