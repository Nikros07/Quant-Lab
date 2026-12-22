# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 22.12. 15:03 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 9956.17 | -43.83 (-0.44 %) | 395 | 35 (15) | XAUUSD S | 14/4 |
| **Cloud-Lite** | 9963.58 | -36.42 (-0.36 %) | 395 | 35 (15) | XAUUSD S | 14/4 |
| **Cloud-Full-B** | 10098.77 | +98.77 (+0.99 %) | 397 | 21 (10) | XAUUSD S | 8/4 |
| **Muenze-1** | 9993.70 | -31.30 (-0.31 %) | 469 | 0 (0) | EURUSD S, USDJPY S, XAUUSD S | 1/4 |
| **Muenze-2** | 10000.00 | +0.00 (+0.00 %) | 500 | 0 (0) | - | 0/4 |

![Verlauf der Konten](equity.svg)

## Varianten im Hintergrund

13 Varianten laufen mit; hier nur die Top 2 (erst ab 30 Trades, Wechsel hoechstens einmal je Woche). Alle: RANGLISTE.md.

Noch keine Top 2: Noch zu wenige Trades: Top 2 gibt es ab 30 abgeschlossenen Trades je Variante. (meiste Trades bei einer Variante: 3).

Vergleich Muenzwurf (Zufalls-Einstiege, gleiche Stop/Ziel-Regeln): Muenze-1: 0 Trades, Mittel-R -; Muenze-2: 0 Trades, Mittel-R -

## Daten
- XAUUSD: bis 22.12. 14:55 Berlin
- EURUSD: bis 22.12. 15:00 Berlin
- USDJPY: bis 22.12. 15:00 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9956.17 | 9956.17 | 395 (GRUEN) | 3 | XAUUSD SHORT 0.04 Lot | 14/4 |
| Cloud-Lite | AKTIV | 9963.58 | 9963.58 | 395 (GRUEN) | 3 | XAUUSD SHORT 0.04 Lot | 14/4 |
| Cloud-Full-B | AKTIV | 10098.77 | 10098.77 | 397 (GRUEN) | 3 | XAUUSD SHORT 0.03 Lot | 8/4 |
| Muenze-1 | AKTIV | 9993.70 | 9968.70 | 469 (GRUEN) | 3 | EURUSD SHORT 0.54 Lot, USDJPY SHORT 0.68 Lot, XAUUSD SHORT 0.04 Lot | 1/4 |
| Muenze-2 | AKTIV | 10000.00 | 10000.00 | 500 (GRUEN) | 0 | - | 0/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 22.12. 15:00 | 1.0702 | ROT | SHORT | 1.0711 | 1.0685 | 0.54 (ok) |
| EURUSD/Cloud-Full-B | 22.12. 15:00 | 1.0702 | ROT | SHORT | 1.0714 | 1.0685 | 0.41 (ok) |
| EURUSD/Cloud-Lite | 22.12. 15:00 | 1.0702 | ROT | SHORT | 1.0711 | 1.0685 | 0.54 (ok) |
| EURUSD/Muenze-1 | 22.12. 15:00 | 1.0702 | BLAU | SHORT | 1.0711 | 1.0685 | 0.54 (ok) |
| EURUSD/Muenze-2 | 22.12. 15:00 | 1.0702 | ROT | SHORT | 1.0711 | 1.0685 | 0.54 (ok) |
| USDJPY/Cloud-Full | 22.12. 15:00 | 161.66 | ROT | LONG | 161.55 | 161.87 | 0.69 (ok) |
| USDJPY/Cloud-Full-B | 22.12. 15:00 | 161.66 | ROT | LONG | 161.51 | 161.87 | 0.52 (ok) |
| USDJPY/Cloud-Lite | 22.12. 15:00 | 161.66 | ROT | LONG | 161.55 | 161.87 | 0.69 (ok) |
| USDJPY/Muenze-1 | 22.12. 15:00 | 161.66 | BLAU | LONG | 161.55 | 161.87 | 0.69 (ok) |
| USDJPY/Muenze-2 | 22.12. 15:00 | 161.66 | ROT | LONG | 161.55 | 161.87 | 0.69 (ok) |
| XAUUSD/Cloud-Full | 22.12. 14:45 | 3596.5 | BLAU | SHORT | 3608 | 3573.4 | 0.04 (ok) |
| XAUUSD/Cloud-Full-B | 22.12. 14:45 | 3596.5 | BLAU | SHORT | 3611.9 | 3573.4 | 0.03 (ok) |
| XAUUSD/Cloud-Lite | 22.12. 14:45 | 3596.5 | BLAU | SHORT | 3608 | 3573.4 | 0.04 (ok) |
| XAUUSD/Muenze-1 | 22.12. 14:45 | 3596.5 | BLAU | SHORT | 3608 | 3573.4 | 0.04 (ok) |
| XAUUSD/Muenze-2 | 22.12. 14:45 | 3596.5 | ROT | SHORT | 3608 | 3573.4 | 0.04 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 35 | 15 von 35 | -43.62 | 94.96 | -53.90 | 9 |
| Cloud-Lite | 35 | 15 von 35 | -36.21 | 94.96 | -53.90 | 9 |
| Cloud-Full-B | 21 | 10 von 21 | 98.94 | 69.30 | -52.88 | 3 |
| Muenze-1 | 0 | - | 0.00 | - | - | 0 |
| Muenze-2 | 0 | - | 0.00 | - | - | 0 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
| 22.12. 11:00 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.04 | 3603.19995 |  | offen |  |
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
| 14.12. 09:45 | USDJPY | LONG | Ausbruch | FOLGEN | 0.82 | 161.78101 | 161.96123 | Ziel | 84.11 |
