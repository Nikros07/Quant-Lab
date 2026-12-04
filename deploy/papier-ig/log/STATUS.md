# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 04.12. 17:17 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Gold kommt als Futures-Kurs (GC=F, ein fester Aufschlag zum OANDA-Spot), Forex ohne Volumen (VWAP zeitgewichtet).

## Daten
- XAUUSD: bis 04.12. 17:10 Berlin
- EURUSD: bis 04.12. 17:15 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9912.76 | 9912.76 | 413 (GRUEN) | 2 | - | 1/4 |
| Cloud-Lite | AKTIV | 9912.76 | 9912.76 | 413 (GRUEN) | 2 | - | 1/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Variante | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/full | 04.12. 17:15 | 1.0841 | ROT | LONG | 1.0828 | 1.0868 | 0.35 (ok) |
| EURUSD/lite | 04.12. 17:15 | 1.0841 | ROT | LONG | 1.0828 | 1.0868 | 0.35 (ok) |
| XAUUSD/full | 04.12. 17:00 | 3756.9 | ROT | LONG | 3734.8 | 3801.1 | 0.02 (ok) |
| XAUUSD/lite | 04.12. 17:00 | 3756.9 | ROT | LONG | 3734.8 | 3801.1 | 0.02 (ok) |

## Trades der letzten Tage

| Konto | Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|---|
| Cloud-Full | 04.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.64 | 1.08038 | 1.08111 | Stopp | -53.76 |
| Cloud-Lite | 04.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.64 | 1.08038 | 1.08111 | Stopp | -53.76 |
| Cloud-Full | 04.12. 10:30 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.58 | 1.0805 | 1.08096 | Zeit | -33.48 |
| Cloud-Lite | 04.12. 10:30 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.58 | 1.0805 | 1.08096 | Zeit | -33.48 |
