# ENTWURF (nicht festgelegt, nicht gerechnet, Nummer noch offen) – Wie empfindlich sind die P6-Ergebnisse gegenüber CFD-Finanzierung?

**Status: Entwurf vom 2026-12-12 (Nachtschicht).** Noch keine gültige Vorab-Festlegung. Gültig wird der Plan erst, wenn Nick ihn freigibt und er vor jeder Rechnung committet ist. Bis dahin wird nichts davon gerechnet. Keine Anlageberatung.

## Anlass
- P6 (`results/SUMMARY_p6_exposure_dd.md`) rechnet ohne Finanzierungskosten: r_f = f · r, Rest Cash mit 0 % Zins. Das liegt nah am ETF-Weg.
- Für den CFD-Weg nennt `docs/PHASE7-FAKTEN.md` (Abschnitt 2.6) eine Finanzierung von etwa 6,5–7 % p. a. des Nominalwerts in Long-Phasen. H18 hat Finanzierung schon modelliert (US-RF + 2,5 % Aufschlag), aber nur für f = 1,0 und ohne Bootstrap-Perzentile.
- Frage: Ändert sich durch die Finanzierung, welches größte f des P6-Rasters p95-MaxDD ≤ 20 % hält, und wie stark sinkt die Median-CAGR?

## Vorschlag Daten und Rechnung (zu prüfen vor der Festlegung)
- Positionen identisch zu base1x Variante B (wie P5/P6), Daten bis 2022-12-30, Holdout ab 2023 gesperrt.
- Zwei Wege, je Tag d: ETF `r_d = f · pos_d · m_d` (wie P6) und CFD `r_d = f · pos_d · (m_d − c / 252)`, mit c fest **6,5 % und 7,0 % p. a.** (aus PHASE7-FAKTEN, kein Raster, keine Auswahl). Rest Cash 0 % in beiden Wegen.
- Offener Punkt: Dafür braucht es den täglichen Investitionsgrad pos_d. `P2_basket_returns.csv` enthält nur Renditen; pos_d müsste über den Code aus H18 (`scripts/check_h18_costs.py`, Sleeve mit `long_financing`) neu erzeugt werden. Vorher prüfen: Die ETF-Reihe muss `B_base1x` aus P2 exakt reproduzieren, sonst Abbruch.
- Bootstrap genau wie P6: stationärer Block-Bootstrap, L 21 und 63, Horizonte 2520 und volle Länge, 10 000 Pfade, Seed 50, Pfad b mit `default_rng([50, L, b])`, gepaart über f und Weg. Raster f wie P6 (1,0 bis 0,3).
- Kennzahlen wie P6 (p50, p95, p99, Anteil < −20 %, Median-CAGR, historischer MaxDD und CAGR). Regressionsprüfung: ETF-Weg muss P6 exakt reproduzieren.

## Auswertung (nur Beschreibung)
- Je (Weg, c, L, Horizont) das größte f mit p95 ≤ 20 % und die Median-CAGR daneben. Keine Bestehen-Schwelle, keine Zelle wird ausgewählt.
- Erwartung vorab (kein Kriterium): Die Finanzierung senkt vor allem die Rendite; der Drawdown steigt leicht, weil Long-Phasen Geld kosten.

## Einschränkungen (vorab bekannt)
- Dividendenausgleich bei CFDs nicht modelliert (wie H18), Spread und Steuer nicht enthalten, Finanzierungssatz in Wirklichkeit variabel (Referenzzins + Aufschlag).
- Gleiche Grenzen des Block-Bootstraps wie P5/P6.

## Ablage (wenn freigegeben)
- Skript, Tests, CSV und SUMMARY mit eigener Nummer (P7 ist schon für `PREREG_p7_risikogleich` vergeben); vorher Eintrag in `docs/HYPOTHESEN.md`.
