# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 09.12. 21:06 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Gold kommt als Futures-Kurs (GC=F, ein fester Aufschlag zum OANDA-Spot), Forex ohne Volumen (VWAP zeitgewichtet).

## Daten
- XAUUSD: bis 09.12. 21:00 Berlin
- EURUSD: bis 09.12. 21:05 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9944.99 | 9944.99 | 586 (GRUEN) | 2 | - | 4/4 |
| Cloud-Lite | AKTIV | 9944.99 | 9944.99 | 586 (GRUEN) | 2 | - | 4/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Variante | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/full | 09.12. 21:00 | 1.0886 | ROT | - |  |  | 0.27 (ok) |
| EURUSD/lite | 09.12. 21:00 | 1.0886 | ROT | - |  |  | 0.27 (ok) |
| XAUUSD/full | 09.12. 21:00 | 3812.5 | ROT | - |  |  | 0.01 (ok) |
| XAUUSD/lite | 09.12. 21:00 | 3812.5 | ROT | - |  |  | 0.01 (ok) |

## Trades der letzten Tage

| Konto | Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|---|
| Cloud-Full | 07.12. 10:00 | EURUSD | LONG | Ausbruch | FOLGEN | 0.62 | 1.08542 | 1.08693 | Ziel | 86.73 |
| Cloud-Full | 07.12. 10:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.03 | 3819.5 | 3805.08551 | Stopp | -44.44 |
| Cloud-Lite | 07.12. 10:00 | EURUSD | LONG | Ausbruch | FOLGEN | 0.62 | 1.08542 | 1.08693 | Ziel | 86.73 |
| Cloud-Lite | 07.12. 10:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.03 | 3819.5 | 3805.08551 | Stopp | -44.44 |
| Cloud-Full | 07.12. 13:30 | EURUSD | LONG | Ruecksetzer | FOLGEN | 0.56 | 1.08731 | 1.08648 | Stopp | -52.52 |
| Cloud-Lite | 07.12. 13:30 | EURUSD | LONG | Ruecksetzer | FOLGEN | 0.56 | 1.08731 | 1.08648 | Stopp | -52.52 |
| Cloud-Full | 07.12. 14:15 | EURUSD | LONG | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.08696 |  | uebersprungen |  |
| Cloud-Lite | 07.12. 14:15 | EURUSD | LONG | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.08696 |  | uebersprungen |  |
| Cloud-Full | 08.12. 13:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3808.19995 | 3797.63027 | Stopp | -43.88 |
| Cloud-Lite | 08.12. 13:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3808.19995 | 3797.63027 | Stopp | -43.88 |
| Cloud-Full | 09.12. 10:15 | XAUUSD | LONG | Ausbruch | FOLGEN | 0.03 | 3805.80005 | 3805.0 | Zeit | -3.6 |
| Cloud-Lite | 09.12. 10:15 | XAUUSD | LONG | Ausbruch | FOLGEN | 0.03 | 3805.80005 | 3805.0 | Zeit | -3.6 |
| Cloud-Full | 09.12. 14:15 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3805.19995 | 3828.08808 | Ziel | 89.95 |
| Cloud-Lite | 09.12. 14:15 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3805.19995 | 3828.08808 | Ziel | 89.95 |
