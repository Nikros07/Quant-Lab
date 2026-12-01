# H-MA — Makro-Regime-Allokation mit genetischer Optimierung (2026-11-30)

**Kurz:** Kein belegter Vorteil. Makrodaten + GA ergeben nach Steuer etwa die Sharpe von SPY Buy&Hold
(Median 0,49 vs. 0,48) bei weniger Rendite (6,5 % vs. 8,6 % p. a.) und kleinerem Drawdown (−18 % vs. −34 %).
Holdout ab 2023 bleibt **geschlossen** (Vorab-Regel H-MA3). Kein MT5-Export.

Vorab-Festlegung: `docs/HYPOTHESEN.md`, Block H-MA (Commit vor jeder Rechnung). Code: `strategies/_macro_regime.py`,
`qlab/genetic.py`, `scripts/run_macro_regime.py`, Tests `tests/test_macro_regime.py`.

## Aufbau
- 8 ETFs (SPY, QQQ, EFA, EEM, DBC | IEF, TLT, GLD) + Cash, monatlich, Handel zur Eröffnung des Folgetags, 5 bp, Abgeltungsteuer.
- 7 Merkmale (Yahoo, da FRED/CFTC gesperrt): Zinskurve, VIX-Laufzeitstruktur, VIX-Niveau, Kreditspanne (LQD/IEF),
  Dollar, Kupfer/Gold, Aktientrend. GA (Population 40, 15 Generationen) sucht 13 Gene NUR im Trainingsfenster.
- Walk-forward verankert ab 2007: Tests 2015-16, 2017-18, 2019-20, 2021-22 (zusammen 8 Jahre echtes Out-of-Sample).
- Modelle: A = Makro + Trend, B = nur Trend, C = nur Makro. 5 GA-Seeds (H-MA4), keine Auswahl unter Seeds.

## Ergebnis Out-of-Sample 2015–2022, nach Steuer (Median über 5 Seeds, Spannweite)
| Strategie | CAGR | Sharpe | MaxDD |
|---|---|---|---|
| A Makro + Trend (GA) | 6,5 % (5,0–9,2) | 0,49 (0,41–0,69) | −18 % (−15 bis −23) |
| B nur Trend (GA) | 5,5 % (2,2–9,2) | 0,40 (0,17–0,62) | −21 % (−17 bis −27) |
| C nur Makro (GA) | 6,1 % (4,1–7,8) | 0,46 (0,34–0,60) | −18 % (−16 bis −23) |
| Fester Trendfilter (L=10, ohne GA) | 5,5 % | 0,40 | −27 % |
| SPY Buy&Hold | 8,6 % | 0,48 | −34 % |
| 60/40 SPY/IEF | 5,5 % | 0,47 | −22 % |
| Gleichgewicht 8 ETFs | 4,5 % | 0,38 | −22 % |

## Prüfstand (Seed 20261130, die anderen Seeds in `results/H-MA_stats_dev_s*.json`)
- **H-MA1 widerlegt:** A vs. B +0,32 Sharpe, Bootstrap-p = 0,11 (Seeds: 0,11 / 0,68 / 0,15 / 0,50 / 0,65). In 2 von 5 Seeds ist B sogar besser.
- **H-MA2 knapp, nicht stabil:** Erster Seed besteht (A > fester Trendfilter, Testrang > 0,5 in 3/4 Fenstern), nur 2 von 5 Seeds insgesamt.
- **H-MA3 Edge widerlegt:** Deflated Sharpe 0,36–0,66 (nötig 0,95) bei ~7 860 bewerteten Genomen je Lauf. PBO 0,12–0,27 in 4 Seeds, 0,62 in einem.
  Zufallskontrolle (gleiche Investitionsquote, zufällige Termine): Median-Sharpe 0,51 ≥ A, p_random 0,17–0,70 → das Makro-*Timing* bringt nichts Messbares.
- **H-MA3 sicher widerlegt:** MaxDD −23 % ist mehr als 60 % des SPY-MaxDD (Grenze −20 %); Bootstrap-p95-MaxDD über 10 Jahre 32–40 % (Grenze 25 %).
- **H-MA4:** Median A 0,49 ≥ SPY 0,48 und Spannweite 0,29 < 0,3 → formal kein reiner Zufallstreffer, aber auch kein Vorsprung.
- Training vs. Test: GA-Sharpe im Training 1,0–1,4, im Test −0,5 bis 1,3. Typischer Überanpassungs-Schwund.

## Was daraus folgt
1. Freie Makrodaten (wie bei Apex Capital) verbessern einen Trendfilter nicht belegbar. Gleicher Befund wie Literatur (Goyal & Welch 2008).
2. Der GA wählt fast immer k = 1 (alles in den einen ETF mit dem stärksten Momentum) und Trendgewicht ≈ 0: Er passt sich an die Vergangenheit an, nicht an einen Mechanismus.
3. Stabil über alle Seeds ist nur der kleinere Drawdown (−15 bis −23 % statt −34 %), bezahlt mit ~2 Pp. Rendite p. a. Das leistet der bestehende Trendfilter-Korb (Phase 6, MT5-EA) einfacher und mit weniger Parametern.
4. Kein Kandidat fürs Echtgeld-Tor. Holdout 2023+ bleibt zu und steht für eine künftige, vorab registrierte Idee bereit.
