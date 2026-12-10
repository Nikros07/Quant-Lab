# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 10.12. 09:28 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

## Daten
- XAUUSD: bis 10.12. 09:20 Berlin
- EURUSD: bis 10.12. 09:25 Berlin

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
| XAUUSD/full | 10.12. 09:15 | 3783.3 | ROT | SHORT | 3800.8 | 3748.3 | 0.02 (ok) |
| XAUUSD/lite | 10.12. 09:15 | 3783.3 | ROT | SHORT | 3800.8 | 3748.3 | 0.02 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 8 | 2 von 8 | -55.01 | 89.95 | -53.76 | 1 |
| Cloud-Lite | 8 | 2 von 8 | -55.01 | 89.95 | -53.76 | 1 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 09.12. 14:15 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3805.2 | 3828.08813 | Ziel | 89.95 |
| 09.12. 10:15 | XAUUSD | LONG | Ausbruch | FOLGEN | 0.03 | 3805.8 | 3805.0 | Zeit | -3.6 |
| 08.12. 13:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3808.2 | 3797.6303 | Stopp | -43.88 |
| 07.12. 14:15 | EURUSD | LONG | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.08696 |  | uebersprungen |  |
| 07.12. 13:30 | EURUSD | LONG | Ruecksetzer | FOLGEN | 0.56 | 1.08731 | 1.08648 | Stopp | -52.52 |
| 07.12. 10:00 | EURUSD | LONG | Ausbruch | FOLGEN | 0.62 | 1.08542 | 1.08693 | Ziel | 86.72 |
| 07.12. 10:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.03 | 3819.5 | 3805.08554 | Stopp | -44.44 |
| 04.12. 10:30 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.58 | 1.0805 | 1.08096 | Zeit | -33.48 |
| 04.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.64 | 1.08038 | 1.08111 | Stopp | -53.76 |
