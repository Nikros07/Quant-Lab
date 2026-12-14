# Ideen H-NS39 bis H-NS50 — Wellen, Muster & Zyklen (formalisiert)

Stand 2026-12-02. Nur Entwurf, noch NICHT in `docs/HYPOTHESEN.md` eingetragen (Eintrag mit Datum/Erwartung/Abbruch vor jedem Backtest nötig).
Ehrlicher Vorbehalt: Die meisten dieser Lehren sind subjektiv entstanden und wahrscheinlich Datenschürferei. Wert dieser Gruppe = saubere, testbare Negativ-Evidenz plus ein bis zwei mögliche Überraschungen.

## Gemeinsame Regeln für alle Ideen (gelten, wo nichts anderes steht)
- **Look-ahead-freier ZigZag (Baustein `causal_zigzag`):** Schwellwert θ = k×ATR(20) (k ∈ {3, 5}, vorab fest) ODER fester Prozentwert (8 %). Ein Hoch/Tief ist erst **bestätigt**, wenn der Schlusskurs um θ vom Extrem zurückgelaufen ist. Der Pivot trägt zwei Zeitstempel: `t_extrem` (wo er liegt) und `t_known` (Bestätigungstag). **Alle Regeln dürfen den Pivot erst ab `t_known` benutzen.** Das jüngste, unbestätigte Bein ist verboten. Pflicht-Test: Signale mit Daten bis t müssen identisch sein zu Signalen aus dem Gesamtlauf, abgeschnitten bei t (Kausalitätstest wie in `test_core.py`).
- **Handel:** Signal am Schluss t, Ausführung zur Eröffnung t+1, Kosten + Abgeltungssteuer, nur long/Cash (Short nur als „raus aus Markt“).
- **Pflichtkonkurrenten:** (1) Buy&Hold, (2) MA12-Baseline, (3) **Zufalls-Swings:** gleiche Pivot-Anzahl, gleiche Haltedauern, Zufallsstartpunkte (≥1000 Ziehungen, gleiche Investitionsquote), (4) Placebo-Zeitpunkte (Regelsignal um ±N Tage verschoben).
- **Mehrfachtest:** jede Parameterkombination zählt in `results/trials.json`; Deflated Sharpe / PBO über die ganze Gruppe (12 Ideen × Parameter). Parameter vor dem Test fixieren, ein Raster von höchstens 3 Werten je Idee.
- **Daten:** Yahoo-Tagesdaten (S&P 500, DAX, MSCI-World-ETF, ~20 liquide Korb-Märkte aus den 161 Symbolen). Walk-forward: Entdeckung bis 2023, Bestätigung ab 2024 auf frischen Daten, kein Zurückwählen.
- Gemeinsame Abbruchregel: Bestätigung nur, wenn nach Kosten+Steuer Sharpe oder Calmar über der Zufalls-Kontrolle (p95) UND über MA12 liegt UND in ≥ 2 von 3 Walk-forward-Fenstern positiv ist. Sonst „widerlegt“.

---

### H-NS39 — Elliott: Einstieg in Welle 3 (Fib 0,382–0,618)
- Familie: Wellen/Elliott
- Idee/Mechanismus: Nach Impuls (Welle 1) und Rücksetzer (Welle 2) soll die stärkste Welle folgen; Verlierer wären Verkäufer, die den Rücksetzer überextrapolieren. Wahrscheinlich nur ein verkleidetes „Rücksetzer im Aufwärtstrend kaufen“.
- Regel: Aus bestätigten Pivots P0(Tief) → P1(Hoch) → P2(Tief) prüfen: P2 > P0; Retracement (P1−P2)/(P1−P0) ∈ [0,382; 0,618]. Signal erst, wenn P2 bestätigt ist (`t_known`) UND Schluss > Schluss des Bestätigungstags + 0 (Umkehrkerze). Kauf Open t+1; Ausstieg bei Schluss < P2 (Regel verletzt) oder nach 60 Handelstagen. Welle-1-Mindestgröße: ≥ 3×ATR. „Welle 3 nie kürzeste“ erst bei Ausstieg prüfbar, nicht beim Einstieg (kein Look-ahead) — nur als Kontrollvariante.
- Daten: Tagesdaten reichen.
- Erwartung & Abbruch: Erwartung ≈ Trend-Beta in Verkleidung, kein Mehrwert gegen Zufalls-Swings mit gleichem Rücksetzer-Fenster. Abbruch: Rendite pro investiertem Tag nicht über p95 der Zufalls-Swings.
- Hauptrisiko: Pivot-Schwelle k ist ein versteckter Freiheitsgrad; ein Fib-Fenster [0,382–0,618] vs. zufälliges Fenster gleicher Breite [0,15–0,35] MUSS als Kontrolle mitlaufen.

