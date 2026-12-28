# Papierhandel Intraday Guide v5.2 (Cloud) — Stand 28.12. 10:03 Berlin

Nur Papiergeld. Rechnet den Indikator in Python nach (Full und Lite), FTMO-2-Step-Regeln, 10 000 USD.
Kursquelle: **Yahoo** (Gold als Futures-Kurs GC=F, ein Aufschlag zum OANDA-Spot; Forex ohne Volumen, VWAP zeitgewichtet). Genauer wird es mit dem GitHub-Secret OANDA_TOKEN.

> [!NOTE]
> Alles in Ordnung: Daten frisch, Selbstpruefung bestanden, alle Konten aktiv.

## Kurzfassung

| Konto | Saldo | seit Start | Abstand Tagesgrenze | Trades (Treffer) | Offen | Mindesttage |
|---|---|---|---|---|---|---|
| **Cloud-Full** | 10060.41 | +60.41 (+0.60 %) | 500 | 40 (18) | - | 16/4 |
| **Cloud-Lite** | 10067.82 | +67.82 (+0.68 %) | 500 | 40 (18) | - | 16/4 |
| **Cloud-Full-B** | 10055.45 | +54.16 (+0.54 %) | 497 | 26 (12) | USDJPY L | 11/4 |
| **Muenze-1** | 9821.10 | -178.90 (-1.79 %) | 500 | 6 (1) | - | 2/4 |
| **Muenze-2** | 10119.64 | +119.64 (+1.20 %) | 500 | 3 (2) | - | 1/4 |

![Verlauf der Konten](equity.svg)

## Varianten im Hintergrund

13 Varianten laufen mit; hier nur die Top 2 (erst ab 30 Trades, Wechsel hoechstens einmal je Woche). Alle: RANGLISTE.md.

Noch keine Top 2: Noch zu wenige Trades: Top 2 gibt es ab 30 abgeschlossenen Trades je Variante. (meiste Trades bei einer Variante: 7).

Vergleich Muenzwurf (Zufalls-Einstiege, gleiche Stop/Ziel-Regeln): Muenze-1: 6 Trades, Mittel-R -0.60; Muenze-2: 3 Trades, Mittel-R +0.80

## Daten
- XAUUSD: bis 28.12. 09:55 Berlin
- EURUSD: bis 28.12. 10:00 Berlin
- USDJPY: bis 28.12. 10:00 Berlin
- **Luecken XAUUSD:** 2 (Handelszeit 07-17 UTC), zuletzt 25.12. 08:00 bis 25.12. 18:00 Berlin
- **Luecken EURUSD:** 2 (Handelszeit 07-17 UTC), zuletzt 25.12. 08:50 bis 25.12. 18:00 Berlin
- **Luecken USDJPY:** 1 (Handelszeit 07-17 UTC), zuletzt 25.12. 09:20 bis 25.12. 18:00 Berlin

## Konten

| Konto | Status | Saldo | Equity | Abstand Tagesgrenze | Trades heute | Offen | Handelstage |
|---|---|---|---|---|---|---|---|
| Cloud-Full | AKTIV | 10060.41 | 10060.41 | 500 (GRUEN) | 0 | - | 16/4 |
| Cloud-Lite | AKTIV | 10067.82 | 10067.82 | 500 (GRUEN) | 0 | - | 16/4 |
| Cloud-Full-B | AKTIV | 10055.45 | 10054.16 | 497 (GRUEN) | 1 | USDJPY LONG 0.35 Lot | 11/4 |
| Muenze-1 | AKTIV | 9821.10 | 9821.10 | 500 (GRUEN) | 0 | - | 2/4 |
| Muenze-2 | AKTIV | 10119.64 | 10119.64 | 500 (GRUEN) | 0 | - | 1/4 |

## Indikator jetzt (letzte fertige 15-min-Kerze)

