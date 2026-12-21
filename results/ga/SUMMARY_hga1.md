# H-GA1 Ergebnis (genetische Optimierung Guide-Familie, 1h, Walk-forward)

Daten: Yahoo 1h, 3 Symbole, bis 2026-12-21 (Holdout ab 2026-08-21 nicht gelesen). Genome bewertet: 23677. n_trials für DSR = Register 288 + Genome = 23965, Streuung Tages-Sharpe über Genome 0.00249.

## Auswahl je Fold (bestes Training-Fitness über 5 Seeds) und Testfenster

| Fold | Genom | Fitness Training | Trades Training | Trades Test | Mittel-R Test | t |
|---|---|---|---|---|---|---|
| F1 | {"or_min": 60, "atr_mult": 2.5, "rr": 2.0, "max_sig": 3, "max_loss": 1, "max_hold": 120, "bo_fresh": 60, "max_ext": 1.5, "htf_len": 100, "min_left": 180, "atr_len": 10} | -0.001 | 286 | 105 | +0.025 | 0.59 |
| F2 | {"or_min": 60, "atr_mult": 1.25, "rr": 3.0, "max_sig": 1, "max_loss": 3, "max_hold": 180, "bo_fresh": 120, "max_ext": 2.0, "htf_len": 100, "min_left": 180, "atr_len": 10} | +0.040 | 277 | 69 | +0.011 | 0.08 |
| F3 | {"or_min": 60, "atr_mult": 2.0, "rr": 3.0, "max_sig": 3, "max_loss": 2, "max_hold": 180, "bo_fresh": 180, "max_ext": 1.5, "htf_len": 100, "min_left": 180, "atr_len": 10} | +0.069 | 295 | 112 | -0.045 | -0.72 |
| F4 | {"or_min": 60, "atr_mult": 2.5, "rr": 1.0, "max_sig": 3, "max_loss": 3, "max_hold": 480, "bo_fresh": 120, "max_ext": 1.5, "htf_len": 100, "min_left": 180, "atr_len": 10} | +0.034 | 253 | 37 | +0.119 | 1.03 |

**GA gepoolt Test:** n = 323, Mittel-R +0.008, t 0.20, Trefferquote 46%; bei doppeltem Spread -0.011; DSR 0.002 (Tages-Sharpe ann. 0.19, Schwelle 3.23).

## Kontrollen (gleiche Testfenster, gepoolt)

| Kontrolle | Trades | Mittel-R | t | Mittel-R je Fold |
|---|---|---|---|---|
| K1 Guide A (1h) | 336 | +0.021 | 0.42 | +0.094, +0.107, -0.148, +0.133 |
| K2 Full-B-nah (1h) | 332 | +0.032 | 0.70 | +0.047, +0.109, -0.098, +0.191 |
| K3 200 Zufalls-Genome (Median / 5 % / 95 %) | | +0.018 / -0.072 / +0.073 | | GA-Perzentil 41 |
| K4 Zufalls-Suchen gleiche Zahl Genome, 5 Wiederholungen | | Median +0.030 (alle: +0.041, +0.030, -0.012, +0.026, +0.031) | | |
| GA je Seed einzeln (fairer Vergleich zu K4) | | Median +0.030 (alle: +0.032, +0.032, +0.001, +0.030, +0.008) | | |
| K5 PBO (CSCV, 32 Genome) | | 0.47 | | |

## Kriterien

(1) Mittel-R ≥ +0,10 und t ≥ 2: nein (+0.008, t 0.20); (2) ≥ 3 von 4 Folds > 0: ja (3/4); (3) ≥ 95. Perzentil der Zufalls-Genome UND über K4-Median: nein (Perzentil 41, K4 +0.030); (4) doppelter Spread > 0: nein; (5) DSR ≥ 0,90: nein (0.002); (6) PBO ≤ 0,30: nein (0.47).

**Urteil: VERWORFEN**