### H-NS40 — Elliott: Welle-5-Erschöpfung (Ausstieg in Cash)
- Familie: Wellen/Elliott
- Idee/Mechanismus: Nach fünf Wellen (1-2-3-4-5) soll Korrektur folgen; Aussteigen vor ABC könnte Drawdown senken (Erfolgsfall 2). Gewinner: wer früh raus ist; Verlierer: späte Trendfolger.
- Regel: Aus bestätigten Pivots sechs Punkte P0..P5 mit Regelprüfung: P2 > P0, P4 > P1 (keine Überlappung), Welle 3 nicht die kürzeste von 1/3/5. Nach Bestätigung von P5 (`t_known`) → Cash ab Open t+1 bis Schluss > P5 (neues Hoch) oder 40 Tage. Overlay auf Buy&Hold bzw. MA12 (nur Ausstieg, nie Einstieg).
- Daten: Tagesdaten.
- Erwartung & Abbruch: Wenige Treffer (Wahrscheinlich < 15 pro Markt) → statistisch dünn. Erwartung: kein signifikanter Drawdown-Vorteil. Abbruch: Max-Drawdown nicht ≥ 3 Pp. besser als Zufalls-Cash-Fenster gleicher Länge und Häufigkeit, oder entgangene Rendite > Drawdown-Ersparnis.
- Hauptrisiko: Zu wenige Ereignisse; Pivot-Zählung ist uneindeutig (Rekursion) → nur die einfache 5-Pivot-Form zulassen.

### H-NS41 — Elliott: Ende der ABC-Korrektur
- Familie: Wellen/Elliott
- Idee/Mechanismus: Nach Abwärtsbein A, Gegenbein B, Abwärtsbein C mit C ≈ 1,0–1,618×A soll der Aufwärtstrend wieder einsetzen; Käufer von Panik-Ende. Praktisch: Kauf nach Bestätigung eines zweiten, nicht tieferen Tiefs mit Projektionsziel.
- Regel: Vorbedingung: übergeordneter Trend (Schluss > 200-Tage-Schnitt zu Beginn von A). Pivots H0 → A-Tief → B-Hoch → C-Tief bestätigt; Bedingung: Länge(C)/Länge(A) ∈ [0,9; 1,7]; B-Retracement ∈ [0,382; 0,786]. Kauf Open t+1 nach Bestätigung des C-Tiefs; Ausstieg bei Schluss < C-Tief oder nach 60 Tagen oder bei B-Hoch-Überschreitung+10 %.
- Daten: Tagesdaten.
- Erwartung & Abbruch: Erwartung ≈ „Dip im Aufwärtstrend kaufen“, evtl. mit leichtem Mean-Reversion-Rest. Abbruch: Nicht besser als Zufalls-Tiefs (gleicher Trendfilter, gleiche Haltedauer) und nicht besser als einfacher „Schluss > MA10“-Wiedereinstieg.
- Hauptrisiko: Weites Fenster für C/A (0,9–1,7) passt fast jede Korrektur; Freiheitsgrade stark begrenzen.

