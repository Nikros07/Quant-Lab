# Vorab-Festlegung H-WF1: Einheitlicher Walk-forward-Prüflauf aller Strategien

Festgelegt am 2026-11-30 (ca. 21:20 UTC), **bevor** ein Walk-forward, ein Test-p-Wert, Ulcer oder CDaR einer Strategie
gerechnet wurde. Bekannt sind nur die Zahlen aus früheren `run_all`-Läufen (Volllauf bis 2022, `results/SUMMARY_is.md`).
Nachtrag 21:05 UTC, weiterhin vor jedem Lauf: Kennung von H23 in **H-WF1** umbenannt (parallele Threads vergeben Nummern), Inhalt unverändert.
Das Ergebnis wird unverändert berichtet. Keine Festlegung unten wird nachträglich angepasst, keine Teilmenge ausgewählt.
Keine Anlageberatung; über echtes Geld entscheidet nur Nick.

## Frage
Halten die 34 registrierten Strategien (`strategies/`, Stand Branch `claude/project-thread-lascp5`, Commit 5c34278) einer
einheitlichen Walk-forward-Prüfung mit Embargo und Mehrfachtest-Korrektur stand, und welche halten das Geld sicher
(kleiner Drawdown nach Ulcer/CDaR)?

## Daten und Holdout
- Je Strategie genau die Daten wie in `scripts/run_all.py` (`mod.load()` oder `load_panel(tickers, start)`), Kosten nach
  `SPEC["cost_bps"]`, sonst 5 bps je Seite, Kosten-Multiplikator 1, Ausführung `open` (Signal am Schluss t, Handel zur
  Eröffnung t+1). Steuern nicht in der Walk-forward-Reihe (Volllauf-Steuer siehe `SUMMARY_is.md`).
- **Holdout ab 2023-01-01 bleibt zu.** Jedes Panel wird auf 2022-12-31 gekürzt, bevor `weights` gerufen wird. Das Skript
  bricht ab, wenn eine Rendite ab 2023-01-01 auftaucht. `results/holdout_log.json` wird nicht angefasst.
- Daten aus der Cloud (Yahoo über yfinance, Ken French). Ist eine Quelle nicht erreichbar, fällt die Strategie aus und wird
  als „Daten fehlen“ gelistet, ohne Ersatz.

## Verfahren je Strategie
1. Varianten = `base` + die vorab im SPEC festgelegten `variants` (höchstens 3). Keine neuen Varianten, keine neuen Parameter.
2. Kausalitätstest (`qlab.engine.check_causality`) auf `base`. Bei Verletzung: Strategie wird gerechnet, aber aus Rangliste
   und Tests genommen und als „Kausalität verletzt“ gelistet.
3. Renditereihen aller Varianten ab dem ersten Signal von `base`, Index = Handelstage von `base`.
4. Folds: `qlab.walkforward.make_folds(index, n_folds=5, train_ratio=0.5, anchored=True, embargo=21)`.
   Erste Hälfte nur Training, zweite Hälfte = 5 nicht überlappende Testfenster, je 21 Handelstage Embargo davor.
5. `qlab.walkforward.walk_forward(varianten, folds)` mit Standard-Score (Tages-Sharpe). Pro Fold wird die Variante mit dem
   besten Trainings-Sharpe nur im Testfenster gemessen. Bei nur einer Variante ist das einfach `base` in den Testfenstern.
   Die aneinandergehängten Testrenditen heißen **OOS-Reihe**.
6. Benchmark auf denselben OOS-Tagen: SPY (Buy&Hold, gleiche Engine und Kosten), wenn die OOS-Reihe ab 1993-03-01
   beginnt, sonst US-Gesamtmarkt nach Ken French (`MKT`), wie in `run_all.py`. RF aus `risk_free_daily` bzw. French-RF.

