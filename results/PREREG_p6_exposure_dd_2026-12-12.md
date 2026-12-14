# Vorab-Festlegung P6: Welcher Exposure-Anteil hält das 95-%-Perzentil des MaxDD unter 20 %? (base1x)

Festgelegt am 2026-12-12, **bevor** eine skalierte Reihe, ein Drawdown oder ein Bootstrap-Ergebnis dieser Frage gerechnet wurde. Das Ergebnis wird unverändert berichtet. Nichts unten wird nachträglich angepasst, keine Zelle wird ausgewählt. Keine Anlageberatung; die Einordnung trifft Nick. Anlass: P5 zeigt, dass die 20-%-Grenze bei vollem Exposure nicht verlässlich hält (p95 25–31 %). Diese Rechnung beschreibt nur, wie stark ein kleinerer Anteil den Drawdown senkt und was das an Rendite kostet. Sie ändert weder Strategie noch EA noch Kennzahlen des Korbs.

## Daten
- Quelle wie P5: `results/P2_basket_returns.csv`, Spalte `B_base1x` (Variante B, 8046 Zeilen, 1991-02-28 bis 2022-12-30). Keine neuen Backtests. Holdout ab 2023-01-01: Liegt ein Datum ab dort in der Datei, bricht das Skript ab.
- Es wird nur Variante B gerechnet (Hauptvariante aus P5), nichts anderes wird ausgewählt oder weggelassen.

## Skalierung
- Exposure-Anteil `f` aus dem Raster **1,0; 0,9; 0,8; 0,7; 0,6; 0,5; 0,4; 0,3**. Skalierte Tagesrendite `r_f = f · r` (täglich auf den Anteil f nachgeführt, der Rest liegt in Cash mit **0 % Zins**, bewusst vorsichtig: ein echter Cash-Zins würde die Rendite etwas anheben).
- Vereinfachungen (werden im Bericht genannt): keine zusätzlichen Kosten für das Nachführen, keine Steuer, kein Hebel. `f = 1,0` muss die P5-Zahlen für Variante B, base1x, Seed 50 exakt reproduzieren (Regressionsprüfung, bricht bei Abweichung ab).

## Verfahren
- Stationärer Block-Bootstrap mit denselben Funktionen wie P5 (`stationary_indices`, `max_drawdown` aus `scripts/check_p5_dd_perzentile.py`), mittlere Blocklängen **L = 21 und 63**, Horizonte **2520 Tage (10 Jahre)** und **8046 Tage (volle Länge)**, **10 000 Pfade**, Seed 50, Pfad b mit `default_rng([50, L, b])`. Für alle `f` derselbe Indexvektor je Pfad (gepaart); skaliert wird erst nach der Ziehung.
- Kennzahlen je (f, L, Horizont): Schaden `S = −MaxDD` in %, Perzentile p50, p95, p99 (`numpy.percentile`, linear); Anteil Pfade mit MaxDD schlechter als −20 % (strikt); historischer MaxDD und historische CAGR der skalierten Reihe (Cash 0 %); Median der Endrendite je Pfad als Renditemaß der Bootstrap-Pfade (Median von `nav[-1]^(252/Horizont) − 1`).

## Auswertung (nur Beschreibung, keine Bestehen-Schwelle)
- Beantwortet wird: Für welches größte `f` des Rasters liegt p95 von S **unter oder bei 20 %**? Getrennt je L und je Horizont; gibt es keinen Wert im Raster, wird das so berichtet. Das größte f wird nicht interpoliert und nicht feiner gerastert.
- Daneben stehen in derselben Tabelle die Renditekosten (CAGR historisch und Bootstrap-Median) je f.
- Einschränkungen (wie P5): Block-Bootstrap bewahrt Abhängigkeit nur innerhalb der Blöcke, zeigt keine Pfade außerhalb der Historie, die Perzentile sind keine Prognose. Ein p95 von 20 % heißt, dass in etwa 5 von 100 Pfaden die Grenze trotzdem überschritten wird; p99 wird mitberichtet.

## Ablage
- `scripts/check_p6_exposure_dd.py`, `tests/test_p6_exposure_dd.py`
- `results/P6_exposure_dd.csv`, `results/SUMMARY_p6_exposure_dd.md`
- Eintrag in `docs/LOGBUCH.md` und `docs/HYPOTHESEN.md` nach dem Lauf.