### H-NS42 — Harmonische Muster (Gartley, Bat)
- Familie: Muster/Harmonisch
- Idee/Mechanismus: XABCD-Verhältnisse (Gartley: B = 0,618 XA, D = 0,786 XA; Bat: B ≤ 0,5 XA, D = 0,886 XA) markieren angeblich „potenzielle Umkehrzonen“ (PRZ). Es gibt keinen belegten Akteur-Mechanismus; Verlierer wären allenfalls Panikverkäufer am Tief.
- Regel: Fünf bestätigte Pivots X,A,B,C,D (bullisch: D tiefster Punkt). Toleranz ±3 % je Verhältnis (fest). Kauf Open t+1 nach `t_known` des D-Pivots (also erst nach Rückprall um θ — damit liegt der Einstieg realistisch NACH dem Tief). Ziel: 0,382×AD, Stop: Schluss < X. Variante Bat getrennt.
- Daten: Tagesdaten; Pivot-Schwelle k ∈ {3, 5}.
- Erwartung & Abbruch: Erwartung null. Kontrolle: Zufalls-Verhältnisse (gleiche Toleranz-Breite, verschobene Zielwerte z. B. D = 0,5/0,7 XA) müssen ähnlich gut sein — ist das so, ist es widerlegt. Abbruch: Gartley-Treffer nicht besser als p95 der Zufalls-Verhältnisse.
- Hauptrisiko: Mit ±3 % Toleranz trifft fast jede 5-Pivot-Folge ein Muster; sehr hohe Mehrfachtest-Last (Muster × Toleranz × Schwelle).

### H-NS43 — Fibonacci-Retracement-Reaktion als Zufalls-Kontrolltest
- Familie: Muster/Fibonacci (Kontrolltest)
- Idee/Mechanismus: Reagiert der Kurs an 0,382/0,5/0,618 häufiger (Abpraller) als an beliebigen anderen Quoten? Test des Kerndogmas — nicht (primär) als Strategie. Falls es wirkt: Selbsterfüllung durch Order-Cluster.
- Regel: Für jeden bestätigten Swing (Bein ≥ 5×ATR) Retracement-Quoten q ∈ {0,10…0,90 in 0,05er Schritten} messen: Anteil „Umkehr-Schluss innerhalb ±0,02 um q, dann Fortsetzung ≥ 1×ATR bevor Bruch von q−0,05“. Fib-Quoten (0,382/0,5/0,618) vs. alle 15 Nicht-Fib-Quoten; Permutationstest über Quoten-Etiketten. Strategie-Version: Kauf Open t+1 nach Berührung + Umkehrkerze an Fib-Quote, sonst nichts.
- Daten: Tagesdaten; zusätzlich Stunden-Daten (Yahoo bis 730 Tage) nur als Zusatzprüfung.
- Erwartung & Abbruch: Erwartung: Fib-Quoten nicht verschieden von Nicht-Fib-Quoten (p > 0,05 nach Bonferroni über 3 Fib-Quoten). Abbruch/Widerlegung = erwartetes Ergebnis; Bestätigung nur bei Permutations-p < 0,01 UND Wiederholung auf frischen Daten.
- Hauptrisiko: Retracements sind selbst durch Pivot-Definition verzerrt (Schwellen erzeugen Quoten-Häufungen) → Zufalls-Pfade (Bootstrap/GARCH) mit gleicher Pivot-Logik als Nullverteilung zwingend.

### H-NS44 — Fibonacci-Zeitzonen
- Familie: Zyklen/Fibonacci-Zeit
- Idee/Mechanismus: Wendepunkte sollen nach 8/13/21/34/55/89 Handelstagen ab einem Haupt-Pivot häufen. Kein Mechanismus außer Selbsterfüllung; wohl reines Zahlen-Mystik-Kuriosum, wird als Negativ-Kontrolle genutzt.
- Regel: Ab jedem bestätigten Haupt-Pivot (Bein ≥ 5×ATR) Zähler t0 = `t_extrem`. Messen: Anteil weiterer bestätigter Pivots, deren `t_extrem` auf Tag t0+F (±1) fällt, F ∈ Fibonacci-Zahlen vs. gleich viele zufällige Tageszahlen (Permutation). Strategie-Variante: Zwischen Zonen halten, in Zone (Tag t0+F) auf Cash (Overlay) → gleiche Investitionsquote als Zufalls-Kontrolle.
- Daten: Tagesdaten.
- Erwartung & Abbruch: Erwartung: Trefferquote = Zufallsquote. Abbruch: Permutations-p ≥ 0,05 nach Bonferroni (6 Fib-Zahlen).
- Hauptrisiko: Mit ±1 Tag und 6 Zahlen deckt man ca. 17 % aller Tage ab — hohe Zufallstrefferquote; Nullverteilung muss exakt gleiche Abdeckung haben.

