# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 10.12. 09:20 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Gold kommt als Futures-Kurs (GC=F, ein fester Aufschlag zum OANDA-Spot), Forex ohne Volumen (VWAP zeitgewichtet).

## Daten
- XAUUSD: bis 10.12. 09:15 Berlin
- EURUSD: bis 10.12. 09:15 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9944.99 | 9944.99 | 500 (GRUEN) | 0 | - | 4/4 |
| Cloud-Lite | AKTIV | 9944.99 | 9944.99 | 500 (GRUEN) | 0 | - | 4/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Variante | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/full | 10.12. 09:15 | 1.0859 | ROT | SHORT | 1.0868 | 1.0841 | 0.51 (ok) |
| EURUSD/lite | 10.12. 09:15 | 1.0859 | ROT | SHORT | 1.0868 | 1.0841 | 0.51 (ok) |
| XAUUSD/full | 10.12. 09:15 | 3779.6 | ROT | SHORT | 3797 | 3744.9 | 0.02 (ok) |
| XAUUSD/lite | 10.12. 09:15 | 3779.6 | ROT | SHORT | 3797 | 3744.9 | 0.02 (ok) |

## Trades der letzten Tage

| Konto | Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|---|
| Cloud-Full | 08.12. 13:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3808.2 | 3797.6303 | Stopp | -43.88 |
| Cloud-Lite | 08.12. 13:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3808.2 | 3797.6303 | Stopp | -43.88 |
| Cloud-Full | 09.12. 10:15 | XAUUSD | LONG | Ausbruch | FOLGEN | 0.03 | 3805.8 | 3805.0 | Zeit | -3.6 |
| Cloud-Lite | 09.12. 10:15 | XAUUSD | LONG | Ausbruch | FOLGEN | 0.03 | 3805.8 | 3805.0 | Zeit | -3.6 |
| Cloud-Full | 09.12. 14:15 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3805.2 | 3828.08813 | Ziel | 89.95 |
| Cloud-Lite | 09.12. 14:15 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3805.2 | 3828.08813 | Ziel | 89.95 |
