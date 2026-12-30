"""Buy&Hold-Vergleich EURUSD und Gold (Yahoo) fuer die Fenster der MT5-Tests: Gesamtzeit und Vorwaertsfenster."""
import yfinance as yf

for t in ("EURUSD=X", "GC=F"):
    for a, b, lbl in (("2024-11-01", "2026-11-01", "gesamt"), ("2026-03-01", "2026-11-01", "forward")):
        c = yf.download(t, start=a, end=b, progress=False, auto_adjust=True)["Close"].squeeze().dropna()
        x0, x1 = float(c.iloc[0]), float(c.iloc[-1])
        print(f"{t} {lbl}: {x0:.4f} -> {x1:.4f}  {(x1 / x0 - 1) * 100:+.1f} %")