### H-NS45 — Hurst-Exponent als Regime-Schalter
- Familie: Zyklen/Persistenz
- Idee/Mechanismus: H > 0,5 = persistent (Trendfolge nutzt), H < 0,5 = antipersistent (Mean-Reversion). Erwartung: Trendfilter MA12 nur bei hohem H laufen lassen, bei niedrigem H Cash/anderes. Verlierer: Trendfolger in Seitwärtsphasen.
- Regel: Rollendes H aus Tagesrenditen (R/S oder DFA, 252-Tage-Fenster, nur Daten ≤ t), monatlich berechnet. Overlay: MA12-Signal gilt nur, wenn H_t ≥ Median der eigenen bisherigen Historie (expandierend, kein Blick nach vorn); sonst Cash. Kontrolle: Zufallsregime (gleiche Quote Cash-Tage, zufällig/blockweise gesetzt).
- Daten: Tagesdaten reichen; langes Fenster nötig (≥ 252 Tage), Schätzer-Bias bei kleinem N bekannt.
- Erwartung & Abbruch: Erwartung: H schwankt um 0,5 ±0,05, Signal ≈ Rauschen. Abbruch: Sharpe nicht > Block-Bootstrap-Zufallsregime p95 und Rendite verliert gegen reines MA12.
- Hauptrisiko: H-Schätzung ist selbst extrem verrauscht; Fenster, Schätzmethode (R/S/DFA) und Schwelle sind Freiheitsgrade → nur DFA, 252 Tage, Median-Schwelle zulassen.

### H-NS46 — Zyklus-Phase (Fourier/Hilbert); Kondratieff als Kuriosum
- Familie: Zyklen/Spektral
- Idee/Mechanismus: Dominanter Zyklus (z. B. 20–60 Tage) per kausalem Filter extrahiert; Kauf in aufsteigender Phase. Gewinn nur, wenn Zyklen stabil sind — bei Finanzdaten meist nicht (Spektrum ≈ rosa Rauschen).
- Regel: Kausaler Bandpass (Ehlers-Stil, nur Vergangenheit, kein FFT über Zukunftsdaten!). Phase via Hilbert-ähnlichem Quadratur-Filter auf Daten ≤ t. Kauf bei Phase ∈ [270°, 360°) (aufsteigend), Cash sonst; Open t+1. Zusatzcheck: Spektraler Peak per Periodogramm auf Fenster ≤ t, Signifikanz gegen AR(1)-Surrogate. Kondratieff (50–60 Jahre): nur als Satz in der Auswertung („Datenlage: ~3 Zyklen, nicht testbar“), kein Backtest.
- Daten: Tagesdaten reichen (lange Historie ≥ 20 Jahre für Index-ETFs/Indizes über Yahoo-Index-Symbole).
- Erwartung & Abbruch: Erwartung: Phasen-Strategie ≈ Zufalls-Timing; Spektralpeaks nicht signifikant gegen Surrogate. Abbruch: Sharpe nicht über Phasen-Randomisierung (Phase um Zufallsoffset verschoben, gleiche Quote 25 %) p95.
- Hauptrisiko: Randeffekt des Filters (Endpunkt-Problem, Repainting) täuscht Vorhersage vor → Kausalitätstest bei Abschneiden besonders streng; Wahl Periodenband ist Freiheitsgrad.

