# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 31.12. 11:48 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 10000.56 | -0.44 (-0.00 %) | 495 | 46 (20) | USDJPY L | 20/4 |
| **Cloud-Lite** | 10007.97 | +6.97 (+0.07 %) | 495 | 46 (20) | USDJPY L | 20/4 |
| **Cloud-Full-B** | 9942.93 | -57.84 (-0.58 %) | 496 | 33 (14) | XAUUSD L, USDJPY L | 14/4 |
| **Muenze-1** | 9617.78 | -405.20 (-4.05 %) | 420 | 10 (1) | USDJPY S, XAUUSD S | 4/4 |
| **Muenze-2** | 10337.08 | +337.08 (+3.37 %) | 500 | 9 (7) | - | 3/4 |

![Verlauf der Konten](equity.svg)

## Varianten im Hintergrund

13 Varianten laufen mit; hier nur die Top 2 (erst ab 30 Trades, Wechsel hoechstens einmal je Woche). Alle: RANGLISTE.md.

Noch keine Top 2: Noch zu wenige Trades: Top 2 gibt es ab 30 abgeschlossenen Trades je Variante. (meiste Trades bei einer Variante: 15).

Vergleich Muenzwurf (Zufalls-Einstiege, gleiche Stop/Ziel-Regeln): Muenze-1: 10 Trades, Mittel-R -0.76; Muenze-2: 9 Trades, Mittel-R +0.75

## Daten
- XAUUSD: bis 31.12. 11:05 Berlin
- EURUSD: bis 31.12. 11:45 Berlin
- USDJPY: bis 31.12. 11:45 Berlin
- **Luecken XAUUSD:** 3 (Handelszeit 07-17 UTC), zuletzt 31.12. 11:05 bis 31.12. 11:45 Berlin
- **Luecken EURUSD:** 2 (Handelszeit 07-17 UTC), zuletzt 25.12. 08:50 bis 25.12. 18:00 Berlin
- **Luecken USDJPY:** 1 (Handelszeit 07-17 UTC), zuletzt 25.12. 09:20 bis 25.12. 18:00 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 10000.56 | 9999.56 | 495 (GRUEN) | 1 | USDJPY LONG 0.81 Lot | 20/4 |
| Cloud-Lite | AKTIV | 10007.97 | 10006.97 | 495 (GRUEN) | 1 | USDJPY LONG 0.81 Lot | 20/4 |
| Cloud-Full-B | AKTIV | 9942.93 | 9942.16 | 496 (GRUEN) | 2 | XAUUSD LONG 0.03 Lot, USDJPY LONG 0.62 Lot | 14/4 |
| Muenze-1 | AKTIV | 9617.78 | 9594.80 | 420 (GRUEN) | 3 | USDJPY SHORT 0.83 Lot, XAUUSD SHORT 0.04 Lot | 4/4 |
| Muenze-2 | AKTIV | 10337.08 | 10337.08 | 500 (GRUEN) | 0 | - | 3/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 31.12. 11:45 | 1.0602 | ROT | SHORT | 1.0612 | 1.0583 | 0.49 (ok) |
| EURUSD/Cloud-Full-B | 31.12. 11:45 | 1.0602 | ROT | SHORT | 1.0615 | 1.0583 | 0.37 (ok) |
| EURUSD/Cloud-Lite | 31.12. 11:45 | 1.0602 | ROT | SHORT | 1.0612 | 1.0583 | 0.49 (ok) |
| EURUSD/Muenze-1 | 31.12. 11:45 | 1.0602 | ROT | SHORT | 1.0612 | 1.0583 | 0.49 (ok) |
| EURUSD/Muenze-2 | 31.12. 11:45 | 1.0602 | ROT | SHORT | 1.0612 | 1.0583 | 0.49 (ok) |
| USDJPY/Cloud-Full | 31.12. 11:45 | 162.52 | BLAU | LONG | 162.44 | 162.69 | 0.86 (ok) |
| USDJPY/Cloud-Full-B | 31.12. 11:45 | 162.52 | BLAU | LONG | 162.41 | 162.69 | 0.66 (ok) |
| USDJPY/Cloud-Lite | 31.12. 11:45 | 162.52 | BLAU | LONG | 162.44 | 162.69 | 0.86 (ok) |
| USDJPY/Muenze-1 | 31.12. 11:45 | 162.52 | BLAU | LONG | 162.44 | 162.69 | 0.86 (ok) |
| USDJPY/Muenze-2 | 31.12. 11:45 | 162.52 | GELB | LONG | 162.44 | 162.69 | 0.86 (ok) |
| XAUUSD/Cloud-Full | 31.12. 11:00 | 3577.3 | ROT | LONG | 3566.2 | 3599.5 | 0.04 (ok) |
| XAUUSD/Cloud-Full-B | 31.12. 11:00 | 3577.3 | BLAU | LONG | 3562.5 | 3599.5 | 0.03 (ok) |
| XAUUSD/Cloud-Lite | 31.12. 11:00 | 3577.3 | ROT | LONG | 3566.2 | 3599.5 | 0.04 (ok) |
| XAUUSD/Muenze-1 | 31.12. 11:00 | 3577.3 | BLAU | LONG | 3566.2 | 3599.5 | 0.04 (ok) |
| XAUUSD/Muenze-2 | 31.12. 11:00 | 3577.3 | ROT | LONG | 3566.2 | 3599.5 | 0.04 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 46 | 20 von 46 | 4.61 | 94.96 | -54.80 | 10 |
| Cloud-Lite | 46 | 20 von 46 | 12.02 | 94.96 | -54.80 | 10 |
| Cloud-Full-B | 33 | 14 von 33 | -53.79 | 69.30 | -53.26 | 4 |
| Muenze-1 | 10 | 1 von 10 | -377.87 | 80.58 | -55.48 | 0 |
| Muenze-2 | 9 | 7 von 9 | 337.07 | 90.32 | -53.84 | 2 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 31.12. 11:00 | USDJPY | LONG | Ruecksetzer | FOLGEN | 0.81 | 162.522 |  | offen |  |
| 30.12. 14:00 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.88 | 1.06101 | 1.06152 | Stopp | -54.8 |
| 30.12. 10:00 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.66 | 1.06135 | 1.0609 | Zeit | 22.47 |
| 30.12. 09:45 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.05 | 3566.3 | 3549.72374 | Ziel | 80.88 |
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
