# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 07.12. 19:40 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Gold kommt als Futures-Kurs (GC=F, ein fester Aufschlag zum OANDA-Spot), Forex ohne Volumen (VWAP zeitgewichtet).

## Daten
- XAUUSD: bis 07.12. 19:35 Berlin
- EURUSD: bis 07.12. 19:35 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9901.97 | 9901.97 | 489 (GRUEN) | 3 | - | 2/4 |
| Cloud-Lite | AKTIV | 9901.97 | 9901.97 | 489 (GRUEN) | 3 | - | 2/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Variante | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/full | 07.12. 19:30 | 1.0877 | ROT | - |  |  | 0.63 (ok) |
| EURUSD/lite | 07.12. 19:30 | 1.0877 | ROT | - |  |  | 0.63 (ok) |
| XAUUSD/full | 07.12. 19:30 | 3784.9 | ROT | - |  |  | 0.03 (ok) |
| XAUUSD/lite | 07.12. 19:30 | 3784.9 | ROT | - |  |  | 0.03 (ok) |

## Trades der letzten Tage

| Konto | Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|---|
| Cloud-Full | 07.12. 10:00 | EURUSD | LONG | Ausbruch | FOLGEN | 0.62 | 1.08542 | 1.08693 | Ziel | 86.73 |
| Cloud-Full | 07.12. 10:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.03 | 3819.5 | 3804.90055 | Stopp | -45.0 |
| Cloud-Lite | 07.12. 10:00 | EURUSD | LONG | Ausbruch | FOLGEN | 0.62 | 1.08542 | 1.08693 | Ziel | 86.73 |
| Cloud-Lite | 07.12. 10:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.03 | 3819.5 | 3804.90055 | Stopp | -45.0 |
| Cloud-Full | 07.12. 13:30 | EURUSD | LONG | Ruecksetzer | FOLGEN | 0.56 | 1.08731 | 1.08648 | Stopp | -52.52 |
| Cloud-Lite | 07.12. 13:30 | EURUSD | LONG | Ruecksetzer | FOLGEN | 0.56 | 1.08731 | 1.08648 | Stopp | -52.52 |
| Cloud-Full | 07.12. 14:15 | EURUSD | LONG | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.08696 |  | uebersprungen |  |
| Cloud-Lite | 07.12. 14:15 | EURUSD | LONG | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.08696 |  | uebersprungen |  |
