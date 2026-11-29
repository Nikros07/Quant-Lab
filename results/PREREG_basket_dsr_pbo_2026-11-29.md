# Vorab-Festlegung: Deflated Sharpe und PBO für den Korb base1x

Festgelegt am 2026-11-29 von der Geschäftsführung, **bevor** eine Zahl gerechnet wurde. Das Ergebnis wird unverändert berichtet. Weder die Zählregel noch die Varianz noch die Schwellen werden nachträglich angepasst.

## Daten
- Nur die vorhandenen Tagesrenditen `results/H*_basket_returns.csv` und `results/P2*`, bis 2022-12-30. Liegt ein Datum ab 2023-01-01 vor, bricht das Skript ab, denn der Holdout ist gesperrt.
- Es werden keine neuen Backtests gerechnet.

## Zählregel für die Versuche
1. Jede Spalte einer Korb-Renditedatei, die eine eigene Signal- oder Risikovariante ist, zählt als ein Versuch.
2. Nicht gezählt werden: `bh` und `bh_basket` (Vergleich) und `base1x`, das in allen Dateien zusammen nur einmal zählt.
3. Die 21 Entscheidungstag-Varianten aus H16 (`phi00`–`phi20`) zählen als **eine** Gruppe. Doppelte Spalten (H20 `tranche21` = H16) zählen einmal.
4. Versuche ohne Tagesrenditen (H1–H9, H18 und andere) kommen nur als Zählung mit Begründung in `results/trials_manual.csv`, ohne Sharpe-Wert. Sie gehen in die Versuchszahl n ein, nicht in die Varianz.
5. **Haupt-n** = 113 (Register) + nachgetragene Korb-Versuche + Zählliste. Zusätzlich wird mit n = 137, 170, 190 und 250 gerechnet und mit der Variante „H16 als 21 Versuche“.

## Varianz der Versuchs-Sharpes
- Es wird mit beiden Varianten gerechnet, beide werden berichtet:
  - (a) über alle Sharpes aus Register und Nachtrag
  - (b) nur über die Korb-Varianten

## Schwellen (Einordnung; die Entscheidung trifft Nick)
- **DSR:** ab 0,95 bestanden, 0,90–0,95 grenzwertig, unter 0,90 nicht bestanden.
- **PBO (CSCV):** bis 0,2 gering, 0,2–0,5 mäßig, über 0,5 ist Überanpassung wahrscheinlich.
- **PBO-Läufe:** mit 16 Scheiben auf allen Korb-Spalten (gemeinsame Tage), ein zweiter Lauf ohne `phi*` und `tranche*`, ein dritter mit 8 Scheiben zur Stabilitätsprüfung.
- **Einschränkung:** Der PBO prüft die Auswahl innerhalb der Varianten, nicht den Vergleich mit Buy & Hold.

## Ablage
- `results/trials_backfill.csv` ist neu. `results/trials_ledger.csv` bleibt unverändert.
- Weitere Ablagen: `results/BASKET_DSR_PBO.csv` und `results/SUMMARY_basket_dsr_pbo.md`.
