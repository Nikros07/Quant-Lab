# P5: Perzentile des maximalen Drawdowns (Block-Bootstrap)

Nach `results/PREREG_p5_dd_perzentile_2026-11-30.md`, unveraendert umgesetzt. Keine Anlageberatung; die Einordnung trifft Nick. Schaden S = -MaxDD in %, p95 = Schaden, den 95 % der Pfade nicht ueberschreiten. 10 000 Pfade je Zelle, Seed 50, Daten bis 2022-12-30.

## Kurzfassung: Haupt-Variante B, base1x (Grenze 20 %, nur beschreibend)

| L | Horizont (Tage) | p50 % | p95 % | p95 vs 20 % | p99 % | p99 vs 20 % | Anteil < -20 % | Anteil < -30 % | MaxDD hist. % |
|---|---|---|---|---|---|---|---|---|---|
| 21 | 8046 | 21.15 | 31.46 | ueber 20 % | 37.75 | ueber 20 % | 0.5943 | 0.0721 | 16.02 |
| 21 | 2520 | 16.15 | 26.35 | ueber 20 % | 32.21 | ueber 20 % | 0.2291 | 0.0188 | 16.02 |
| 63 | 8046 | 20.53 | 30.05 | ueber 20 % | 35.17 | ueber 20 % | 0.5489 | 0.0507 | 16.02 |
| 63 | 2520 | 15.87 | 25.42 | ueber 20 % | 31.39 | ueber 20 % | 0.2051 | 0.0154 | 16.02 |

Zeigen Blocklaengen oder Horizonte in verschiedene Richtungen, steht das oben in den Zeilen; es gibt keine Bestehen-Schwelle und keine Auswahl der guenstigsten Zelle. Hier liegen alle vier Zellen gleich.

## Alle Zellen

| Var | Serie | L | Horizont | p50 % | p95 % | p99 % | Anteil < -20 % | Anteil < -30 % | MaxDD hist. % |
|---|---|---|---|---|---|---|---|---|---|
| A | base1x | 21 | 8046 | 21.42 | 31.98 | 38.14 | 0.6180 | 0.0818 | 14.75 |
| A | bh | 21 | 8046 | 40.00 | 58.78 | 67.92 | 0.9999 | 0.9097 | 47.09 |
| A | base1x | 21 | 2520 | 16.24 | 26.68 | 32.77 | 0.2381 | 0.0214 | 14.75 |
| A | bh | 21 | 2520 | 30.51 | 49.47 | 58.95 | 0.9181 | 0.5247 | 47.09 |
| A | base1x | 63 | 8046 | 20.78 | 30.51 | 35.71 | 0.5668 | 0.0562 | 14.75 |
| A | bh | 63 | 8046 | 42.27 | 61.19 | 70.68 | 1.0000 | 0.9302 | 47.09 |
| A | base1x | 63 | 2520 | 15.95 | 25.72 | 31.77 | 0.2149 | 0.0171 | 14.75 |
| A | bh | 63 | 2520 | 31.28 | 51.72 | 61.85 | 0.9312 | 0.5478 | 47.09 |
| B | base1x | 21 | 8046 | 21.15 | 31.46 | 37.75 | 0.5943 | 0.0721 | 16.02 |
| B | bh | 21 | 8046 | 39.97 | 58.24 | 67.57 | 0.9998 | 0.9111 | 46.85 |
| B | base1x | 21 | 2520 | 16.15 | 26.35 | 32.21 | 0.2291 | 0.0188 | 16.02 |
| B | bh | 21 | 2520 | 30.66 | 49.40 | 58.55 | 0.9177 | 0.5308 | 46.85 |
| B | base1x | 63 | 8046 | 20.53 | 30.05 | 35.17 | 0.5489 | 0.0507 | 16.02 |
| B | bh | 63 | 8046 | 42.28 | 60.86 | 69.87 | 0.9999 | 0.9370 | 46.85 |
| B | base1x | 63 | 2520 | 15.87 | 25.42 | 31.39 | 0.2051 | 0.0154 | 16.02 |
| B | bh | 63 | 2520 | 31.39 | 51.81 | 61.56 | 0.9320 | 0.5561 | 46.85 |
| C | base1x | 21 | 8042 | 21.75 | 33.22 | 39.12 | 0.6437 | 0.1017 | 14.75 |
| C | bh | 21 | 8042 | 41.14 | 60.22 | 69.58 | 0.9997 | 0.9215 | 47.09 |
| C | base1x | 21 | 2520 | 16.44 | 27.32 | 33.89 | 0.2547 | 0.0260 | 14.75 |
| C | bh | 21 | 2520 | 30.94 | 50.08 | 58.88 | 0.9191 | 0.5388 | 47.09 |
| C | base1x | 63 | 8042 | 20.98 | 31.22 | 36.61 | 0.5849 | 0.0683 | 14.75 |
| C | bh | 63 | 8042 | 42.49 | 61.58 | 70.85 | 0.9996 | 0.9384 | 47.09 |
| C | base1x | 63 | 2520 | 16.13 | 26.11 | 32.23 | 0.2241 | 0.0182 | 14.75 |
| C | bh | 63 | 2520 | 31.36 | 52.31 | 61.97 | 0.9275 | 0.5547 | 47.09 |
| D | base1x | 21 | 8042 | 21.37 | 32.45 | 38.20 | 0.6182 | 0.0882 | 15.16 |
| D | bh | 21 | 8042 | 40.93 | 59.70 | 68.75 | 0.9994 | 0.9210 | 46.85 |
| D | base1x | 21 | 2520 | 16.27 | 26.80 | 33.24 | 0.2405 | 0.0218 | 15.16 |
| D | bh | 21 | 2520 | 30.91 | 49.74 | 58.41 | 0.9220 | 0.5379 | 46.85 |
| D | base1x | 63 | 8042 | 20.67 | 30.70 | 35.80 | 0.5612 | 0.0610 | 15.16 |
| D | bh | 63 | 8042 | 42.37 | 61.24 | 70.42 | 0.9997 | 0.9386 | 46.85 |
| D | base1x | 63 | 2520 | 15.96 | 25.72 | 31.75 | 0.2122 | 0.0164 | 15.16 |
| D | bh | 63 | 2520 | 31.40 | 52.27 | 61.73 | 0.9275 | 0.5591 | 46.85 |

