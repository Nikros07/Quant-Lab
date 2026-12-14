# P6: Exposure-Anteil gegen MaxDD-Perzentile (base1x, Variante B)

Nach `results/PREREG_p6_exposure_dd_2026-12-12.md`, unveraendert umgesetzt. Keine Anlageberatung; die Einordnung trifft Nick. Schaden S = -MaxDD in %, p95 = Schaden, den 95 % der Pfade nicht ueberschreiten. 10 000 Pfade je Zelle, Seed 50, Daten bis 2022-12-30. Skalierung r_f = f * r, Rest Cash mit 0 % Zins (vorsichtig). f = 1,0 reproduziert P5 exakt (Regressionspruefung bestanden).

## Kurzfassung: groesstes f des Rasters mit p95 <= 20 %

| L | Horizont (Tage) | groesstes f |
|---|---|---|
| 21 | 8046 | 0.5 |
| 21 | 2520 | 0.7 |
| 63 | 8046 | 0.6 |
| 63 | 2520 | 0.7 |

Beschreibung, keine Bestehen-Schwelle: ein p95 von 20 % heisst, dass in etwa 5 von 100 Pfaden die Grenze trotzdem ueberschritten wird; p99 steht in der Tabelle darunter.

## Alle Zellen

| f | L | Horizont | p50 % | p95 % | p99 % | Anteil < -20 % | Median-CAGR Bootstrap % | MaxDD hist. % | CAGR hist. % |
|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 21 | 8046 | 21.15 | 31.46 | 37.75 | 0.5943 | 8.06 | 16.02 | 8.05 |
| 0.9 | 21 | 8046 | 19.20 | 28.75 | 34.62 | 0.4358 | 7.26 | 14.49 | 7.25 |
| 0.8 | 21 | 8046 | 17.22 | 25.91 | 31.32 | 0.2629 | 6.46 | 12.94 | 6.45 |
| 0.7 | 21 | 8046 | 15.20 | 23.00 | 27.88 | 0.1324 | 5.65 | 11.38 | 5.64 |
| 0.6 | 21 | 8046 | 13.15 | 20.00 | 24.30 | 0.0501 | 4.85 | 9.80 | 4.84 |
| 0.5 | 21 | 8046 | 11.05 | 16.90 | 20.62 | 0.0139 | 4.04 | 8.20 | 4.03 |
| 0.4 | 21 | 8046 | 8.91 | 13.73 | 16.79 | 0.0015 | 3.24 | 6.59 | 3.23 |
| 0.3 | 21 | 8046 | 6.74 | 10.46 | 12.83 | 0.0000 | 2.43 | 4.97 | 2.42 |
| 1.0 | 21 | 2520 | 16.15 | 26.35 | 32.21 | 0.2291 | 8.02 | 16.02 | 8.05 |
| 0.9 | 21 | 2520 | 14.63 | 24.01 | 29.47 | 0.1462 | 7.22 | 14.49 | 7.25 |
| 0.8 | 21 | 2520 | 13.09 | 21.62 | 26.62 | 0.0832 | 6.42 | 12.94 | 6.45 |
| 0.7 | 21 | 2520 | 11.52 | 19.13 | 23.68 | 0.0369 | 5.62 | 11.38 | 5.64 |
| 0.6 | 21 | 2520 | 9.94 | 16.59 | 20.64 | 0.0132 | 4.82 | 9.80 | 4.84 |
| 0.5 | 21 | 2520 | 8.33 | 13.99 | 17.45 | 0.0027 | 4.02 | 8.20 | 4.03 |
| 0.4 | 21 | 2520 | 6.71 | 11.32 | 14.19 | 0.0004 | 3.22 | 6.59 | 3.23 |
| 0.3 | 21 | 2520 | 5.06 | 8.58 | 10.81 | 0.0000 | 2.42 | 4.97 | 2.42 |
| 1.0 | 63 | 8046 | 20.53 | 30.05 | 35.17 | 0.5489 | 8.07 | 16.02 | 8.05 |
| 0.9 | 63 | 8046 | 18.63 | 27.41 | 32.18 | 0.3754 | 7.27 | 14.49 | 7.25 |
| 0.8 | 63 | 8046 | 16.70 | 24.72 | 29.11 | 0.2163 | 6.46 | 12.94 | 6.45 |
| 0.7 | 63 | 8046 | 14.74 | 21.93 | 25.92 | 0.0974 | 5.66 | 11.38 | 5.64 |
| 0.6 | 63 | 8046 | 12.74 | 19.07 | 22.61 | 0.0329 | 4.85 | 9.80 | 4.84 |
| 0.5 | 63 | 8046 | 10.70 | 16.12 | 19.16 | 0.0078 | 4.04 | 8.20 | 4.03 |
| 0.4 | 63 | 8046 | 8.64 | 13.07 | 15.59 | 0.0006 | 3.24 | 6.59 | 3.23 |
| 0.3 | 63 | 8046 | 6.53 | 9.93 | 11.90 | 0.0000 | 2.43 | 4.97 | 2.42 |
| 1.0 | 63 | 2520 | 15.87 | 25.42 | 31.39 | 0.2051 | 8.02 | 16.02 | 8.05 |
| 0.9 | 63 | 2520 | 14.36 | 23.13 | 28.67 | 0.1256 | 7.23 | 14.49 | 7.25 |
| 0.8 | 63 | 2520 | 12.84 | 20.77 | 25.88 | 0.0666 | 6.43 | 12.94 | 6.45 |
| 0.7 | 63 | 2520 | 11.30 | 18.38 | 22.99 | 0.0290 | 5.63 | 11.38 | 5.64 |
| 0.6 | 63 | 2520 | 9.74 | 15.93 | 20.01 | 0.0102 | 4.83 | 9.80 | 4.84 |
| 0.5 | 63 | 2520 | 8.17 | 13.43 | 16.93 | 0.0021 | 4.03 | 8.20 | 4.03 |
| 0.4 | 63 | 2520 | 6.57 | 10.87 | 13.75 | 0.0003 | 3.22 | 6.59 | 3.23 |
| 0.3 | 63 | 2520 | 4.96 | 8.24 | 10.47 | 0.0000 | 2.42 | 4.97 | 2.42 |

## Lesarten und Einschraenkungen

- Skalierte Tagesrendite r_f = f * r, taeglich auf den Anteil f nachgefuehrt, Rest Cash mit 0 % Zins; ein echter Cash-Zins haette die Rendite etwas angehoben.
- Keine Zusatzkosten fuers Nachfuehren, keine Steuer, kein Hebel.
- Median-CAGR Bootstrap = Median von nav[-1]^(252/Horizont) - 1 ueber die 10 000 Pfade; CAGR hist. = dieselbe Formel auf der Originalreihe.
- Block-Bootstrap bewahrt Abhaengigkeit nur innerhalb der Bloecke, zeigt keine Pfade ausserhalb der Historie; die Perzentile sind keine Prognose.
- Gleiche Indexvektoren je Pfad fuer alle f (gepaart), Seed 50, Pfad b mit default_rng([50, L, b]) wie P5.