## Kennzahlen (OOS-Reihe und Benchmark auf denselben Tagen)
CAGR, Vol, Sharpe (Überrendite, annualisiert, `metrics.summarize`), MaxDD, Calmar, **Ulcer-Index**, **CDaR 5 %**,
Martin-Ratio (`qlab.riskmetrics`), längste Unterwasser-Phase (Tage). Dazu `median_test_rank` und `decay` des Walk-forward
(nur aussagekräftig bei mehr als einer Variante), Deflated Sharpe der OOS-Reihe mit Versuchszahl und Sharpe-Streuung aus dem
Versuchs-Register (nach Eintrag der H-WF1-Zeilen) und das 95-%-Perzentil des MaxDD im stationären Block-Bootstrap der OOS-Reihe
(`qlab.montecarlo.analyse_returns`, Horizont 2520 Tage, 5000 Pfade, Blocklänge 21, Seed 23).

## Tests und Mehrfachtest-Korrektur
Zwei Testfamilien, je einseitig, je über alle gültigen Strategien (m = Zahl der Strategien mit endlichem p-Wert):
- **F1 Sharpe-Vorsprung:** H0 Sharpe(OOS) ≤ Sharpe(Benchmark). p aus `qlab.stats.bootstrap_sharpe_diff`
  (n_boot 2000, Blocklänge 21, Seed 23).
- **F2 Alpha:** H0 Alpha ≤ 0 gegen die Benchmark. p = 1 − Φ(t), t = Newey-West-t aus `qlab.stats.alpha_tstat`.
Korrektur: **Holm** (α = 0,05) ist maßgeblich, Benjamini-Hochberg (q = 0,10) nur als Screening berichtet
(`qlab.multitest`). Holm-korrigierte p-Werte werden mit ausgegeben.

## Einstufung (fest, keine Auswahl der günstigsten Zelle)
- **Edge-Kandidat:** Holm-signifikant in F1 **und** F2, OOS-Sharpe > Benchmark-Sharpe und Deflated Sharpe ≥ 0,95.
  Auch dann nur Kandidat für einen eigenen Holdout-Test mit Nicks Freigabe, kein Handelssignal.
- **Sicherer Halter** (Erfolgsfall 2, beschreibend): Ulcer(OOS) ≤ 0,5 × Ulcer(Benchmark), OOS-Sharpe ≥ Benchmark-Sharpe − 0,10,
  OOS-CAGR > 0 und Bootstrap-p95 des MaxDD (10 Jahre) < 25 % (Grenze laut Projekt seit 2026-11-30).
- Sonst **kein Vorteil**.

## Rangliste
Haupt-Rangliste nach OOS-Sharpe. Daneben Rang nach Martin-Ratio und nach Ulcer (aufsteigend). Alle Strategien stehen drin,
keine wird weggelassen. Benchmarks stehen als eigene Zeilen dabei (nur beschreibend, nicht in den Tests).

## Versuchs-Register
Je gültiger Strategie genau ein Eintrag in `results/trials_ledger.csv`: Hypothese `H-WF1`, Variante `wf_oos`,
Tages-Sharpe der OOS-Reihe, Quelle `wf_all`. Das sind bis zu 34 zusätzliche Versuche, auch wenn sie stark mit den
bisherigen `run_all`-Einträgen korrelieren (konservativ: lieber zu viele Versuche zählen).

## Erwartung (ehrlich, vorab)
- Edge-Kandidaten nach Holm: **0** (frühere Läufe: PBO 0,47, DSR-Hürde ≈ Sharpe 0,9; kein Lauf kam dort hin).
- Sichere Halter: wenige, eher Trendfilter (`trend_ma12*`, `faber_gtaa`, `keller_paa_g12`, `antonacci_gem`) und
  Anleihen-/Risikoparitäts-Strategien. Schätzung 3 bis 8.
- `median_test_rank` bei Strategien mit Varianten um 0,5 (Auswahl unter Varianten bringt nichts).

## Ablage
`scripts/check_hwf1_wf_all.py`, `tests/test_hwf1_wf_all.py`, `results/HWF1_wf_all.csv`, `results/HWF1_wf_folds.csv`,
`results/SUMMARY_hwf1_wf_all.md`, Eintrag H-WF1 in `docs/HYPOTHESEN.md`, Bericht in `docs/LOGBUCH.md`.
