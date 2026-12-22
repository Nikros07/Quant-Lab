# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 22.12. 17:18 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 9963.17 | -36.83 (-0.37 %) | 402 | 36 (16) | - | 14/4 |
| **Cloud-Lite** | 9970.58 | -29.42 (-0.29 %) | 402 | 36 (16) | - | 14/4 |
| **Cloud-Full-B** | 10052.31 | +52.31 (+0.52 %) | 351 | 22 (10) | - | 8/4 |
| **Muenze-1** | 9845.10 | -154.90 (-1.55 %) | 345 | 3 (0) | - | 1/4 |
| **Muenze-2** | 10000.00 | +0.00 (+0.00 %) | 500 | 0 (0) | - | 0/4 |

![Verlauf der Konten](equity.svg)

## Varianten im Hintergrund

13 Varianten laufen mit; hier nur die Top 2 (erst ab 30 Trades, Wechsel hoechstens einmal je Woche). Alle: RANGLISTE.md.

Noch keine Top 2: Noch zu wenige Trades: Top 2 gibt es ab 30 abgeschlossenen Trades je Variante. (meiste Trades bei einer Variante: 3).

Vergleich Muenzwurf (Zufalls-Einstiege, gleiche Stop/Ziel-Regeln): Muenze-1: 3 Trades, Mittel-R -1.03; Muenze-2: 0 Trades, Mittel-R -

## Daten
- XAUUSD: bis 22.12. 17:10 Berlin
- EURUSD: bis 22.12. 17:15 Berlin
- USDJPY: bis 22.12. 17:15 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 9963.17 | 9963.17 | 402 (GRUEN) | 3 | - | 14/4 |
| Cloud-Lite | AKTIV | 9970.58 | 9970.58 | 402 (GRUEN) | 3 | - | 14/4 |
| Cloud-Full-B | AKTIV | 10052.31 | 10052.31 | 351 (GRUEN) | 3 | - | 8/4 |
| Muenze-1 | AKTIV | 9845.10 | 9845.10 | 345 (GRUEN) | 3 | - | 1/4 |
| Muenze-2 | AKTIV | 10000.00 | 10000.00 | 500 (GRUEN) | 0 | - | 0/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 22.12. 17:15 | 1.0702 | ROT | SHORT | 1.0711 | 1.0685 | 0.55 (ok) |
| EURUSD/Cloud-Full-B | 22.12. 17:15 | 1.0702 | ROT | SHORT | 1.0713 | 1.0685 | 0.42 (ok) |
| EURUSD/Cloud-Lite | 22.12. 17:15 | 1.0702 | ROT | SHORT | 1.0711 | 1.0685 | 0.55 (ok) |
| EURUSD/Muenze-1 | 22.12. 17:15 | 1.0702 | ROT | SHORT | 1.0711 | 1.0685 | 0.55 (ok) |
| EURUSD/Muenze-2 | 22.12. 17:15 | 1.0702 | ROT | SHORT | 1.0711 | 1.0685 | 0.55 (ok) |
| USDJPY/Cloud-Full | 22.12. 17:15 | 161.62 | ROT | SHORT | 161.72 | 161.41 | 0.72 (ok) |
| USDJPY/Cloud-Full-B | 22.12. 17:15 | 161.62 | ROT | SHORT | 161.76 | 161.41 | 0.55 (ok) |
| USDJPY/Cloud-Lite | 22.12. 17:15 | 161.62 | ROT | SHORT | 161.72 | 161.41 | 0.72 (ok) |
| USDJPY/Muenze-1 | 22.12. 17:15 | 161.62 | ROT | SHORT | 161.72 | 161.41 | 0.72 (ok) |
| USDJPY/Muenze-2 | 22.12. 17:15 | 161.62 | ROT | SHORT | 161.72 | 161.41 | 0.72 (ok) |
| XAUUSD/Cloud-Full | 22.12. 17:00 | 3620.2 | ROT | SHORT | 3634.4 | 3591.9 | 0.03 (ok) |
| XAUUSD/Cloud-Full-B | 22.12. 17:00 | 3620.2 | ROT | SHORT | 3639.1 | 3591.9 | 0.02 (ok) |
| XAUUSD/Cloud-Lite | 22.12. 17:00 | 3620.2 | ROT | SHORT | 3634.4 | 3591.9 | 0.03 (ok) |
| XAUUSD/Muenze-1 | 22.12. 17:00 | 3620.2 | ROT | SHORT | 3634.4 | 3591.9 | 0.03 (ok) |
| XAUUSD/Muenze-2 | 22.12. 17:00 | 3620.2 | ROT | SHORT | 3634.4 | 3591.9 | 0.03 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 36 | 16 von 36 | -36.82 | 94.96 | -53.90 | 9 |
| Cloud-Lite | 36 | 16 von 36 | -29.41 | 94.96 | -53.90 | 9 |
| Cloud-Full-B | 22 | 10 von 22 | 52.33 | 69.30 | -52.88 | 3 |
| Muenze-1 | 3 | 0 von 3 | -154.90 | -47.27 | -55.49 | 0 |
| Muenze-2 | 0 | - | 0.00 | - | - | 0 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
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
| 14.12. 09:45 | USDJPY | LONG | Ausbruch | FOLGEN | 0.82 | 161.78101 | 161.96123 | Ziel | 84.11 |
