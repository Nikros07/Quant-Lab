# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 14.12. 14:33 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 9905.04 | -130.86 (-1.31 %) | 588 | 19 (8) | USDJPY L | 8/4 |
| **Cloud-Lite** | 9863.78 | -136.22 (-1.36 %) | 583 | 20 (8) | - | 8/4 |
| **Cloud-Full-B** | 10085.20 | +85.20 (+0.85 %) | 580 | 6 (3) | - | 2/4 |

![Verlauf der Konten](equity.svg)

## Daten
- XAUUSD: bis 14.12. 14:25 Berlin
- EURUSD: bis 14.12. 14:30 Berlin
- USDJPY: bis 14.12. 14:30 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9905.04 | 9869.14 | 588 (GRUEN) | 3 | USDJPY LONG 0.83 Lot | 8/4 |
| Cloud-Lite | AKTIV | 9863.78 | 9863.78 | 583 (GRUEN) | 3 | - | 8/4 |
| Cloud-Full-B | AKTIV | 10085.20 | 10085.20 | 580 (GRUEN) | 3 | - | 2/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 14.12. 14:30 | 1.0757 | BLAU | SHORT | 1.0764 | 1.0744 | 0.7 (ok) |
| EURUSD/Cloud-Full-B | 14.12. 14:30 | 1.0757 | BLAU | SHORT | 1.0766 | 1.0744 | 0.53 (ok) |
| EURUSD/Cloud-Lite | 14.12. 14:30 | 1.0757 | BLAU | SHORT | 1.0764 | 1.0744 | 0.7 (ok) |
| USDJPY/Cloud-Full | 14.12. 14:30 | 161.83 | BLAU | LONG | 161.74 | 162.02 | 0.8 (ok) |
| USDJPY/Cloud-Full-B | 14.12. 14:30 | 161.83 | BLAU | LONG | 161.71 | 162.02 | 0.61 (ok) |
| USDJPY/Cloud-Lite | 14.12. 14:30 | 161.83 | BLAU | LONG | 161.74 | 162.02 | 0.8 (ok) |
| XAUUSD/Cloud-Full | 14.12. 14:15 | 3718.4 | ROT | SHORT | 3731.3 | 3692.6 | 0.03 (ok) |
| XAUUSD/Cloud-Full-B | 14.12. 14:15 | 3718.4 | ROT | SHORT | 3735.6 | 3692.6 | 0.02 (ok) |
| XAUUSD/Cloud-Lite | 14.12. 14:15 | 3718.4 | ROT | SHORT | 3731.3 | 3692.6 | 0.03 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 19 | 8 von 19 | -90.80 | 89.95 | -53.76 | 5 |
| Cloud-Lite | 20 | 8 von 20 | -136.21 | 89.95 | -53.76 | 5 |
| Cloud-Full-B | 6 | 3 von 6 | 85.21 | 67.76 | -50.85 | 2 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 14.12. 14:15 | EURUSD | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.07585 |  | uebersprungen |  |
| 14.12. 13:45 | USDJPY | LONG | Ruecksetzer | FOLGEN | 0.83 | 161.901 |  | offen |  |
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
| 07.12. 09:45 | USDJPY | SHORT | Ausbruch | FOLGEN | 0.55 | 160.44 | 160.38699 | Zeit | 13.37 |
| 04.12. 10:30 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.58 | 1.0805 | 1.08096 | Zeit | -33.48 |
| 04.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.64 | 1.08038 | 1.08111 | Stopp | -53.76 |
| 04.12. 09:45 | USDJPY | LONG | Ausbruch | FOLGEN | 0.55 | 161.054 | 161.047 | Zeit | -7.19 |
| 03.12. 12:00 | USDJPY | SHORT | Ruecksetzer | FOLGEN | 0.41 | 160.439 | 160.6231 | Stopp | -50.57 |
