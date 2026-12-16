# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 16.12. 15:33 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 9999.33 | -0.67 (-0.01 %) | 612 | 24 (11) | XAUUSD S | 10/4 |
| **Cloud-Lite** | 10006.74 | +6.74 (+0.07 %) | 612 | 24 (11) | XAUUSD S | 10/4 |
| **Cloud-Full-B** | 10174.47 | +174.47 (+1.74 %) | 630 | 11 (6) | XAUUSD S | 4/4 |

![Verlauf der Konten](equity.svg)

## Daten
- XAUUSD: bis 16.12. 15:25 Berlin
- EURUSD: bis 16.12. 15:30 Berlin
- USDJPY: bis 16.12. 15:30 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9999.33 | 9999.33 | 612 (GRUEN) | 3 | XAUUSD SHORT 0.03 Lot | 10/4 |
| Cloud-Lite | AKTIV | 10006.74 | 10006.74 | 612 (GRUEN) | 3 | XAUUSD SHORT 0.03 Lot | 10/4 |
| Cloud-Full-B | AKTIV | 10174.47 | 10174.47 | 630 (GRUEN) | 3 | XAUUSD SHORT 0.02 Lot | 4/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 16.12. 15:30 | 1.0714 | ROT | SHORT | 1.0722 | 1.0697 | 0.56 (ok) |
| EURUSD/Cloud-Full-B | 16.12. 15:30 | 1.0714 | ROT | SHORT | 1.0725 | 1.0697 | 0.43 (ok) |
| EURUSD/Cloud-Lite | 16.12. 15:30 | 1.0714 | ROT | SHORT | 1.0722 | 1.0697 | 0.56 (ok) |
| USDJPY/Cloud-Full | 16.12. 15:30 | 161.92 | ROT | SHORT | 162.04 | 161.68 | 0.64 (ok) |
| USDJPY/Cloud-Full-B | 16.12. 15:30 | 161.92 | ROT | SHORT | 162.08 | 161.68 | 0.49 (ok) |
| USDJPY/Cloud-Lite | 16.12. 15:30 | 161.92 | ROT | SHORT | 162.04 | 161.68 | 0.64 (ok) |
| XAUUSD/Cloud-Full | 16.12. 15:15 | 3655.4 | BLAU | SHORT | 3669.8 | 3626.7 | 0.03 (ok) |
| XAUUSD/Cloud-Full-B | 16.12. 15:15 | 3655.4 | BLAU | SHORT | 3674.5 | 3626.7 | 0.02 (ok) |
| XAUUSD/Cloud-Lite | 16.12. 15:15 | 3655.4 | BLAU | SHORT | 3669.8 | 3626.7 | 0.03 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 24 | 11 von 24 | -0.50 | 89.95 | -53.90 | 5 |
| Cloud-Lite | 24 | 11 von 24 | 6.91 | 89.95 | -53.90 | 5 |
| Cloud-Full-B | 11 | 6 von 11 | 174.59 | 67.76 | -52.88 | 2 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 16.12. 14:15 | XAUUSD | SHORT | Ruecksetzer | FOLGEN | 0.03 | 3661.0 |  | offen |  |
| 16.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.69 | 1.07216 | 1.07082 | Ziel | 84.44 |
| 16.12. 09:45 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.04 | 3686.5 | 3679.19995 | Zeit | 27.6 |
| 15.12. 11:15 | USDJPY | LONG | Ausbruch | FOLGEN | 0.79 | 161.894 | 162.08245 | Ziel | 84.98 |
| 15.12. 10:15 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.72 | 1.07388 | 1.07452 | Stopp | -53.9 |
| 14.12. 14:15 | EURUSD | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.07585 |  | uebersprungen |  |
| 14.12. 13:45 | USDJPY | LONG | Ruecksetzer | FOLGEN | 0.83 | 161.901 | 161.81211 | Stopp | -52.82 |
| 14.12. 11:30 | XAUUSD | SHORT | Ausbruch | UEBERSPRUNGEN (Groesse: Stop zu weit) | 0 | 3702.1001 |  | uebersprungen |  |
| 14.12. 10:15 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.63 | 1.07654 | 1.07573 | Zeit | 44.14 |
| 14.12. 09:45 | USDJPY | LONG | Ausbruch | FOLGEN | 0.82 | 161.78101 | 161.96123 | Ziel | 84.11 |
| 11.12. 11:00 | EURUSD | LONG | Ausbruch | FOLGEN | 0.47 | 1.08401 | 1.08302 | Stopp | -51.83 |
| 11.12. 10:30 | USDJPY | SHORT | Ruecksetzer | FOLGEN | 0.48 | 161.032 | 161.19114 | Stopp | -51.57 |
| 10.12. 14:00 | USDJPY | LONG | Ruecksetzer | FOLGEN | 0.69 | 161.20399 | 161.09686 | Stopp | -51.91 |
| 10.12. 13:30 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.03 | 3809.8999 | 3794.72281 | Stopp | -46.73 |
| 10.12. 10:00 | USDJPY | LONG | Ruecksetzer | FOLGEN | 0.57 | 161.174 | 161.21001 | Zeit | 7.76 |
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
