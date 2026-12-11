# H-NS Runde 2 (H-NS20, H-NS17, H-NS38), 2026-12-10

Vorab-Eintrag: `docs/HYPOTHESEN.md`, Block „H-NS Runde 2“ (vor jeder Rechnung). Daten bis 2022-12-31, Holdout ab 2023 zu. Eröffnung t+1, 5 bp je Seite, vor Steuer, Cash zum RF. Skript `scripts/check_hns_r2.py`, Rohzahlen `results/H-NS_r2.csv`, Tests `tests/test_hns_r2_causal.py` (6 grün). Register: 281 Versuche (4 neue).

| Idee | Urteil | CAGR / Sharpe / MaxDD | Vergleich | p-Boot | Kontrollen geschlagen | DSR |
|---|---|---|---|---|---|---|
| H-NS20 A (schwacher Dollar → EEM, sonst SPY), ab 2003-05 | verworfen | 10,1 % / 0,48 / −61,6 % | 50/50 EEM/SPY 0,45 (9,2 %); MA12 auf EEM 0,33 | 0,34 | 75/100 | 0,007 |
| H-NS20 B (schwach → 50 % EEM + 50 % DBC), ab 2006-03 | verworfen | 8,4 % / 0,44 / −56,1 % | 50/50 EEM/SPY 0,33; MA12 auf EEM 0,21 | 0,12 | 96/100 | 0,007 |
| H-NS17 (TIP/IEF 6M < 0 → IWD, sonst IWF), ab 2004-07 | verworfen | 7,0 % / 0,38 / −57,9 % | 50/50 IWD/IWF 0,47 (8,8 %) | 0,97 | 6/100 | 0,002 |
| H-NS38 (SPY Pre-Holiday, 260 Ereignisse, 1993–2022) | verworfen | Mittel je Ereignis netto +0,001 % (brutto +0,10 %) | Placebo-Median −0,09 %, schlägt 78/100 | – | 78/100 (Hürde 95) | – |

Befunde
- **NS20:** A hat einen etwas höheren Sharpe als das 50/50-Gemisch (0,48 gegen 0,45), aber p = 0,34, nur 75/100 Zufallsverschiebungen geschlagen und in der ersten Hälfte schlechter als das Gemisch (0,42 gegen 0,50). B schlägt 96/100 Kontrollen und beide Vergleiche im Gesamtzeitraum, aber p = 0,12 und die erste Hälfte liegt unter dem Gemisch (0,29 gegen 0,33). Beide haben −56 bis −62 % MaxDD, also kein „sicherer“ Halter. Der Dollar-Zustand ist ein langsamer Trendfilter; das MA12 auf EEM allein ist deutlich schwächer, aber das Gemisch tut es auch ohne Timing.
- **NS17:** schlechter als 50/50 Growth/Value (Sharpe 0,38 gegen 0,47), Zufallsverschiebungen schlagen es in 94/100 Fällen. Das Signal hat keine Information.
- **NS38:** brutto +0,10 % je Ereignis, nach 10 bp Kosten null. Wochentage getrennt: Freitag (143 von 260 Ereignissen) −0,13 %, Mo/Di/Mi positiv aber 12/12/42 Ereignisse. Das Bootstrap-Band der Differenz zum Placebo (−0,11 % bis +0,27 %) schließt 0 ein; erste Hälfte −0,09 %, zweite +0,09 % (kein stabiler Effekt).
- Alle DSR ≤ 0,01 (Hürde bei 281 Versuchen ca. 1,04 Sharpe). 41 der 50 H-NS-Ideen bleiben ungetestet (nicht widerlegt).

Annahmen: BIL durch RF ersetzt; NS38 nur SPY (DAX-Teil entfällt); ungeplante Schließungen 1994-04-27, 2001-09-11 bis 14, 2004-06-11, 2007-01-02, 2012-10-29/30, 2018-12-05 sind keine Ereignisse. Fehler beim ersten Lauf (NS20 hielt EEM vor dessen Kursbeginn, Start 1994) vor dem Auswerten behoben, Register vorher zurückgesetzt; Startdaten stehen jetzt in der Tabelle.
