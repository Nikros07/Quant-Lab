# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 30.12. 12:03 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 9952.51 | -56.91 (-0.57 %) | 487 | 43 (18) | XAUUSD S, EURUSD S | 19/4 |
| **Cloud-Lite** | 9959.92 | -49.50 (-0.50 %) | 487 | 43 (18) | XAUUSD S, EURUSD S | 19/4 |
| **Cloud-Full-B** | 9857.42 | -160.28 (-1.60 %) | 477 | 30 (12) | XAUUSD S, EURUSD S, USDJPY S | 13/4 |
| **Muenze-1** | 9674.40 | -325.60 (-3.26 %) | 500 | 9 (1) | - | 3/4 |
| **Muenze-2** | 10337.08 | +337.08 (+3.37 %) | 500 | 9 (7) | - | 3/4 |

![Verlauf der Konten](equity.svg)

## Varianten im Hintergrund

13 Varianten laufen mit; hier nur die Top 2 (erst ab 30 Trades, Wechsel hoechstens einmal je Woche). Alle: RANGLISTE.md.

Noch keine Top 2: Noch zu wenige Trades: Top 2 gibt es ab 30 abgeschlossenen Trades je Variante. (meiste Trades bei einer Variante: 11).

Vergleich Muenzwurf (Zufalls-Einstiege, gleiche Stop/Ziel-Regeln): Muenze-1: 9 Trades, Mittel-R -0.72; Muenze-2: 9 Trades, Mittel-R +0.75

