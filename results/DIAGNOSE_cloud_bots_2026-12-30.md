# Diagnose Cloud-Papierkonten

Datei: /tmp/plog/deploy/papier-ig/log/trades.csv  ·  Trades (FOLGEN, geschlossen): 291

## Je Konto (R = Netto / 50 USD)

| konto            |   n |   brutto |   gebuehr |   netto |   mittel_R |   sd_R |   se_R |     t |   band_lo |   band_hi |   treffer |
|:-----------------|----:|---------:|----------:|--------:|-----------:|-------:|-------:|------:|----------:|----------:|----------:|
| Cloud-Full       |  46 |   115.56 |    110.95 |    4.61 |       0    |   1.12 |   0.16 |  0.01 |     -0.31 |      0.33 |      0.43 |
| Cloud-Full-B     |  33 |     7.16 |     60.95 |  -53.79 |      -0.03 |   1.11 |   0.19 | -0.17 |     -0.4  |      0.34 |      0.42 |
| Cloud-Lite       |  46 |   119.02 |    107    |   12.02 |       0.01 |   1.12 |   0.16 |  0.03 |     -0.3  |      0.33 |      0.43 |
| Muenze-1         |   9 |  -303.34 |     22.25 | -325.59 |      -0.72 |   0.88 |   0.29 | -2.47 |     -1.05 |     -0.13 |      0.11 |
| Muenze-2         |   9 |   358.37 |     21.3  |  337.07 |       0.75 |   1.18 |   0.39 |  1.9  |     -0    |      1.4  |      0.78 |
| V01-FruehErnte   |  13 |   -14.74 |     38    |  -52.74 |      -0.08 |   0.86 |   0.24 | -0.34 |     -0.53 |      0.36 |      0.46 |
| V02-WeiterStop   |  12 |   -71.44 |     20.25 |  -91.69 |      -0.15 |   1.08 |   0.31 | -0.49 |     -0.69 |      0.48 |      0.33 |
| V03-EinSignal    |  11 |   -49.06 |     32.55 |  -81.61 |      -0.15 |   1.04 |   0.31 | -0.47 |     -0.69 |      0.47 |      0.36 |
| V04-B-Ziel2      |  14 |  -296.19 |     30.25 | -326.44 |      -0.47 |   1.08 |   0.29 | -1.62 |     -0.99 |      0.13 |      0.21 |
| V05-B-Kurz       |  14 |  -230.24 |     30.25 | -260.49 |      -0.37 |   0.87 |   0.23 | -1.61 |     -0.78 |      0.1  |      0.36 |
| V06-SpaeteOR     |  10 |    82.79 |     25.5  |   57.29 |       0.11 |   1.23 |   0.39 |  0.3  |     -0.56 |      0.87 |      0.5  |
| V07-Streng       |  10 |   -92.73 |     29    | -121.73 |      -0.24 |   1.05 |   0.33 | -0.73 |     -0.81 |      0.43 |      0.3  |
| V08-Frisch       |  13 |   -14.45 |     42.1  |  -56.55 |      -0.09 |   1.11 |   0.31 | -0.28 |     -0.64 |      0.5  |      0.38 |
| V09-TrendLangsam |  12 |  -101.02 |     38.3  | -139.32 |      -0.23 |   1.02 |   0.3  | -0.79 |     -0.75 |      0.35 |      0.33 |
| V10-TrendSchnell |  14 |   -76.2  |     45.2  | -121.4  |      -0.17 |   1.1  |   0.29 | -0.59 |     -0.69 |      0.41 |      0.36 |
| V11-GA1          |   8 |  -128.3  |      8.3  | -136.6  |      -0.34 |   0.48 |   0.17 | -2    |     -0.66 |     -0.04 |      0.5  |
| V12-GA2          |   9 |  -114.55 |      8.4  | -122.95 |      -0.27 |   0.48 |   0.16 | -1.71 |     -0.59 |     -0    |      0.56 |
| V13-GA3          |   8 |  -128.3  |      8.3  | -136.6  |      -0.34 |   0.48 |   0.17 | -2    |     -0.66 |     -0.04 |      0.5  |

Kosten: Brutto 115.6 USD, Gebühr 110.9 USD → Gebühr frisst 96 % des Brutto (Cloud-Full). Brutto je Trade +0.050 R, Gebühr je Trade 0.048 R.

Trennschärfe: Streuung je Trade 1.12 R. Um einen echten Vorteil von +0,10 R je Trade zu erkennen (80 % Macht, 5 % Fehlalarm), braucht man **982 Trades** pro Konto; für +0,20 R 246. Aktuell: 46.

## Hauptlinie nach Gruppen (nur beschreibend, kleine Zahlen, nicht zum Auswählen verwenden)

**symbol**

| symbol   |   n |   mittel_R |   brutto_R |   netto_usd |
|:---------|----:|-----------:|-----------:|------------:|
| EURUSD   |  13 |      -0.13 |      -0.07 |      -85.34 |
| USDJPY   |  19 |      -0.06 |       0.01 |      -58.15 |
| XAUUSD   |  14 |       0.21 |       0.22 |      148.1  |

**art**

| art         |   n |   mittel_R |   brutto_R |   netto_usd |
|:------------|----:|-----------:|-----------:|------------:|
| Ausbruch    |  22 |       0.18 |       0.23 |      200.72 |
| Ruecksetzer |  24 |      -0.16 |      -0.11 |     -196.11 |

**richtung**

| richtung   |   n |   mittel_R |   brutto_R |   netto_usd |
|:-----------|----:|-----------:|-----------:|------------:|
| LONG       |  25 |       0.05 |       0.1  |       63.8  |
| SHORT      |  21 |      -0.06 |      -0.01 |      -59.19 |

**grund**

| grund   |   n |   mittel_R |   brutto_R |   netto_usd |
|:--------|----:|-----------:|-----------:|------------:|
| Stopp   |  21 |      -1.01 |      -0.96 |    -1059.59 |
| Zeit    |  14 |       0.18 |       0.23 |      124.46 |
| Ziel    |  11 |       1.71 |       1.76 |      939.74 |

## Überlappung der Varianten mit der Hauptlinie (gleicher Einstieg)

| konto            |   n |   gleich_wie_haupt |   anteil |
|:-----------------|----:|-------------------:|---------:|
| Cloud-Full-B     |  33 |                 15 |     0.45 |
| Cloud-Lite       |  46 |                 45 |     0.98 |
| Muenze-1         |   9 |                  0 |     0    |
| Muenze-2         |   9 |                  0 |     0    |
| V01-FruehErnte   |  13 |                 12 |     0.92 |
| V02-WeiterStop   |  12 |                 11 |     0.92 |
| V03-EinSignal    |  11 |                 11 |     1    |
| V04-B-Ziel2      |  14 |                  6 |     0.43 |
| V05-B-Kurz       |  14 |                  6 |     0.43 |
| V06-SpaeteOR     |  10 |                  3 |     0.3  |
| V07-Streng       |  10 |                  7 |     0.7  |
| V08-Frisch       |  13 |                 13 |     1    |
| V09-TrendLangsam |  12 |                 12 |     1    |
| V10-TrendSchnell |  14 |                 12 |     0.86 |
| V11-GA1          |   8 |                  2 |     0.25 |
| V12-GA2          |   9 |                  2 |     0.22 |
| V13-GA3          |   8 |                  2 |     0.25 |