### H-NS47 — Chartformationen: Kopf-Schulter, Dreieck, Flagge (Ausbruch)
- Familie: Muster/Klassisch
- Idee/Mechanismus: Konsolidierungs-Ausbruch aus Formationen = Orderstau; Verlierer: Gegenpositionen, die ausgestoppt werden. Ähnlich Donchian-/Range-Breakout, daher Gefahr der Verdoppelung bekannter Breakouts (H-AA4 deckt falsche Ausbrüche).
- Regel (nur bestätigte Pivots): (a) umgekehrte Kopf-Schulter: drei Tiefs L1, L2(Kopf, tiefer ≥ 1×ATR), L3 ≈ L1 (±1×ATR), Nackenlinie = Hochs dazwischen; Kauf Open t+1 nach Schluss > Nackenlinie. (b) Aufsteigendes Dreieck: ≥ 2 Hochs auf gleichem Niveau (±0,5×ATR), steigende Tiefs; Kauf bei Schluss > Hochs. (c) Flagge: Mast ≥ 4×ATR in ≤ 10 Tagen, danach 5–15 Tage Gegenkanal mit Retracement ≤ 0,5; Kauf bei Schluss > Kanal-Oberkante. Stop jeweils unter Formationstief; Ziel = Formationshöhe projiziert.
- Daten: Tagesdaten.
- Erwartung & Abbruch: Erwartung: kein Vorteil über generischem 20-Tage-Hoch-Breakout (gleiche Haltedauer, gleiche Trendbedingung). Abbruch: Rendite/Tag nicht über p95 von Zufalls-Ausbrüchen und nicht über 20-Tage-Donchian.
- Hauptrisiko: Toleranzen (±0,5×ATR) sind Stellschrauben; jede der drei Formationen einzeln zählen (3 Trials × Parameter).

### H-NS48 — Gann / Runde Zahlen als Support-Resistance
- Familie: Muster/Preisniveaus
- Idee/Mechanismus: Limit-/Stop-Orders clustern an runden Zahlen (z. B. 1000er-/500er-Marken im DAX/S&P) → Kurs „klebt“ oder dreht dort; dokumentierter Rundzahl-Effekt (Preis-Cluster). Gann-Winkel/Quadrate werden wegen fehlender Objektivität nicht getestet, nur die messbare Rundzahl-Variante und „Gann 50 %-Level“ (Mitte zwischen Hoch/Tief).
- Regel: Niveau R = nächste Rundzahl (Raster: S&P 100/500; DAX 500/1000; skaliert am Preisniveau, vorab fest). Ereignis: Tief des Tages T ≤ R+0,1 %·R und Schluss > R → Kauf Open t+1 (Abpraller) ; Gegenversion: Schluss < R → Cash (Durchbruch). Nullverteilung: gleiche Regel an zufälligen „Fake-Niveaus“ (R + Zufallsoffset zwischen 20–80 % des Rasters).
- Daten: Tagesdaten (Hoch/Tief/Schluss); Intraday-Tiefs wären genauer, aber nicht nötig.
- Erwartung & Abbruch: Erwartung: Randeffekt klein (bekannt aus Literatur nur in Kleinwerten/Einzelaktien), Index kaum. Abbruch: Abpraller-Rendite an echten Niveaus nicht über p95 der Fake-Niveaus.
- Hauptrisiko: Wenige Berührungen pro Jahr; Raster-Wahl passt sich an Daten an → nur zwei Raster zulassen.

