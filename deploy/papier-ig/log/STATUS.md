# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 23.12. 13:48 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 9958.57 | -27.79 (-0.28 %) | 509 | 36 (16) | USDJPY L | 15/4 |
| **Cloud-Lite** | 9965.98 | -20.37 (-0.20 %) | 509 | 36 (16) | USDJPY L | 15/4 |
| **Cloud-Full-B** | 9995.60 | +7.54 (+0.08 %) | 455 | 23 (10) | USDJPY L | 9/4 |
| **Muenze-1** | 9836.25 | -160.69 (-1.61 %) | 494 | 3 (0) | EURUSD L, USDJPY L, XAUUSD L | 2/4 |
| **Muenze-2** | 9943.16 | -23.31 (-0.23 %) | 477 | 1 (0) | EURUSD S, XAUUSD S | 1/4 |

![Verlauf der Konten](equity.svg)

## Varianten im Hintergrund

13 Varianten laufen mit; hier nur die Top 2 (erst ab 30 Trades, Wechsel hoechstens einmal je Woche). Alle: RANGLISTE.md.

Noch keine Top 2: Noch zu wenige Trades: Top 2 gibt es ab 30 abgeschlossenen Trades je Variante. (meiste Trades bei einer Variante: 5).

Vergleich Muenzwurf (Zufalls-Einstiege, gleiche Stop/Ziel-Regeln): Muenze-1: 3 Trades, Mittel-R -1.03; Muenze-2: 1 Trades, Mittel-R -1.07

## Daten
- XAUUSD: bis 23.12. 13:40 Berlin
- EURUSD: bis 23.12. 13:45 Berlin
- USDJPY: bis 23.12. 13:45 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9958.57 | 9972.21 | 509 (GRUEN) | 1 | USDJPY LONG 0.92 Lot | 15/4 |
| Cloud-Lite | AKTIV | 9965.98 | 9979.63 | 509 (GRUEN) | 1 | USDJPY LONG 0.92 Lot | 15/4 |
| Cloud-Full-B | AKTIV | 9995.60 | 10007.54 | 455 (GRUEN) | 2 | USDJPY LONG 0.69 Lot | 9/4 |
| Muenze-1 | AKTIV | 9836.25 | 9839.31 | 494 (GRUEN) | 3 | EURUSD LONG 0.68 Lot, USDJPY LONG 1.03 Lot, XAUUSD LONG 0.06 Lot | 2/4 |
| Muenze-2 | AKTIV | 9943.16 | 9976.69 | 477 (GRUEN) | 3 | EURUSD SHORT 0.62 Lot, XAUUSD SHORT 0.05 Lot | 1/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 23.12. 13:45 | 1.0681 | GELB | SHORT | 1.0688 | 1.0668 | 0.68 (ok) |
| EURUSD/Cloud-Full-B | 23.12. 13:45 | 1.0681 | GELB | SHORT | 1.0691 | 1.0668 | 0.52 (ok) |
| EURUSD/Cloud-Lite | 23.12. 13:45 | 1.0681 | GELB | SHORT | 1.0688 | 1.0668 | 0.68 (ok) |
| EURUSD/Muenze-1 | 23.12. 13:45 | 1.0681 | BLAU | SHORT | 1.0688 | 1.0668 | 0.68 (ok) |
| EURUSD/Muenze-2 | 23.12. 13:45 | 1.0681 | BLAU | SHORT | 1.0688 | 1.0668 | 0.68 (ok) |
| USDJPY/Cloud-Full | 23.12. 13:45 | 161.79 | BLAU | LONG | 161.72 | 161.92 | 1.05 (ok) |
| USDJPY/Cloud-Full-B | 23.12. 13:45 | 161.79 | BLAU | LONG | 161.69 | 161.92 | 0.81 (ok) |
| USDJPY/Cloud-Lite | 23.12. 13:45 | 161.79 | BLAU | LONG | 161.72 | 161.92 | 1.05 (ok) |
| USDJPY/Muenze-1 | 23.12. 13:45 | 161.79 | BLAU | LONG | 161.72 | 161.92 | 1.05 (ok) |
| USDJPY/Muenze-2 | 23.12. 13:45 | 161.79 | GELB | LONG | 161.72 | 161.92 | 1.05 (ok) |
| XAUUSD/Cloud-Full | 23.12. 13:30 | 3614.2 | ROT | SHORT | 3622.3 | 3598.1 | 0.06 (ok) |
| XAUUSD/Cloud-Full-B | 23.12. 13:30 | 3614.2 | ROT | SHORT | 3625 | 3598.1 | 0.04 (ok) |
| XAUUSD/Cloud-Lite | 23.12. 13:30 | 3614.2 | ROT | SHORT | 3622.3 | 3598.1 | 0.06 (ok) |
| XAUUSD/Muenze-1 | 23.12. 13:30 | 3614.2 | BLAU | SHORT | 3622.3 | 3598.1 | 0.06 (ok) |
| XAUUSD/Muenze-2 | 23.12. 13:30 | 3614.2 | BLAU | SHORT | 3622.3 | 3598.1 | 0.06 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 36 | 16 von 36 | -36.82 | 94.96 | -53.90 | 9 |
| Cloud-Lite | 36 | 16 von 36 | -29.41 | 94.96 | -53.90 | 9 |
| Cloud-Full-B | 23 | 10 von 23 | -0.93 | 69.30 | -53.26 | 3 |
| Muenze-1 | 3 | 0 von 3 | -154.89 | -47.27 | -55.48 | 0 |
| Muenze-2 | 1 | 0 von 1 | -53.49 | -53.49 | -53.49 | 0 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 23.12. 10:00 | USDJPY | LONG | Ruecksetzer | FOLGEN | 0.92 | 161.759 |  | offen |  |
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
| 16.12. 14:15 | XAUUSD | SHORT | Ruecksetzer | FOLGEN | 0.03 | 3661.0 | 3648.3 | Zeit | 36.9 |
| 16.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.69 | 1.07216 | 1.07082 | Ziel | 84.44 |
| 16.12. 09:45 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.04 | 3686.5 | 3679.2 | Zeit | 27.6 |
| 15.12. 11:15 | USDJPY | LONG | Ausbruch | FOLGEN | 0.79 | 161.894 | 162.08245 | Ziel | 84.98 |
| 15.12. 10:15 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.72 | 1.07388 | 1.07452 | Stopp | -53.9 |
| 14.12. 14:15 | EURUSD | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.07585 |  | uebersprungen |  |
| 14.12. 13:45 | USDJPY | LONG | Ruecksetzer | FOLGEN | 0.83 | 161.901 | 161.81211 | Stopp | -52.82 |
| 14.12. 11:30 | XAUUSD | SHORT | Ausbruch | UEBERSPRUNGEN (Groesse: Stop zu weit) | 0 | 3702.1001 |  | uebersprungen |  |
| 14.12. 10:15 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.63 | 1.07654 | 1.07573 | Zeit | 44.14 |
