# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 10.12. 09:36 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 9975.23 | -24.77 (-0.25 %) | 500 | 12 (5) | - | 5/4 |
| **Cloud-Lite** | 9975.23 | -24.77 (-0.25 %) | 500 | 12 (5) | - | 5/4 |
| **Cloud-Full-B** | 10000.00 | +0.00 (+0.00 %) | 500 | 0 (0) | - | 0/4 |

![Verlauf der Konten](equity.svg)

## Daten
- XAUUSD: bis 10.12. 09:30 Berlin
- EURUSD: bis 10.12. 09:35 Berlin
- USDJPY: bis 10.12. 09:35 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9975.23 | 9975.23 | 500 (GRUEN) | 0 | - | 5/4 |
| Cloud-Lite | AKTIV | 9975.23 | 9975.23 | 500 (GRUEN) | 0 | - | 5/4 |
| Cloud-Full-B | AKTIV | 10000.00 | 10000.00 | 500 (GRUEN) | 0 | - | 0/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 10.12. 09:30 | 1.0857 | ROT | SHORT | 1.0866 | 1.0837 | 0.49 (ok) |
| EURUSD/Cloud-Full-B | 10.12. 09:30 | 1.0857 | BLAU | SHORT | 1.0869 | 1.0837 | 0.37 (ok) |
| EURUSD/Cloud-Lite | 10.12. 09:30 | 1.0857 | ROT | SHORT | 1.0866 | 1.0837 | 0.49 (ok) |
| USDJPY/Cloud-Full | 10.12. 09:30 | 161.12 | ROT | LONG | 160.98 | 161.38 | 0.56 (ok) |
| USDJPY/Cloud-Full-B | 10.12. 09:30 | 161.12 | ROT | LONG | 160.94 | 161.38 | 0.43 (ok) |
| USDJPY/Cloud-Lite | 10.12. 09:30 | 161.12 | ROT | LONG | 160.98 | 161.38 | 0.56 (ok) |
| XAUUSD/Cloud-Full | 10.12. 09:30 | 3787.3 | ROT | SHORT | 3804.7 | 3752.6 | 0.02 (ok) |
| XAUUSD/Cloud-Full-B | 10.12. 09:30 | 3787.3 | ROT | SHORT | 3810.4 | 3752.6 | 0.02 (ok) |
| XAUUSD/Cloud-Lite | 10.12. 09:30 | 3787.3 | ROT | SHORT | 3804.7 | 3752.6 | 0.02 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 12 | 5 von 12 | -24.77 | 89.95 | -53.76 | 3 |
| Cloud-Lite | 12 | 5 von 12 | -24.77 | 89.95 | -53.76 | 3 |
| Cloud-Full-B | 0 | - | 0.00 | - | - | 0 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 09.12. 14:15 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3805.2 | 3828.08813 | Ziel | 89.95 |
| 09.12. 10:45 | USDJPY | LONG | Ruecksetzer | FOLGEN | 0.64 | 161.22 | 161.23599 | Zeit | 0.77 |
| 09.12. 10:15 | XAUUSD | LONG | Ausbruch | FOLGEN | 0.03 | 3805.8 | 3805.0 | Zeit | -3.6 |
| 08.12. 13:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3808.2 | 3797.6303 | Stopp | -43.88 |
| 08.12. 10:00 | USDJPY | LONG | Ausbruch | FOLGEN | 0.7 | 160.584 | 160.647 | Zeit | 21.34 |
| 07.12. 14:30 | USDJPY | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 160.403 |  | uebersprungen |  |
| 07.12. 14:15 | EURUSD | LONG | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.08696 |  | uebersprungen |  |
| 07.12. 13:30 | EURUSD | LONG | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.08731 |  | uebersprungen |  |
| 07.12. 10:00 | EURUSD | LONG | Ausbruch | FOLGEN | 0.62 | 1.08542 | 1.08693 | Ziel | 86.72 |
| 07.12. 10:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.03 | 3819.5 | 3805.08554 | Stopp | -44.44 |
| 07.12. 09:45 | USDJPY | SHORT | Ausbruch | FOLGEN | 0.55 | 160.44 | 160.38699 | Zeit | 13.37 |
| 04.12. 10:30 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.58 | 1.0805 | 1.08096 | Zeit | -33.48 |
| 04.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.64 | 1.08038 | 1.08111 | Stopp | -53.76 |
| 04.12. 09:45 | USDJPY | LONG | Ausbruch | FOLGEN | 0.55 | 161.054 | 161.047 | Zeit | -7.19 |
| 03.12. 12:00 | USDJPY | SHORT | Ruecksetzer | FOLGEN | 0.41 | 160.439 | 160.62309 | Stopp | -50.57 |
