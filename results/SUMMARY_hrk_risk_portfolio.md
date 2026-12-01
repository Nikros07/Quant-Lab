# H-RK: Risikosteuerung des MA12-Korbs, Ergebnis

Vorab-Festlegung: `results/PREREG_hrk_risk_portfolio_2026-11-30.md`. Daten 1991-02-28 bis 2022-12-30 (Holdout zu), 17 Sleeves. Kalibrierung: mittlerer Investitionsgrad 0,70 auf 1991–2006, bewertet 2007–2022. Bootstrap: stationär, L = 63, 2520 Tage, 2000 Pfade, Seed 77, DD-Bremse je Pfad neu. Kosten der Steuerung 5 bp je Seite, Cash 0, ohne Steuer.

| Variante | c | Invest. H1 / H2 | CAGR H2 % | Sharpe H2 | MaxDD H2 hist. % | p95 MaxDD H2 | CAGR gesamt % | Sharpe gesamt | p95 MaxDD gesamt | (a) | (b) | (c) | (d) | (e) | alle |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base1x | 1.000 | 1.00 / 1.00 | 4.81 | 0.61 | 14.5 | 28.0 | 7.31 | 0.90 | 26.4 | – | – | – | – | – | – |
| scale70 | 0.700 | 0.70 / 0.70 | 3.41 | 0.61 | 10.3 | 20.3 | 5.13 | 0.90 | 19.1 | – | – | – | – | – | – |
| rk_kelly | 1.068 | 0.70 / 0.64 | 2.16 | 0.35 | 14.2 | 27.1 | 5.03 | 0.72 | 25.3 | nein | nein | nein | nein | nein | nein |
| rk_cvar | 0.708 | 0.70 / 0.70 | 3.45 | 0.62 | 10.4 | 20.1 | 5.19 | 0.91 | 18.9 | nein | ja | ja | ja | nein | nein |
| rk_cluster | 0.873 | 0.70 / 0.49 | 3.07 | 0.75 | 8.3 | 12.8 | 4.85 | 0.98 | 16.1 | ja | nein | ja | ja | ja | nein |
| rk_dd | 0.701 | 0.70 / 0.70 | 3.42 | 0.61 | 10.2 | 18.4 | 5.14 | 0.90 | 17.5 | ja | ja | nein | ja | nein | nein |
| rk_alle | 2.100 | 0.70 / 0.55 | 4.10 | 0.67 | 15.6 | 17.3 | 5.93 | 0.89 | 18.9 | ja | ja | ja | ja | ja | ja |

Zufalls-Konkurrent (200 Dirichlet-Portfolios, Summe 0,70): Sharpe H2 Median 0.49, 95-%-Perzentil 0.63.
Gegenprobe Rahmen: `base1x` gleich H12-Datei bis 1.4e-03 je Tag.
Cluster (Beispiel): 2006-12-29: ^GSPC, ^IXIC, ^DJI, ^N225, ^FTSE, ^GDAXI, ^FCHI, ^HSI, ^AXJO, ^GSPTSE, ^KS11, EEM, EFA | TLT | GC=F
Cluster (Beispiel): 2022-12-30: ^GSPC, ^IXIC, ^DJI, ^N225, ^FTSE, ^GDAXI, ^FCHI, ^HSI, ^AXJO, ^GSPTSE, ^KS11, ^STOXX50E, EEM, EFA | TLT | GC=F | BTC-USD

**Ergebnis: bestanden: rk_alle**

Regeln: (a) p95 MaxDD H2 ≥ 1 Pp unter scale70, (b) CAGR H2 ≥ scale70 − 0,3 Pp, (c) Sharpe H2 ≥ scale70, (d) p95 MaxDD gesamt < 25 %, (e) Sharpe H2 über 95-%-Perzentil Zufall.
