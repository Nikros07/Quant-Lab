# H-NF1 und H-NF2 (2026-12-12), nicht-technische Signale

Vorab-Eintrag: `docs/HYPOTHESEN.md`, Block „H-NF“ (vor jeder Rechnung). Daten Ken French täglich und Yahoo (^TNX, ^IRX) 1963-07 bis 2022-12, Holdout ab 2023 zu. Wirkung ab dem übernächsten Handelstag. Skript `scripts/check_hnf.py`, Rohzahlen `results/H-NF.csv`, Tests `tests/test_hnf_causal.py` (7 grün). Register: 287 Versuche (3 neue).

| Idee | Urteil | CAGR / Sharpe / MaxDD | Vergleich | p-Boot | Kontrollen | DSR |
|---|---|---|---|---|---|---|
| H-NF1 Zinskurven-Alarm (10J−3M, 50 % Aktien im Alarm), 1963–2022 | **beobachten** | 10,6 % / 0,46 / −53,7 % | Aktien B&H 10,2 % / 0,41 / −54,6 %; 50/50 dauerhaft 7,6 % / 0,41 / −30,0 % | 0,084 | 94/100 (Sharpe), 72/100 (MaxDD) | 0,000 |
| H-NF2 Faktor-Momentum (6 Faktoren, 12M, Vol-Ziel 10 %) | verworfen | 10,0 % / 0,92 / −14,6 % | Faktoren immer long 10,8 % / 1,61 / −12,2 %; Markt 0,40 | 1,00 | 99/100 | 0,169 |

Befunde
- **H-NF1:** Der Alarm war in 12,5 % der Monate an (8 Episoden). Der Sharpe liegt 0,05 über Buy&Hold, die CAGR sogar leicht darüber, beide Hälften bestehen (0,43 gegen 0,36 und 0,49 gegen 0,47). Alpha-t gegen Buy&Hold nur 1,76. **Der Drawdown wird nicht kleiner** (−53,7 % gegen −54,6 %): 2008 kam nach dem Ende des Alarms im Oktober 2007, der Crash 1987 lag außerhalb eines Alarms, 2000–02 nur zum Teil darin. Ohne eine Episode bleibt der Sharpe immer über Buy&Hold (0,44 bis 0,47), kein einzelnes Ereignis trägt alles. Beobachtung statt Beleg: Deflated Sharpe 0,000 bei 287 Versuchen, der Vorsprung ist klein und beruht auf 8 Episoden. Vier Episoden halfen (1969/70, 1973–75, 1980/81, 2000/01), vier kosteten Rendite (1966/67, 1979/80, 2006/07, 2019/20).
- **H-NF1 Nebenzeile** (wortgetreu H-NS15, SPY/IEF ab 2002): Sharpe 0,53 gegen SPY 0,46, nur beschreibend (nur 2 Alarm-Episoden 2006/07 und 2019/20, statistisch wertlos).
- **H-NF2:** Faktoren mit negativem Trailing-Vorzeichen zu verkaufen kostet mehr, als es bringt: Sharpe 0,92 gegen 1,61 für „immer long“ (die Faktoren haben im Schnitt positive Prämien: Anteil der Tage mit Long-Signal 56 % bis 76 %). Das Faktormomentum schlägt zwar Zufallsvorzeichen (99/100), aber nicht das einfache Halten. Kosten-Empfindlichkeit: ohne Kosten 1,00, bei 30 bp 0,78. **Achtung:** Der Faktor-Vergleichswert 1,61 ist ein Papier-Sharpe (Long/Short-Faktoren ohne Handelskosten für Small Caps, Leerverkäufe, Kapazität); für Privatanleger nicht erreichbar.
- Holdout 2023+ blieb zu. Öffnung für H-NF1 steht in `ENTSCHEIDUNGEN.md` (Empfehlung: nein, wenig Aussicht und nur eine Episode).

Annahmen: Kosten 5 bp je Seite (NF1) und 10 bp je Seite auf die Faktor-Gewichtsänderung (NF2); Cash = French-RF; Aktien = French Mkt-RF + RF (Gesamtmarkt, nicht SPY).

## H-FR1 Kreditspread-Alarm (Moody's Baa − Aaa, FRED), 1927-09 bis 2022-12 — verworfen

Vorab-Eintrag: `docs/HYPOTHESEN.md` (H-FR1). Skript `scripts/check_hfr1.py`, Rohzahlen `results/H-FR1.csv`, 3 Tests. Register 288.

| Zeile | CAGR / Sharpe / MaxDD |
|---|---|
| Alarm (50 % Aktien, sonst 100 %) | 8,7 % / 0,440 / −72,7 % |
| Aktien Buy&Hold | 9,6 % / 0,436 / −84,1 % |
| 50/50 dauerhaft | 6,8 % / 0,436 / −57,1 % |

- Sharpe-Differenz +0,003, Bootstrap-p 0,45, nur 73/100 Zufallsverschiebungen geschlagen, Deflated Sharpe 0,000, Alpha-t 0,69. Der Drawdown ist 11 Pp kleiner, aber die Rendite sinkt um 0,9 Pp und der Alarm war in 34 % der Monate an (96 Episoden): zu viele Fehlalarme, die Regel ist zu nervös. Das Drawdown-Ergebnis schlägt nur 79/100 Zufallsverschiebungen.
- Ab 1963 (gleicher Zeitraum wie H-NF1): Sharpe 0,414 gleich Buy&Hold, MaxDD −48,1 % gegen −54,6 %.
- Aussage: Der Kreditspread (Baa − Aaa, monatlich mit einem Monat Verzögerung) bringt als einfacher Aktien-Schalter keinen Vorteil. Der Zinskurven-Alarm (H-NF1) bleibt der einzige Hinweis, und der ist klein.
- CFTC-Positionierung ist weiter nicht nutzbar: `www.cftc.gov` ist freigegeben, liefert aus der Cloud aber eine Cloudflare-Prüfung (HTTP 403). Der Shiller-Host `www.econ.yale.edu` antwortet nicht.
