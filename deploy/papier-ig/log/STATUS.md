# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 04.12. 10:57 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Gold kommt als Futures-Kurs (GC=F, ein fester Aufschlag zum OANDA-Spot), Forex ohne Volumen (VWAP zeitgewichtet).

## Daten
- XAUUSD: bis 04.12. 10:50 Berlin
- EURUSD: bis 04.12. 10:55 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9943.34 | 9955.14 | 455 (GRUEN) | 2 | EURUSD SHORT 0.58 Lot | 1/4 |
| Cloud-Lite | AKTIV | 9943.34 | 9955.14 | 455 (GRUEN) | 2 | EURUSD SHORT 0.58 Lot | 1/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Variante | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/full | 04.12. 10:45 | 1.0803 | BLAU | SHORT | 1.0811 | 1.0786 | 0.57 (ok) |
| EURUSD/lite | 04.12. 10:45 | 1.0803 | BLAU | SHORT | 1.0811 | 1.0786 | 0.57 (ok) |
| XAUUSD/full | 04.12. 10:45 | 3662.8 | GELB | SHORT | 3676.6 | 3635.2 | 0.03 (ok) |
| XAUUSD/lite | 04.12. 10:45 | 3662.8 | GELB | SHORT | 3676.6 | 3635.2 | 0.03 (ok) |

## Trades der letzten Tage

| Konto | Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|---|
| Cloud-Full | 04.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.64 | 1.08038 | 1.08111 | Stopp | -53.76 |
| Cloud-Lite | 04.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.64 | 1.08038 | 1.08111 | Stopp | -53.76 |
| Cloud-Full | 04.12. 10:30 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.58 | 1.0805 |  | offen |  |
| Cloud-Lite | 04.12. 10:30 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.58 | 1.0805 |  | offen |  |
