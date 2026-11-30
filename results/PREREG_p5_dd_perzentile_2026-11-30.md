# Vorab-Festlegung P5: Perzentile des maximalen Drawdowns (base1x) per Block-Bootstrap

Festgelegt am 2026-11-30 (Abteilung DAT, Welle 1), **bevor** ein Drawdown, Perzentil oder Bootstrap-Ergebnis gerechnet wurde. Das Ergebnis wird unverändert berichtet. Keine der Festlegungen unten wird nachträglich angepasst, keine Variante wird ausgewählt, alle werden berichtet. Zweck: Checkliste 3.3 (50/95/99-%-Perzentil des MaxDD gegen Nicks Grenze 20 %). Keine Anlageberatung; die Einordnung trifft Nick.

## Daten
- Quelle: `results/P2_basket_returns.csv` (Tagesrenditen, 8046 Zeilen, 1991-02-28 bis 2022-12-30, aufsteigend, Datum eindeutig). Es werden keine neuen Backtests gerechnet.
- Spalten: Varianten `A`, `B`, `C`, `D` aus Prüfblock P2 (A = Tage mit weniger als 8 Märkten verworfen; B = gefaltet; C = ohne BTC-USD, wie A; D = ohne BTC-USD, gefaltet). Je Variante `<V>_base1x` und als Vergleich `<V>_bh` (Buy & Hold).
- **Haupt-Variante: B** (die seit P2 gültige Kopfzahl-Konstruktion). A, C und D werden vollständig mitberichtet, als Messvarianten, ohne Auswahl.
- C und D haben je 4 Zeilen weniger Werte als A und B (8042 statt 8046). Regel: je Variante werden Zeilen mit fehlendem Wert in `<V>_base1x` oder `<V>_bh` entfernt (gepaart), die Zahl entfernter Zeilen wird berichtet.
- **Holdout:** Liegt irgendein Datum ab 2023-01-01 in der Datei, bricht das Skript ab (Fehlermeldung, kein Ergebnis).
- Annahme: Die Reihen sind Tagesrenditen, Kosten sind schon enthalten (wie in H12/P2). Es wird nichts neu gewichtet.

## Verfahren (stationärer Block-Bootstrap nach Politis und Romano, wie `scripts/check_h15_bootstrap.py`)
- Indexziehung wie `stationary_indices` in H15: an jedem Tag beginnt mit Wahrscheinlichkeit 1/L ein neuer Block an gleichverteilter Zufallsstelle der Quellreihe, sonst läuft der Block einen Tag weiter, zyklisch über den Rand (`% n_quelle`). Der erste Tag beginnt immer einen Block.
- **Mittlere Blocklängen L: 21 und 63 Handelstage.** Beide werden berichtet (H15 nutzt 60; hier laut Auftrag 21 und 63).
- **Pfadzahl: 10 000** je Kombination aus Variante, Blocklänge und Horizont.
- **Seed:** Hauptseed 50. Pfad b erhält `rng = np.random.default_rng([50, L, b])`, mit L = 21 bzw. 63 und b = 0 bis 9999. Der Seed wird nicht verändert; keine Seed-Suche. Eine Seed-Empfindlichkeit (Seeds 51 und 52, gleiche Regel) wird nur informativ mit 2000 Pfaden für Haupt-Variante B berichtet und fließt in keine Entscheidung ein.
- **Gepaart:** `<V>_base1x` und `<V>_bh` werden mit demselben Indexvektor gezogen.
- **Horizonte:** (1) volle Länge = Zeilenzahl der Variante nach Bereinigung (Variante A/B: 8046); (2) **10 Jahre = 2520 Handelstage** (fest, 10 × 252). Bei Horizont 2520 wird ein Indexvektor der Länge 2520 gezogen, die Startstellen kommen aus der gesamten Quellreihe.
- **Kennzahlen je Pfad:** `nav = cumprod(1 + r)` ohne Anfangswert 1 (wie H15 `kennzahlen`), `dd = nav / maximum.accumulate(nav) - 1`, **MaxDD = min(dd)** (negativ gespeichert).
- Ein Pfad mit nav ≤ 0 kann bei Tagesrenditen > −100 % nicht entstehen; sollte doch eine Rendite ≤ −1 vorkommen, bricht das Skript ab.

## Kennzahlen (je Variante, Serie base1x und bh, Blocklänge, Horizont)
1. **MaxDD-Perzentile 50, 95, 99** der Schadensgröße `S = −MaxDD` (in %, positiv). Das 95-%-Perzentil ist also der Schaden, den 95 % der Pfade nicht überschreiten (entspricht dem 5. Perzentil des negativ gespeicherten MaxDD). Berechnung mit `numpy.percentile(S, q)`, lineare Interpolation (Standard), q = 50, 95, 99.
2. **Anteil Pfade mit MaxDD schlechter als −20 %** (`MaxDD < −0,20`, strikt) und **schlechter als −30 %** (`MaxDD < −0,30`, strikt), als Anteil an allen 10 000 Pfaden.
3. Zum Vergleich der historische MaxDD derselben Reihe (ein Wert, gleiche Formel, Originalreihe).

## Einordnung (nur Beschreibung, Entscheidung trifft Nick)
- Grenze Nick: 20 % MaxDD. Berichtet wird, ob das 95- bzw. 99-%-Perzentil von `S` bei base1x unter oder über 20 % liegt, getrennt je Blocklänge und Horizont. Es gibt keine Bestehen-Schwelle und keine Auswahl der günstigsten Zelle. Für die Kurzfassung gilt die Haupt-Variante B; wenn Blocklängen oder Horizonte in verschiedene Richtungen zeigen, wird das so berichtet.
- Einschränkung: Der Bootstrap bewahrt Abhängigkeit nur innerhalb der Blöcke (Volatilitätscluster, Trendphasen länger als L gehen teilweise verloren); er zeigt keine Pfade, die in der Historie nicht vorkamen. Die Perzentile des vollen Horizonts sind keine Prognose.

## Ablage (Welle 2, genau nach dieser Festlegung)
- `scripts/check_p5_dd_perzentile.py`, `tests/test_p5_dd_perzentile.py`
- `results/P5_dd_perzentile.csv` (Spalten: variante, serie, blocklaenge, horizont_tage, n_pfade, seed, p50, p95, p99, anteil_unter_minus20, anteil_unter_minus30, maxdd_historisch, n_zeilen, n_entfernt)
- `results/SUMMARY_p5_dd_perzentile.md`
- Nachrechnung mit eigenem Code durch DAT-N nach dieser Festlegung; Abweichungen über 0,1 Pp werden gemeldet.