| Symbol/Konto | Kerze bis | Kurs | Ampel | Richtung | Stop | Ziel | Groesse |
|---|---|---|---|---|---|---|---|
| EURUSD/Cloud-Full | 28.12. 10:00 | 1.0677 | BLAU | SHORT | 1.0686 | 1.0659 | 0.52 (ok) |
| EURUSD/Cloud-Full-B | 28.12. 10:00 | 1.0677 | BLAU | SHORT | 1.0689 | 1.0659 | 0.4 (ok) |
| EURUSD/Cloud-Lite | 28.12. 10:00 | 1.0677 | BLAU | SHORT | 1.0686 | 1.0659 | 0.52 (ok) |
| EURUSD/Muenze-1 | 28.12. 10:00 | 1.0677 | GELB | SHORT | 1.0686 | 1.0659 | 0.52 (ok) |
| EURUSD/Muenze-2 | 28.12. 10:00 | 1.0677 | GELB | SHORT | 1.0686 | 1.0659 | 0.52 (ok) |
| USDJPY/Cloud-Full | 28.12. 10:00 | 162.85 | GELB | LONG | 162.69 | 163.16 | 0.49 (ok) |
| USDJPY/Cloud-Full-B | 28.12. 10:00 | 162.85 | BLAU | LONG | 162.64 | 163.16 | 0.37 (ok) |
| USDJPY/Cloud-Lite | 28.12. 10:00 | 162.85 | GELB | LONG | 162.69 | 163.16 | 0.49 (ok) |
| USDJPY/Muenze-1 | 28.12. 10:00 | 162.85 | GELB | LONG | 162.69 | 163.16 | 0.49 (ok) |
| USDJPY/Muenze-2 | 28.12. 10:00 | 162.85 | GELB | LONG | 162.69 | 163.16 | 0.49 (ok) |
| XAUUSD/Cloud-Full | 28.12. 09:45 | 3616.2 | ROT | SHORT | 3627.6 | 3593.3 | 0.04 (ok) |
| XAUUSD/Cloud-Full-B | 28.12. 09:45 | 3616.2 | ROT | SHORT | 3631.5 | 3593.3 | 0.03 (ok) |
| XAUUSD/Cloud-Lite | 28.12. 09:45 | 3616.2 | ROT | SHORT | 3627.6 | 3593.3 | 0.04 (ok) |
| XAUUSD/Muenze-1 | 28.12. 09:45 | 3616.2 | ROT | SHORT | 3627.6 | 3593.3 | 0.04 (ok) |
| XAUUSD/Muenze-2 | 28.12. 09:45 | 3616.2 | ROT | SHORT | 3627.6 | 3593.3 | 0.04 (ok) |

## Bilanz (seit Start)

| Konto | Trades | Treffer | Summe netto | Bester | Schlechtester | Uebersprungen |
|---|---|---|---|---|---|---|
| Cloud-Full | 40 | 18 von 40 | 60.42 | 94.96 | -53.97 | 9 |
| Cloud-Lite | 40 | 18 von 40 | 67.83 | 94.96 | -53.97 | 9 |
| Cloud-Full-B | 26 | 12 von 26 | 57.23 | 69.30 | -53.26 | 3 |
| Muenze-1 | 6 | 1 von 6 | -178.89 | 80.58 | -55.48 | 0 |
| Muenze-2 | 3 | 2 von 3 | 119.64 | 87.15 | -53.49 | 0 |

Wenige Trades sagen nichts ueber einen Vorteil. Kein Edge belegt; Spread ist nur pauschal abgebildet.

## Letzte Trades (neueste zuerst, Full; Lite folgt gleich, Abweichungen siehe trades.csv)

| Zeit (Berlin) | Symbol | Richtung | Art | Entscheidung | Lots | Einstieg | Ausstieg | Grund | PnL netto |
|---|---|---|---|---|---|---|---|---|---|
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
| 16.12. 14:15 | XAUUSD | SHORT | Ruecksetzer | FOLGEN | 0.03 | 3661.0 | 3648.3 | Zeit | 36.9 |
| 16.12. 10:00 | EURUSD | SHORT | Ausbruch | FOLGEN | 0.69 | 1.07216 | 1.07082 | Ziel | 84.44 |
| 16.12. 09:45 | XAUUSD | SHORT | Ausbruch | FOLGEN | 0.04 | 3686.5 | 3679.2 | Zeit | 27.6 |
| 15.12. 11:15 | USDJPY | LONG | Ausbruch | FOLGEN | 0.79 | 161.894 | 162.08245 | Ziel | 84.98 |
| 15.12. 10:15 | EURUSD | SHORT | Ruecksetzer | FOLGEN | 0.72 | 1.07388 | 1.07452 | Stopp | -53.9 |
| 14.12. 14:15 | EURUSD | SHORT | Ruecksetzer | UEBERSPRUNGEN (Tageslimit Trades) | 0 | 1.07585 |  | uebersprungen |  |
