# H-GA3 Ergebnis: 5-min-Backtest der Cloud-Konten auf MT5-Historie

Daten: MT5 M5 (MetaQuotes-Demo), Auswertung Einstiege 2019-01-07 bis 2024-12-22; Nachperiode nur beschreibend. Kosten wie Papierkonto (Spread pauschal + 5 USD je Lot), R = Netto-PnL / 50 USD. Zeit-Ausrichtung gegen Yahoo 1h: XAUUSD Shift 0 h (Korrelation 0,848), EURUSD Shift 0 h (0,881), USDJPY Shift 0 h (0,902). Lauf auf Evelins PC (`scripts/check_hga3.py`, 941 s, 348 Läufe), Skript und Kriterien unverändert gegenüber dem Vorab-Eintrag (Commit 39618d3).

Münzwurf (100 Seeds, gleiche Stop/Ziel-Regeln): Mittel-R Median -0.120, 5 % -0.145, 95 % -0.093, bester -0.073.

| Konto | Trades | Mittel-R | p (Wochen-Bootstrap, einseitig) | % Münzwürfe geschlagen | 2x Spread | Jahre > 0 | Hälften | Urteil |
|---|---|---|---|---|---|---|---|---|
| Cloud-Full | 4333 | -0.101 | 1.0000 | 90 | -0.160 | 0/6 | -0.106 / -0.097 | **kein Vorteil belegt** |
| Cloud-Lite | 4333 | -0.101 | 1.0000 | 90 | -0.160 | 0/6 | -0.106 / -0.097 | **kein Vorteil belegt** |
| Cloud-Full-B | 4049 | -0.101 | 1.0000 | 91 | -0.148 | 1/6 | -0.111 / -0.091 | **kein Vorteil belegt** |
| V01-FruehErnte | 5291 | -0.111 | 1.0000 | 75 | -0.169 | 0/6 | -0.131 / -0.090 | **kein Vorteil belegt** |
| V02-WeiterStop | 3288 | -0.060 | 0.9978 | 100 | -0.101 | 1/6 | -0.094 / -0.025 | **kein Vorteil belegt** |
| V03-EinSignal | 3017 | -0.099 | 1.0000 | 91 | -0.159 | 0/6 | -0.113 / -0.084 | **kein Vorteil belegt** |
| V04-B-Ziel2 | 3827 | -0.082 | 1.0000 | 98 | -0.131 | 1/6 | -0.086 / -0.079 | **kein Vorteil belegt** |
| V05-B-Kurz | 3187 | -0.092 | 1.0000 | 96 | -0.140 | 0/6 | -0.103 / -0.080 | **kein Vorteil belegt** |
| V06-SpaeteOR | 3623 | -0.120 | 1.0000 | 50 | -0.177 | 0/6 | -0.134 / -0.106 | **kein Vorteil belegt** |
| V07-Streng | 2398 | -0.094 | 1.0000 | 93 | -0.154 | 1/6 | -0.139 / -0.050 | **kein Vorteil belegt** |
| V08-Frisch | 4283 | -0.105 | 1.0000 | 83 | -0.164 | 0/6 | -0.109 / -0.102 | **kein Vorteil belegt** |
| V09-TrendLangsam | 3862 | -0.093 | 1.0000 | 95 | -0.152 | 0/6 | -0.095 / -0.090 | **kein Vorteil belegt** |
| V10-TrendSchnell | 4967 | -0.108 | 1.0000 | 79 | -0.167 | 0/6 | -0.129 / -0.086 | **kein Vorteil belegt** |
| V11-GA1 | 2164 | -0.030 | 0.9198 | 100 | -0.058 | 2/6 | -0.066 / +0.005 | **kein Vorteil belegt** |
| V12-GA2 | 2156 | -0.031 | 0.9279 | 100 | -0.059 | 2/6 | -0.061 / -0.001 | **kein Vorteil belegt** |
| V13-GA3 | 2082 | -0.035 | 0.9435 | 100 | -0.062 | 1/6 | -0.064 / -0.006 | **kein Vorteil belegt** |

Kriterien: 1 n>=300 und R>=+0,10; 2 p<=0,05/16; 3 >=95. Perzentil Münzwurf; 4 doppelter Spread>0; 5 >=4 von 6 Jahren>0; 6 beide Hälften>0. Ergebnis: **kein Konto erfüllt 1, 2, 4, 5 oder 6**; Kriterium 3 erfüllen V02, V04, V05, V09, V11, V12, V13 (besser als Zufalls-Einstiege, aber bei negativem R).

## Beschreibend: Mittel-R je Symbol (Auswertungszeitraum) und Nachperiode ab 2024-12-22

| Konto | XAUUSD | EURUSD | USDJPY | Nachperiode Trades | Nachperiode Mittel-R |
|---|---|---|---|---|---|
| Cloud-Full | -0.139 | -0.117 | -0.047 | 1484 | -0.067 |
| Cloud-Full-B | -0.151 | -0.113 | -0.035 | 1331 | -0.020 |
| V02-WeiterStop | -0.110 | -0.074 | +0.004 | 1123 | -0.014 |
| V04-B-Ziel2 | -0.138 | -0.087 | -0.019 | 1259 | -0.018 |
| V11-GA1 | -0.031 | -0.031 | -0.028 | 765 | +0.008 |
| V12-GA2 | -0.025 | -0.043 | -0.024 | 763 | +0.014 |
| V13-GA3 | -0.031 | -0.033 | -0.040 | 750 | +0.009 |
(übrige Konten: Nachperiode -0.014 bis -0.091; vollständige Tabelle im Lauf-Ausgang auf dem PC, `Quant-Trading\hga3-out\SUMMARY_hga3.md`)

## Mittel-R je Jahr (Auswertungszeitraum), Auswahl

| Konto | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|
| Cloud-Full | -0.190 | -0.023 | -0.115 | -0.050 | -0.136 | -0.101 |
| Cloud-Full-B | -0.205 | +0.003 | -0.135 | -0.052 | -0.135 | -0.085 |
| V02-WeiterStop | -0.175 | -0.020 | -0.093 | +0.046 | -0.089 | -0.035 |
| V11-GA1 | -0.122 | +0.010 | -0.092 | +0.052 | -0.018 | -0.018 |