## Daten
- XAUUSD: bis 30.12. 11:55 Berlin
- EURUSD: bis 30.12. 12:00 Berlin
- USDJPY: bis 30.12. 12:00 Berlin
- **Luecken XAUUSD:** 2 (Handelszeit 07-17 UTC), zuletzt 25.12. 08:00 bis 25.12. 18:00 Berlin
- **Luecken EURUSD:** 2 (Handelszeit 07-17 UTC), zuletzt 25.12. 08:50 bis 25.12. 18:00 Berlin
- **Luecken USDJPY:** 1 (Handelszeit 07-17 UTC), zuletzt 25.12. 09:20 bis 25.12. 18:00 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9952.51 | 9943.09 | 487 (GRUEN) | 2 | XAUUSD SHORT 0.05 Lot, EURUSD SHORT 0.66 Lot | 19/4 |
| Cloud-Lite | AKTIV | 9959.92 | 9950.50 | 487 (GRUEN) | 2 | XAUUSD SHORT 0.05 Lot, EURUSD SHORT 0.66 Lot | 19/4 |
| Cloud-Full-B | AKTIV | 9857.42 | 9839.72 | 477 (GRUEN) | 3 | XAUUSD SHORT 0.04 Lot, EURUSD SHORT 0.53 Lot, USDJPY SHORT 0.52 Lot | 13/4 |
| Muenze-1 | AKTIV | 9674.40 | 9674.40 | 500 (GRUEN) | 0 | - | 3/4 |
| Muenze-2 | AKTIV | 10337.08 | 10337.08 | 500 (GRUEN) | 0 | - | 3/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 30.12. 12:00 | 1.0615 | BLAU | SHORT | 1.0621 | 1.0601 | 0.7 (ok) |
| EURUSD/Cloud-Full-B | 30.12. 12:00 | 1.0615 | BLAU | SHORT | 1.0623 | 1.0601 | 0.54 (ok) |
| EURUSD/Cloud-Lite | 30.12. 12:00 | 1.0615 | BLAU | SHORT | 1.0621 | 1.0601 | 0.7 (ok) |
| EURUSD/Muenze-1 | 30.12. 12:00 | 1.0615 | ROT | SHORT | 1.0621 | 1.0601 | 0.7 (ok) |
| EURUSD/Muenze-2 | 30.12. 12:00 | 1.0615 | ROT | SHORT | 1.0621 | 1.0601 | 0.7 (ok) |
| USDJPY/Cloud-Full | 30.12. 12:00 | 162.48 | ROT | SHORT | 162.59 | 162.26 | 0.68 (ok) |
| USDJPY/Cloud-Full-B | 30.12. 12:00 | 162.48 | BLAU | SHORT | 162.63 | 162.26 | 0.51 (ok) |
| USDJPY/Cloud-Lite | 30.12. 12:00 | 162.48 | ROT | SHORT | 162.59 | 162.26 | 0.68 (ok) |
| USDJPY/Muenze-1 | 30.12. 12:00 | 162.48 | ROT | SHORT | 162.59 | 162.26 | 0.68 (ok) |
| USDJPY/Muenze-2 | 30.12. 12:00 | 162.48 | ROT | SHORT | 162.59 | 162.26 | 0.68 (ok) |
| XAUUSD/Cloud-Full | 30.12. 11:45 | 3560.9 | BLAU | SHORT | 3568.2 | 3546.4 | 0.06 (ok) |
| XAUUSD/Cloud-Full-B | 30.12. 11:45 | 3560.9 | BLAU | SHORT | 3570.6 | 3546.4 | 0.05 (ok) |
| XAUUSD/Cloud-Lite | 30.12. 11:45 | 3560.9 | BLAU | SHORT | 3568.2 | 3546.4 | 0.06 (ok) |
| XAUUSD/Muenze-1 | 30.12. 11:45 | 3560.9 | GELB | SHORT | 3568.2 | 3546.4 | 0.06 (ok) |
| XAUUSD/Muenze-2 | 30.12. 11:45 | 3560.9 | GELB | SHORT | 3568.2 | 3546.4 | 0.06 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 43 | 18 von 43 | -43.94 | 94.96 | -53.97 | 10 |
| Cloud-Lite | 43 | 18 von 43 | -36.53 | 94.96 | -53.97 | 10 |
| Cloud-Full-B | 30 | 12 von 30 | -137.09 | 69.30 | -53.26 | 4 |
| Muenze-1 | 9 | 1 von 9 | -325.59 | 80.58 | -55.48 | 0 |
| Muenze-2 | 9 | 7 von 9 | 337.07 | 90.32 | -53.84 | 2 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 30.12. 10:00 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.66 | 1.06135 |  | offen |  |
| 30.12. 09:45 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.05 | 3566.30005 |  | offen |  |
| 29.12. 10:30 | USDJPY | LONG | Ausbruch | FOLGEN | 0.76 | 162.724 | 162.73599 | Zeit | -1.0 |
| 28.12. 13:30 | XAUUSD | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Verlust-Trades) | 0 | 3606.0 |  | uebersprungen |  |
| 28.12. 10:30 | USDJPY | LONG | Ausbruch | FOLGEN | 0.51 | 162.856 | 162.70706 | Stopp | -51.12 |
| 28.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.52 | 1.06758 | 1.06847 | Stopp | -52.24 |
| 24.12. 13:00 | USDJPY | LONG | Ruecksetzer | FOLGEN | 1.1 | 161.95399 | 161.88866 | Stopp | -53.97 |
| 24.12. 12:30 | EURUSD | LONG | Ruecksetzer | FOLGEN | 0.76 | 1.06895 | 1.07015 | Ziel | 82.77 |
| 23.12. 14:15 | USDJPY | LONG | Ruecksetzer | FOLGEN | 1.03 | 161.782 | 161.92164 | Ziel | 79.86 |
| 23.12. 10:00 | USDJPY | LONG | Ruecksetzer | FOLGEN | 0.92 | 161.759 | 161.75301 | Zeit | -11.42 |
| 22.12. 11:00 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.04 | 3603.5 | 3601.3999 | Zeit | 6.8 |
| 22.12. 10:15 | EURUSD | LONG | Ausbruch | FOLGEN | 0.6 | 1.07181 | 1.07103 | Stopp | -53.3 |
| 22.12. 10:00 | USDJPY | SHORT | Ausbruch | FOLGEN | 0.59 | 161.425 | 161.55188 | Stopp | -51.48 |
| 21.12. 14:30 | XAUUSD | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Verlust-Trades) | 0 | 3657.8 |  | uebersprungen |  |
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
