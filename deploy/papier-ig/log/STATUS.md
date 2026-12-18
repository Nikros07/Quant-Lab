# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 18.12. 10:33 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 10171.89 | +171.89 (+1.72 %) | 500 | 28 (14) | XAUUSD S | 12/4 |
| **Cloud-Lite** | 10179.30 | +179.30 (+1.79 %) | 500 | 28 (14) | XAUUSD S | 12/4 |
| **Cloud-Full-B** | 10220.43 | +220.43 (+2.20 %) | 500 | 14 (8) | XAUUSD S | 6/4 |

![Verlauf der Konten](equity.svg)

## Daten
- XAUUSD: bis 18.12. 10:25 Berlin
- EURUSD: bis 18.12. 10:30 Berlin
- USDJPY: bis 18.12. 10:30 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 10171.89 | 10171.89 | 500 (GRUEN) | 1 | XAUUSD SHORT 0.05 Lot | 12/4 |
| Cloud-Lite | AKTIV | 10179.30 | 10179.30 | 500 (GRUEN) | 1 | XAUUSD SHORT 0.05 Lot | 12/4 |
| Cloud-Full-B | AKTIV | 10220.43 | 10220.43 | 500 (GRUEN) | 1 | XAUUSD SHORT 0.04 Lot | 6/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 18.12. 10:30 | 1.0725 | ROT | LONG | 1.0716 | 1.0742 | 0.55 (ok) |
| EURUSD/Cloud-Full-B | 18.12. 10:30 | 1.0725 | ROT | LONG | 1.0714 | 1.0742 | 0.41 (ok) |
| EURUSD/Cloud-Lite | 18.12. 10:30 | 1.0725 | ROT | LONG | 1.0716 | 1.0742 | 0.55 (ok) |
| USDJPY/Cloud-Full | 18.12. 10:30 | 161.38 | ROT | SHORT | 161.6 | 160.95 | 0.35 (ok) |
| USDJPY/Cloud-Full-B | 18.12. 10:30 | 161.38 | ROT | SHORT | 161.67 | 160.95 | 0.27 (ok) |
| USDJPY/Cloud-Lite | 18.12. 10:30 | 161.38 | ROT | SHORT | 161.6 | 160.95 | 0.35 (ok) |
| XAUUSD/Cloud-Full | 18.12. 10:15 | 3674.4 | BLAU | SHORT | 3684.2 | 3654.8 | 0.05 (ok) |
| XAUUSD/Cloud-Full-B | 18.12. 10:15 | 3674.4 | BLAU | SHORT | 3687.4 | 3654.8 | 0.03 (ok) |
| XAUUSD/Cloud-Lite | 18.12. 10:15 | 3674.4 | BLAU | SHORT | 3684.2 | 3654.8 | 0.05 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 28 | 14 von 28 | 172.16 | 94.96 | -53.90 | 6 |
| Cloud-Lite | 28 | 14 von 28 | 179.57 | 94.96 | -53.90 | 6 |
| Cloud-Full-B | 14 | 8 von 14 | 220.65 | 67.76 | -52.88 | 2 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 18.12. 10:00 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.05 | 3683.19995 |  | offen |  |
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
| 08.12. 13:00 | XAUUSD | LONG | Ruecksetzer | FOLGEN | 0.04 | 3808.2 | 3797.6303 | Stopp | -43.88 |
| 08.12. 10:00 | USDJPY | LONG | Ausbruch | FOLGEN | 0.7 | 160.584 | 160.647 | Zeit | 21.34 |
