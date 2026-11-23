import yfinance as yf, sys
syms = ["SPY","QQQ","^GDAXI","GLD"]
for s in syms:
    d = yf.download(s, start="1999-01-01", end="2026-11-07", auto_adjust=False, progress=False, multi_level_index=False)
    d.to_csv(f"{s.replace('^','')}.csv")
    print(s, len(d), d.index.min(), d.index.max())
