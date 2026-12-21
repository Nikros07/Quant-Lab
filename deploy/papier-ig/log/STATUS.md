# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 21.12. 15:18 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 10061.15 | +61.15 (+0.61 %) | 397 | 33 (15) | - | 13/4 |
| **Cloud-Lite** | 10068.56 | +68.56 (+0.69 %) | 397 | 33 (15) | - | 13/4 |
| **Cloud-Full-B** | 10144.74 | +144.74 (+1.45 %) | 448 | 18 (9) | XAUUSD S | 7/4 |

![Verlauf der Konten](equity.svg)

## Daten
- XAUUSD: bis 21.12. 15:10 Berlin
- EURUSD: bis 21.12. 15:15 Berlin
- USDJPY: bis 21.12. 15:15 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 10061.15 | 10061.15 | 397 (GRUEN) | 2 | - | 13/4 |
| Cloud-Lite | AKTIV | 10068.56 | 10068.56 | 397 (GRUEN) | 2 | - | 13/4 |
| Cloud-Full-B | AKTIV | 10144.74 | 10144.74 | 448 (GRUEN) | 2 | XAUUSD SHORT 0.03 Lot | 7/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 21.12. 15:15 | 1.0711 | ROT | LONG | 1.0703 | 1.0728 | 0.55 (ok) |
| EURUSD/Cloud-Full-B | 21.12. 15:15 | 1.0711 | ROT | LONG | 1.07 | 1.0728 | 0.42 (ok) |
| EURUSD/Cloud-Lite | 21.12. 15:15 | 1.0711 | ROT | LONG | 1.0703 | 1.0728 | 0.55 (ok) |
| USDJPY/Cloud-Full | 21.12. 15:15 | 161.76 | ROT | LONG | 161.65 | 161.99 | 0.66 (ok) |
| USDJPY/Cloud-Full-B | 21.12. 15:15 | 161.76 | ROT | LONG | 161.61 | 161.99 | 0.5 (ok) |
| USDJPY/Cloud-Lite | 21.12. 15:15 | 161.76 | ROT | LONG | 161.65 | 161.99 | 0.66 (ok) |
| XAUUSD/Cloud-Full | 21.12. 15:00 | 3644.9 | BLAU | SHORT | 3654.2 | 3626.2 | 0.05 (ok) |
| XAUUSD/Cloud-Full-B | 21.12. 15:00 | 3644.9 | BLAU | SHORT | 3657.3 | 3626.2 | 0.04 (ok) |
| XAUUSD/Cloud-Lite | 21.12. 15:00 | 3644.9 | BLAU | SHORT | 3654.2 | 3626.2 | 0.05 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 33 | 15 von 33 | 61.16 | 94.96 | -53.90 | 9 |
| Cloud-Lite | 33 | 15 von 33 | 68.57 | 94.96 | -53.90 | 9 |
| Cloud-Full-B | 18 | 9 von 18 | 144.91 | 69.30 | -52.88 | 3 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 21.12. 14:30 | XAUUSD | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Verlust-Trades) | 0 | 3657.80005 |  | uebersprungen |  |
| 21.12. 13:30 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.06 | 3655.8999 | 3664.02129 | Stopp | -51.13 |
| 21.12. 10:45 | USDJPY | SHORT | Ruecksetzer | FOLGEN | 0.6 | 161.556 | 161.68131 | Stopp | -51.73 |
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
