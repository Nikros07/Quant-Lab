# H22: 20-%-Drawdown-Grenze, Ergebnis

Vorab-Festlegung: `results/PREREG_h22_dd20_2026-11-30.md`. Daten 1991-02-28 bis 2022-12-30 (Holdout zu), 10000 Pfade je Zelle, Seed 50. Zusatzkosten Gewichtswechsel 5 bp je Seite, Cash-Rendite 0 (Annahmen).

| Variante | CAGR % | Sharpe | MaxDD hist. % | Ulcer % | p95 voll L21 | p95 voll L63 | p95 10J L63 | p95 H1 L63 | p95 H2 L63 | (a) | (b) | (c) | (d) | alle |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base1x | 7.30 | 0.90 | 14.75 | 6.75 | 32.0 | 30.5 | 25.7 | 24.3 | 28.1 | nein | nein | ja | ja | nein |
| vt15_cap10 | 5.99 | 0.90 | 12.59 | 5.22 | 27.0 | 25.6 | 21.4 | 19.3 | 24.8 | nein | nein | ja | ja | nein |
| vt20_cap10 | 6.43 | 0.88 | 14.10 | 5.99 | 30.1 | 28.7 | 23.9 | 21.9 | 27.5 | nein | nein | ja | ja | nein |
| vt25_cap10 | 6.72 | 0.88 | 14.39 | 6.31 | 30.9 | 29.6 | 24.6 | 23.0 | 27.8 | nein | nein | ja | ja | nein |
| ens3 | 7.28 | 0.93 | 13.47 | 6.21 | 29.9 | 28.2 | 23.8 | 22.9 | 25.5 | nein | nein | ja | ja | nein |
| ens3_vt20 | 6.33 | 0.90 | 13.00 | 5.49 | 28.3 | 26.7 | 22.2 | 20.8 | 25.2 | nein | nein | ja | ja | nein |
| scale80 | 5.86 | 0.90 | 11.96 | 5.41 | 26.4 | 25.1 | 21.0 | 19.9 | 23.0 | nein | nein | ja | ja | nein |
| scale70 | 5.13 | 0.90 | 10.53 | 4.74 | 23.4 | 22.3 | 18.6 | 17.6 | 20.4 | nein | nein | nein | ja | nein |
| scale60 | 4.40 | 0.90 | 9.09 | 4.07 | 20.3 | 19.4 | 16.1 | 15.2 | 17.7 | nein | ja | nein | ja | nein |
| bvt6 | 5.31 | 0.94 | 11.02 | 4.61 | 22.7 | 22.3 | 18.6 | 17.1 | 20.8 | nein | nein | ja | ja | nein |
| bvt8 | 6.28 | 0.93 | 13.02 | 5.81 | 27.2 | 26.7 | 22.4 | 20.7 | 24.8 | nein | nein | ja | ja | nein |
| bvt10 | 6.71 | 0.91 | 14.14 | 6.46 | 30.4 | 29.5 | 24.7 | 23.1 | 27.3 | nein | nein | ja | ja | nein |
| ens3_bvt8 | 6.32 | 0.95 | 12.56 | 5.56 | 26.4 | 25.7 | 21.3 | 19.7 | 23.8 | nein | nein | ja | ja | nein |

Referenz Buy&Hold-Korb: CAGR 8.25 %, Sharpe 0.65, MaxDD hist. 47.09 %.
Gewinner nach Kriterien (a)-(d): keiner.
