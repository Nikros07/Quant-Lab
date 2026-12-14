# H-NS Vorab-Test (Top-6 von 50), 2026-12-02

Daten bis 2022-12-31 (Holdout zu), Eröffnung t+1, 5 bp je Seite, vor Steuer. Regeln wie vorab in `docs/HYPOTHESEN.md` und `research/neue_strategien/ideen_*.md` festgeschrieben, keine Anpassung. Skript `scripts/check_hns_vortest.py`, Rohzahlen `results/H-NS_vortest.csv`, Kausalitätstests `tests/test_hns_causal.py` (7 grün). Register: 277 Versuche (19 neue).

| Idee | Urteil | CAGR / Sharpe / MaxDD | Konkurrent | p-Boot | Zufall | DSR |
|---|---|---|---|---|---|---|
| H-NS3 Connors RSI(2) (Korb) | verworfen | 5,4 % / 0,54 / −13,8 % | B&H-Korb 0,42 / 8,8 % / −64,8 % | 0,25 | 100/100 | 0,003 |
| H-NS19 Kreditspread-Notbremse | verworfen | 7,3 % / 0,51 / −41,9 % | SPY 0,47 / 8,6 % / −55,2 % | 0,38 | 75/100 | 0,02 |
| H-NS25 Länder-Rotation Top-2 | verworfen | 6,1 % / 0,30 / −48,8 % | SPY 0,42; 50/50 0,41; MA12-Korb 0,40 | 0,78 | 54/100 | 0,000 |
| H-NS34 Panik-Kauf (5 Tage) | verworfen | 3,2 % / 0,20 / −11,3 % | SPY 0,46 / 9,5 % / −55,2 % | 0,90 | 84/100 | 0,000 |
| H-NS34 Panik-Kauf (20 Tage) | verworfen | 3,2 % / 0,15 / −28,7 % | wie oben | 0,98 | 65/100 | 0,000 |
| H-NS39 Elliott Welle 3 (Kontrolle) | verworfen | 2,3 % / 0,05 / −13,0 % | B&H-Korb 0,46 | 0,98 | 15/100 | 0,000 |
| H-NS45 Hurst-Overlay auf MA12 | verworfen | 6,9 % / 0,59 / −11,6 % | reines MA12 0,60 / 9,5 % / −22,2 % | 0,53 | 98/100 | 0,007 |

Befunde
- Nichts besteht. Alle Deflated Sharpe ≤ 0,02 (Hürde bei 277 Versuchen: Sharpe0 ≈ 1,04).
- H-NS3 schlägt B&H-Sharpe und Zufall, aber Hälfte 2 ist schwächer als B&H (0,25 gegen 0,48), p = 0,25. Überschneidung mit `strategies/index_etf_ibs_rsi2_longonly.py` (nicht identisch).
- H-NS19: weniger Drawdown (−41,9 % gegen −55,2 %), aber nur 75/100 Zufall und p = 0,38. Gegenprobe LQD/IEF zeigt dasselbe Bild.
- H-NS34: 31 Cluster, nur 2 % bzw. 7 % Marktzeit, Band der Überrenditen enthält die Null (Abbruchkriterium der Idee ausgelöst).
- H-NS39 (Elliott): Fibonacci-Fenster 0,054 gegen Zufallsfenster 0,051, also kein Mehrwert durch Fibonacci; schlägt nur 15/100 Zufalls-Swings.
- H-NS45: schlägt Zufallsregime, aber nicht das reine MA12 (0,59 gegen 0,60) und kostet 2,6 Pp CAGR.

Annahmen: BIL durchgehend durch RF ersetzt; DAX-ETF EXS1.DE (ab 2008, EUR, mit USD-RF); H-NS25 „6M ohne letzten Monat“ analog 12-1 im Repo; H-NS39 ZigZag auf Schlusskursen mit ATR(20); H-NS39 Zufalls-Swings 100 Läufe. Nicht eingerechnet: Abgeltungssteuer. 44 der 50 Ideen bleiben ungetestet (nicht widerlegt).
