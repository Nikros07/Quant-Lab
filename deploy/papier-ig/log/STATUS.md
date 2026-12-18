# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 18.12. 12:18 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 10255.87 | +229.42 (+2.29 %) | 557 | 29 (15) | XAUUSD S, EURUSD L | 12/4 |
| **Cloud-Lite** | 10263.28 | +236.83 (+2.37 %) | 557 | 29 (15) | XAUUSD S, EURUSD L | 12/4 |
| **Cloud-Full-B** | 10287.73 | +267.65 (+2.68 %) | 547 | 15 (9) | XAUUSD S, EURUSD L | 6/4 |

![Verlauf der Konten](equity.svg)

## Daten
- XAUUSD: bis 18.12. 12:10 Berlin
- EURUSD: bis 18.12. 12:15 Berlin
- USDJPY: bis 18.12. 12:15 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 10255.87 | 10229.42 | 557 (GRUEN) | 3 | XAUUSD SHORT 0.04 Lot, EURUSD LONG 0.54 Lot | 12/4 |
| Cloud-Lite | AKTIV | 10263.28 | 10236.83 | 557 (GRUEN) | 3 | XAUUSD SHORT 0.04 Lot, EURUSD LONG 0.54 Lot | 12/4 |
| Cloud-Full-B | AKTIV | 10287.73 | 10267.65 | 547 (GRUEN) | 3 | XAUUSD SHORT 0.03 Lot, EURUSD LONG 0.41 Lot | 6/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 18.12. 12:15 | 1.072 | BLAU | SHORT | 1.0728 | 1.0704 | 0.58 (ok) |
| EURUSD/Cloud-Full-B | 18.12. 12:15 | 1.072 | BLAU | SHORT | 1.0731 | 1.0704 | 0.44 (ok) |
| EURUSD/Cloud-Lite | 18.12. 12:15 | 1.072 | BLAU | SHORT | 1.0728 | 1.0704 | 0.58 (ok) |
| USDJPY/Cloud-Full | 18.12. 12:15 | 161.49 | ROT | SHORT | 161.67 | 161.13 | 0.42 (ok) |
| USDJPY/Cloud-Full-B | 18.12. 12:15 | 161.49 | ROT | SHORT | 161.73 | 161.13 | 0.32 (ok) |
| USDJPY/Cloud-Lite | 18.12. 12:15 | 161.49 | ROT | SHORT | 161.67 | 161.13 | 0.42 (ok) |
| XAUUSD/Cloud-Full | 18.12. 12:00 | 3671.5 | BLAU | SHORT | 3681.4 | 3651.7 | 0.05 (ok) |
| XAUUSD/Cloud-Full-B | 18.12. 12:00 | 3671.5 | BLAU | SHORT | 3684.7 | 3651.7 | 0.03 (ok) |
| XAUUSD/Cloud-Lite | 18.12. 12:00 | 3671.5 | BLAU | SHORT | 3681.4 | 3651.7 | 0.05 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 29 | 15 von 29 | 258.79 | 94.96 | -53.90 | 6 |
| Cloud-Lite | 29 | 15 von 29 | 266.20 | 94.96 | -53.90 | 6 |
| Cloud-Full-B | 15 | 9 von 15 | 289.95 | 69.30 | -52.88 | 2 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 18.12. 11:30 | EURUSD | LONG | Ruecksetzer | FOLGEN | 0.54 | 1.0725 |  | offen |  |
| 18.12. 11:15 | XAUUSD | SHORT | Ruecksetzer | FOLGEN | 0.04 | 3663.69995 |  | offen |  |
| 18.12. 10:00 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.05 | 3683.19995 | 3665.47402 | Ziel | 86.63 |
| 17.12. 14:30 | XAUUSD | LONG | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 3709.0 |  | uebersprungen |  |
| 17.12. 13:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.05 | 3697.3999 | 3716.79254 | Ziel | 94.96 |
| 17.12. 11:15 | USDJPY | SHORT | Ruecksetzer | FOLGEN | 0.77 | 161.925 | 161.73355 | Ziel | 84.44 |
| 17.12. 10:30 | XAUUSD | LONG | Ausbruch | FOLGEN | 0.04 | 3702.6001 | 3692.08895 | Stopp | -43.64 |
| 16.12. 14:15 | XAUUSD | SHORT | Ruecksetzer | FOLGEN | 0.03 | 3661.0 | 3648.3 | Zeit | 36.9 |
| 16.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.69 | 1.07216 | 1.07082 | Ziel | 84.44 |
| 16.12. 09:45 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.04 | 3686.5 | 3679.2 | Zeit | 27.6 |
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
