# P7: Korb gegen Markt bei gleichem Drawdown (Festlegung vor dem Lauf)

Geschrieben am 2026-12-12, **bevor** eine skalierte Benchmark-Reihe oder eine Zahl dieser Frage berechnet wurde.
Bekannt waren vorher nur P3 (unskalierte Reihen, Preisindizes) und P6 (Korb skaliert, Cash zu 0 %).

## Frage
Bringt der Korb `B_base1x` mehr Rendite als ein Marktindex, wenn beide auf **denselben historischen MaxDD** gebracht
werden? Das ist CLAUDE.md, Erfolgsfall 2: „ungefähr Marktrendite oder besser nach Risiko".

## Daten
- Korb: `results/P2_basket_returns.csv`, Spalte `B_base1x` (Variante B, wie P5/P6).
- Vergleich 1: S&P 500, Preisindex ^GSPC (ohne Dividenden), wie P3.
- Vergleich 2: MSCI World, Preisindex `^990100-USD-STRD` (ohne Dividenden), wie P3.
- Vergleich 3 (**Hauptsicht**): US-Gesamtmarkt mit Dividenden, Tagesrendite = `Mkt-RF + RF` aus Fama-French
  (`F-F_Research_Data_Factors_daily`, lokal im Cache).
- Cash: US-RF (Fama-French), `risk_free_daily`.
- Zeitraum: gemeinsame Handelstage aller Reihen, Start frühestens 1991-02-28, Ende **2022-12-30**. Der Holdout ab
  2023 bleibt zu. Ausrichtung über NAV auf gemeinsame Tage wie P3 (`returns_on`).

## Rechnung (fest)
1. Skalierung mit Cash zu RF, täglich gleicher Anteil: `r_w = w·r + (1 − w)·rf`.
2. Korb-Anteile f ∈ {1,0; 0,7; 0,5} (1,0 = heutige Strategie, 0,7 und 0,5 = die P6-Kandidaten).
3. Für jedes f und jeden Vergleich wird w ∈ [0, 1] per Bisektion so gesucht, dass MaxDD(Vergleich, w) =
   MaxDD(Korb, f) (Toleranz 1e-6). Ist der Vergleich bei w = 1 schon flacher, gilt w = 1 und das wird markiert.
4. Berichtet je Zelle: w, CAGR Korb, CAGR Vergleich, Differenz, Sharpe (Überschuss über RF, annualisiert) beider,
   Calmar (CAGR / MaxDD).
5. Beschreibend zusätzlich: dieselbe Rechnung getrennt für 1991–2006 und 2007–2022 (Abgleich je Hälfte neu).
6. Keine weiteren Varianten, kein anderes Raster, keine Auswahl der günstigsten Zelle.

## Erwartung (vor dem Lauf)
Korb bei gleichem MaxDD vor allen drei Vergleichen, gegen die Preisindizes deutlich (> 2 Pp/Jahr), gegen den
Gesamtmarkt mit Dividenden kleiner (grob 1–3 Pp/Jahr).

## Gegenfall (vor dem Lauf festgelegt)
Hauptsicht = Vergleich 3, f = 1,0, voller Zeitraum.
- CAGR-Differenz ≤ 0: **Erfolgsfall 2 nach Risiko nicht belegt**, so wird es berichtet.
- CAGR-Differenz > 0: nur „beschreibend vorn", kein Beleg für einen Vorteil (siehe Grenzen).

## Grenzen (werden mitberichtet)
- Der historische MaxDD hängt an einem einzigen Ereignis (meist 2008). Trendfilter meiden genau solche Crashs, der
  Abgleich ist darum günstig für den Korb. Sharpe ist die zweite Sicht, die nicht an einem Ereignis hängt.
- `base1x` wurde auf diesen Daten ausgesucht (H-Reihe ab 1991). Das ist ein In-Sample-Vergleich.
- Die Korb-Märkte sind großteils Preisreihen ohne Dividenden; gegen Vergleich 3 ist der Korb also benachteiligt,
  gegen 1 und 2 ungefähr gleich behandelt.
- Die Mischung mit Cash ist für die Vergleiche kostenfrei gerechnet (leicht günstig für die Vergleiche).
- Keine Steuer, keine CFD-Kosten (die stehen in H18).
