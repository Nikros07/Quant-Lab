# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 21.12. 14:03 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 10160.71 | +144.37 (+1.44 %) | 480 | 31 (15) | USDJPY S, XAUUSD S | 13/4 |
| **Cloud-Lite** | 10168.12 | +151.78 (+1.52 %) | 480 | 31 (15) | USDJPY S, XAUUSD S | 13/4 |
| **Cloud-Full-B** | 10193.98 | +181.45 (+1.81 %) | 485 | 17 (9) | XAUUSD S, USDJPY S | 7/4 |

![Verlauf der Konten](equity.svg)

## Daten
- XAUUSD: bis 21.12. 13:55 Berlin
- EURUSD: bis 21.12. 14:00 Berlin
- USDJPY: bis 21.12. 14:00 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 10160.71 | 10144.37 | 480 (GRUEN) | 2 | USDJPY SHORT 0.6 Lot, XAUUSD SHORT 0.06 Lot | 13/4 |
| Cloud-Lite | AKTIV | 10168.12 | 10151.78 | 480 (GRUEN) | 2 | USDJPY SHORT 0.6 Lot, XAUUSD SHORT 0.06 Lot | 13/4 |
| Cloud-Full-B | AKTIV | 10193.98 | 10181.45 | 485 (GRUEN) | 2 | XAUUSD SHORT 0.03 Lot, USDJPY SHORT 0.46 Lot | 7/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 21.12. 14:00 | 1.0711 | GELB | LONG | 1.0703 | 1.0727 | 0.59 (ok) |
| EURUSD/Cloud-Full-B | 21.12. 14:00 | 1.0711 | GELB | LONG | 1.0701 | 1.0727 | 0.45 (ok) |
| EURUSD/Cloud-Lite | 21.12. 14:00 | 1.0711 | GELB | LONG | 1.0703 | 1.0727 | 0.59 (ok) |
| USDJPY/Cloud-Full | 21.12. 14:00 | 161.6 | BLAU | SHORT | 161.72 | 161.36 | 0.63 (ok) |
| USDJPY/Cloud-Full-B | 21.12. 14:00 | 161.6 | BLAU | SHORT | 161.76 | 161.36 | 0.48 (ok) |
| USDJPY/Cloud-Lite | 21.12. 14:00 | 161.6 | BLAU | SHORT | 161.72 | 161.36 | 0.63 (ok) |
| XAUUSD/Cloud-Full | 21.12. 13:45 | 3653.3 | BLAU | SHORT | 3661.3 | 3637.3 | 0.06 (ok) |
| XAUUSD/Cloud-Full-B | 21.12. 13:45 | 3653.3 | BLAU | SHORT | 3664 | 3637.3 | 0.04 (ok) |
| XAUUSD/Cloud-Lite | 21.12. 13:45 | 3653.3 | BLAU | SHORT | 3661.3 | 3637.3 | 0.06 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 31 | 15 von 31 | 164.02 | 94.96 | -53.90 | 8 |
| Cloud-Lite | 31 | 15 von 31 | 171.43 | 94.96 | -53.90 | 8 |
| Cloud-Full-B | 17 | 9 von 17 | 196.44 | 69.30 | -52.88 | 3 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 21.12. 13:30 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.06 | 3655.8999 |  | offen |  |
| 21.12. 10:45 | USDJPY | SHORT | Ruecksetzer | FOLGEN | 0.6 | 161.556 |  | offen |  |
| 18.12. 14:30 | EURUSD | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.07101 |  | uebersprungen |  |
| 18.12. 14:30 | XAUUSD | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 3668.5 |  | uebersprungen |  |
| 18.12. 11:30 | EURUSD | LONG | Ruecksetzer | FOLGEN | 0.54 | 1.0725 | 1.07164 | Stopp | -52.57 |
| 18.12. 11:15 | XAUUSD | SHORT | Ruecksetzer | FOLGEN | 0.04 | 3663.7 | 3673.8489 | Stopp | -42.2 |
| 18.12. 10:00 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.05 | 3683.2 | 3665.47406 | Ziel | 86.63 |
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