Je Variante: n_zeilen und n_entfernt (gepaart entfernte Zeilen mit fehlendem Wert):

- A: 8046 Zeilen, 0 entfernt
- B: 8046 Zeilen, 0 entfernt
- C: 8042 Zeilen, 4 entfernt
- D: 8042 Zeilen, 4 entfernt

## Seed-Empfindlichkeit (nur informativ, Variante B, base1x, 2000 Pfade, Seeds 51 und 52)

| Seed | L | Horizont | p95 % | p99 % |
|---|---|---|---|---|
| 51 | 21 | 8046 | 31.04 | 37.24 |
| 51 | 21 | 2520 | 26.33 | 31.44 |
| 51 | 63 | 8046 | 30.74 | 36.62 |
| 51 | 63 | 2520 | 25.38 | 31.60 |
| 52 | 21 | 8046 | 31.52 | 36.77 |
| 52 | 21 | 2520 | 26.35 | 30.91 |
| 52 | 63 | 8046 | 30.82 | 37.11 |
| 52 | 63 | 2520 | 24.98 | 31.29 |

## Lesarten bei Unklarem (woertlichste Lesart)

- Quellreihe fuer den Bootstrap ist die bereinigte Reihe der Variante (n_zeilen); der Indexvektor hat Laenge Horizont, Startstellen aus der ganzen Quellreihe, Modulo n_zeilen.
- Je Pfad `rng = default_rng([50, L, b])`, daraus zuerst `random(Horizont)` fuer Blockstarts, dann `integers(0, n, Horizont)` (wie H15); beide Horizonte nutzen denselben Pfadseed.
- Der historische MaxDD steht in der CSV als positiver Schaden in % (wie p50/p95/p99), Perzentile und Anteile aus dem Bootstrap in % bzw. Anteil.
- Seed-Empfindlichkeit steht nur hier, nicht in der CSV.

## Einschraenkungen (aus der Festlegung)

- Der Bootstrap bewahrt Abhaengigkeit nur innerhalb der Bloecke (Volatilitaetscluster, Trendphasen laenger als L gehen teilweise verloren).
- Er zeigt keine Pfade, die in der Historie nicht vorkamen.
- Der historische MaxDD ist nur eine Realisierung; der Bootstrap-Median liegt bei base1x ueber ihm (Beschreibung, keine Deutung).
- Die Perzentile des vollen Horizonts sind keine Prognose.
- Kosten sind in den Tagesrenditen enthalten (Annahme wie H12/P2); es wird nichts neu gewichtet.
Nachrechnung durch DAT-N mit eigenem Code am 2026-11-30: alle 32 Zellen gleich (größte Abweichung 7e-15 Pp).
