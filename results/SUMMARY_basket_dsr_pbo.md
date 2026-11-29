# Korb base1x: Deflated Sharpe und PBO

Vorab-Festlegung: `results/PREREG_basket_dsr_pbo_2026-11-29.md` (Zaehlregel, Varianzen, Schwellen, PBO-Laeufe). Ergebnis unveraendert berichtet. Skript `scripts/check_basket_dsr_pbo.py`, Rohdaten `results/BASKET_DSR_PBO.csv`. Die Entscheidung trifft Nick; das ist keine Anlageberatung.

## Kurzfassung

- DSR Haupt-n = 144, Varianz (a Register+Nachtrag): **0.774** (nicht bestanden); Sharpe base1x 0.627 p. a., Schwelle (erwartet bester Zufallsversuch) 0.492 p. a.
- DSR Haupt-n = 144, Varianz (b nur Korb): **0.982** (bestanden); Sharpe base1x 0.627 p. a., Schwelle (erwartet bester Zufallsversuch) 0.250 p. a.
- PBO Lauf 1: 16 Scheiben, alle: PBO **0.387** (maessig), 41 Spalten, 7985 Tage
- PBO Lauf 2: 16 Scheiben, ohne phi*/tranche*: PBO **0.138** (gering), 18 Spalten, 7985 Tage
- PBO Lauf 3: 8 Scheiben, alle: PBO **0.414** (maessig), 41 Spalten, 7985 Tage

## Zaehlung

Haupt-n = 113 (Register) + 20 (Nachtrag Korb, `results/trials_backfill.csv`) + 11 (Zaehlliste ohne Sharpe, `results/trials_manual.csv`) = **144**. Varianz der Tages-Sharpes: (a) Register+Nachtrag 1.362e-04, (b) nur Korb-Varianten 3.512e-05. Reihen 1991-02-28 bis 2022-12-30 (Holdout ab 2023 nicht beruehrt).

## Deflated Sharpe base1x (Reihe H11, Ueberrendite zum Fama-French-RF)

| Lauf | n | Varianz | Sharpe p.a. | Schwelle p.a. | PSR vs 0 | DSR | Einordnung |
|---|---|---|---|---|---|---|---|
| Haupt-n | 144 | a Register+Nachtrag | 0.627 | 0.492 | 1.000 | 0.774 | nicht bestanden |
| Haupt-n | 144 | b nur Korb | 0.627 | 0.250 | 1.000 | 0.982 | bestanden |
| n=137 | 137 | a Register+Nachtrag | 0.627 | 0.489 | 1.000 | 0.779 | nicht bestanden |
| n=137 | 137 | b nur Korb | 0.627 | 0.248 | 1.000 | 0.983 | bestanden |
| n=170 | 170 | a Register+Nachtrag | 0.627 | 0.502 | 1.000 | 0.756 | nicht bestanden |
| n=170 | 170 | b nur Korb | 0.627 | 0.255 | 1.000 | 0.981 | bestanden |
| n=190 | 190 | a Register+Nachtrag | 0.627 | 0.509 | 1.000 | 0.744 | nicht bestanden |
| n=190 | 190 | b nur Korb | 0.627 | 0.259 | 1.000 | 0.980 | bestanden |
| n=250 | 250 | a Register+Nachtrag | 0.627 | 0.526 | 1.000 | 0.714 | nicht bestanden |
| n=250 | 250 | b nur Korb | 0.627 | 0.267 | 1.000 | 0.978 | bestanden |
| H16 als 21 Versuche | 164 | a Register+Nachtrag | 0.627 | 0.500 | 1.000 | 0.760 | nicht bestanden |
| H16 als 21 Versuche | 164 | b nur Korb | 0.627 | 0.254 | 1.000 | 0.981 | bestanden |

Schwellen (vorab): DSR ab 0,95 bestanden, 0,90-0,95 grenzwertig, darunter nicht bestanden.

## PBO (CSCV)

| Lauf | Spalten | Tage | Splits | PBO | Einordnung |
|---|---|---|---|---|---|
| PBO Lauf 1: 16 Scheiben, alle | 41 | 7985 | 12870 | 0.387 | maessig |
| PBO Lauf 2: 16 Scheiben, ohne phi*/tranche* | 18 | 7985 | 12870 | 0.138 | gering |
| PBO Lauf 3: 8 Scheiben, alle | 41 | 7985 | 70 | 0.414 | maessig |

Schwellen (vorab): PBO bis 0,2 gering, 0,2-0,5 maessig, ueber 0,5 Ueberanpassung wahrscheinlich.

## Einschraenkungen

- Der PBO prueft die Auswahl innerhalb der Varianten, nicht den Vergleich mit Buy & Hold.
- Alle Versuche liegen auf denselben Daten (1991-2022, Auswahlzeitraum); der Holdout ab 2023 ist gesperrt und nicht benutzt.
- Die Versuche sind stark korreliert (Varianten desselben Korbs). Die DSR-Formel nimmt unabhaengige Versuche an; Versuchszahl n und Varianz sind daher nur Naeherungen.
- Ausserhalb der Zaehlung bleiben die MT5-Intraday-Familien (H-ID, Tausende Laeufe), P2-P4 (Messvarianten) und H18 (reine Messung); die Sensitivitaeten n = 170 bis 250 decken das nur teilweise ab. Die Auslegung der Zaehlregel ist in `results/trials_manual.csv` begruendet.
- H16-Gruppe (phi00-phi20 plus tranche21) zaehlt als ein Versuch mit dem Median-Sharpe; dazu die Sensitivitaet 'H16 als 21 Versuche'.
- Preisindizes ohne Dividenden, US-Cash-Zins fuer alle Maerkte, ohne Steuer (wie in den Quell-Hypothesen).
- PBO-Spalten sind Tagesrenditen (nicht Ueberrenditen); fuer die Rangfolge der Varianten unerheblich.
- Keine Anlageberatung. Ein bestandener DSR/PBO ist kein Beleg fuer kuenftige Rendite.