### H-NS49 — Wyckoff-Akkumulation (formalisiert)
- Familie: Muster/Marktstruktur
- Idee/Mechanismus: Nach langem Abwärtstrend Range mit Selling Climax (SC), Automatic Rally, Secondary Test (ST), Spring (kurzer Bruch des Tiefs mit Rückschluss in die Range) und Sign of Strength (SOS) → Kauf. Mechanismus: starke Hände sammeln von schwachen Händen ein; Verlierer: Verkäufer im Panikbruch.
- Regel: Vorbedingung: Schluss < 200-Tage-Schnitt und Drawdown vom 252-Tage-Hoch ≥ 20 %. SC: Tag mit Volumen ≥ 2×Median(60) und Range ≥ 2×ATR, Schluss im oberen Drittel der Tagesspanne. Range = [SC-Tief, AR-Hoch] (AR = Hoch der nächsten 5–10 Tage, erst nach Ablauf bekannt). ST: Rückkehr zum SC-Tief ±1×ATR bei Volumen < 70 % des SC. Spring: Schluss unter SC-Tief ≤ 2 Tage, dann Schluss zurück in Range. SOS: Schluss > AR-Hoch bei Volumen ≥ 1,5×Median. Kauf Open t+1 nach SOS. Stop: Spring-Tief. Alle Elemente nur aus Daten ≤ t, strikt sequenziell.
- Daten: Tagesdaten + Volumen (Yahoo-Volumen für Indizes oft 0 → ETFs SPY/EXS1/EWG nutzen).
- Erwartung & Abbruch: Erwartung: sehr seltene Ereignisse (<10 über 20 Jahre pro Markt), statistisch nicht beweisbar. Abbruch: < 30 Ereignisse über Gesamtkorb → „nicht testbar“; sonst Rendite nicht über p95 von „Kauf nach 20 % Drawdown + erstem Schluss über Range“-Kontrolle.
- Hauptrisiko: Sequenz mit 5 Bedingungen = fast garantiert überangepasst; Ereigniszahl zu klein; Volumenqualität.

### H-NS50 — Dow-Theorie-Bestätigung (zwei Indizes + Pivots)
- Familie: Muster/Trendstruktur
- Idee/Mechanismus: Trend nur gültig, wenn zwei verwandte Indizes (US: S&P 500 + Dow Transports/Russell 2000; EU: DAX + Euro Stoxx 50 oder STOXX Europe 600) beide höhere Hochs/Tiefs bestätigen (Nicht-Bestätigung = Divergenz → Warnung). Mechanismus: Breite statt Einzelbewegung; Verlierer: Trendfolger, die Divergenz ignorieren.
- Regel: Mit bestätigten Pivots (k = 3×ATR) je Index: Aufwärtstrend = letztes bestätigtes Hoch > vorletztes UND letztes Tief > vorletztes. Long nur, wenn BEIDE Indizes im Aufwärtstrend; Cash, wenn beide im Abwärtstrend oder bei Divergenz (einer oben, einer unten) → Halbposition oder Cash (vorab: Cash). Wechsel erst nach Bestätigung (kein Blick auf das aktuelle Bein), Open t+1.
- Daten: Tagesdaten (S&P 500 ^GSPC, ^DJT/IWM, ^GDAXI, ^STOXX50E).
- Erwartung & Abbruch: Erwartung: ähnlich MA12-Trendfilter, evtl. etwas kürzere Reaktionszeit; Drawdown-Vorteil möglich (Erfolgsfall 2). Abbruch: Nicht besser als Einzelindex-Version derselben Pivot-Regel UND nicht besser als MA12 bei gleicher Investitionsquote (Zufalls-Regime-Kontrolle).
- Hauptrisiko: Pivot-Schwelle verzögert Signale (typisch 4–8 Wochen) → Rendite-Verlust gegen Buy&Hold; wenige Regimewechsel (Stichprobe klein).

---
**Fazit:** Die Gruppe ist überwiegend als Negativ-Kontrolle gedacht; Fib-Retracement/Zeit (H-NS43/44), Harmonische (H-NS42) und Gann (H-NS48) dienen vor allem dazu, Zufallsstreuung der Pivot-Logik selbst zu messen. Realistische Resthoffnung für Erfolgsfall 2 (Drawdown) liegt bei H-NS40 (Welle-5-Ausstieg), H-NS45 (Hurst-Regime) und H-NS50 (Dow-Bestätigung) — jeweils nur als Overlay und mit Zufalls-Regime-Kontrolle gleicher Investitionsquote.
