# Übergabe 2026-11-30 (Integrations-Lauf)

Für künftige Agenten: Stand nach dem parallelen Arbeitsabend vom 2026-11-30. Zuerst `CLAUDE.md`, `docs/LOGBUCH.md` und `docs/ROADMAP.md` lesen.

## Was heute zusammengeführt wurde
Branch `integration/2026-11-30` (von `main`), Merge-Reihenfolge laut QA:

| PR | Branch | Inhalt |
|---|---|---|
| #3 | `claude/project-thread-lascp5` | Prüfstand: `qlab/multitest.py`, `riskmetrics.py`, `montecarlo.py`, `walkforward.py`, `overlays.py` (Drawdown-Bremse) mit Tests |
| #6 | `claude/project-thread-09gpvm` | Prüfstand-Fix fehlender Open in `qlab/engine.py`; Intraday Guide v5.2 (Pine) nach Chart-Check, Gleichlauf-Test |
| #2 | `claude/project-thread-cigqia` | H22: 20-%-Drawdown-Grenze per Bootstrap-p95, nicht bestanden; Korb-Gewicht 0,7 (`scale70`) als Risikowahl |
| #1 | `claude/project-thread-mmlh3d` | Demo-Start-Anleitung und Protokoll-Vorlage (EA v3.12, US500 D1) |
| #4 | `claude/project-thread-q30kof` | Papier-Korb MA12: täglicher Papierhandel per GitHub Actions (`deploy/papier-korb/`, eigene Tests) |
| #5 | `claude/project-thread-8wt7z9` | H27–H31: fünf neue Signalquellen, alle verworfen |
| #7 | `claude/project-thread-vikjf8` | H-WF1: Walk-forward aller 32 Strategien mit Holm-Korrektur, 0 Edge-Kandidaten |
| #10 | `claude/project-thread-5xq127` | Anti-Algorithmus-Batterie H-AA1–H-AA7 (alle widerlegt), H-AA8 offen |
| #15 | `claude/project-thread-q462vh` | H-MA: Makro-Regime-Strategie mit GA, kein Vorteil (Holdout zu) |
| #9 | `claude/project-thread-uaqhtx` | H-MS: Multi-Symbol-Trend-Mix mit GA, EA `TrendMix_MS`; H-MS1 verworfen (CFD-Kosten), H-MS2 offen |
| #8 | `claude/project-thread-kwpbo2` | Prop-Tauglichkeit IG v5/v6: EA-Fixes, `qlab/prop.py` (FTMO 2-Step, Topstep 50K), P6-Skript |
| #12 | `claude/project-thread-pt3by6` | Prüfblock KR: langfristige Krypto-Regeln (Zwischenstand) |
| #11 | `claude/project-thread-dfmbkk` | Datenprüfung Open NaN/0: kein Urteil ändert sich |
| #13, #18 | `claude/project-thread-pcgysf` | H-RK: Risikosteuerung Korb (Kelly, CVaR, Cluster, DD), Modul + Tests; Lauf fertig: nur ein Hinweis (`rk_alle` erfüllt alle Regeln, braucht Vorwärtstest), Gewicht 0,7 bleibt. #13 war schon vorher auf main, #18 (Nachtrag) steckt in der Integration |
| #14 | `claude/project-thread-c89o54` | CI: Tests (offline) und Lint per GitHub Actions (`.github/workflows/ci.yml`) |
| #16 | `claude/project-thread-tz87nl` | Research: Faktor-Forschung 2020–2026, priorisierte Ideenliste |

Besonderheit: `qlab/genetic.py` wurde von H-MS (#9) und H-MA (#15) unabhängig mit verschiedenem Inhalt angelegt. Aufgelöst: H-MS behält `qlab/genetic.py`, H-MA liegt jetzt als `qlab/genetic_macro.py` (Importe angepasst). Bei Gelegenheit zu einem Modul vereinheitlichen.
Nicht in dieser Integration: Polymarket-Bot PR #1 (anderes Repo).

Konflikte gab es nur in Anhänge-Dateien (`docs/HYPOTHESEN.md`, `docs/LOGBUCH.md`, `results/trials_ledger.csv`): beide Seiten behalten. `docs/ROADMAP.md` Phase 3/4 zu einer Zeile zusammengefasst. Branches, die nach diesem Lauf noch Commits bekommen haben, sind **nicht** enthalten: vor dem Merge nach `main` mit `git log integration/2026-11-30..origin/<branch>` prüfen.

## Ergebnis-Stand
- Kein belegter Vorteil nach Kosten (H1–H31, H-AA, H-WF1). Bestes System bleibt Trendfilter MA12 als „Geld sicher halten“-Lösung.
- Risikogrenze: p95 des Bootstrap-MaxDD unter 25 % (nach H22), dafür Korb-Gewicht 0,7.
- Noch offen bzw. nicht abgeschlossen: H-AA8, H-MS2, H-KR (Zwischenstand), H-RK `rk_alle` (Vorwärtstest nötig). H-MA ist widerlegt, H-RK-Vergleich gelaufen. Nummern nicht neu vergeben.

## Offene Punkte (aus der QA)
1. Pine-Voreinstellung Gewicht 0,7 vs. EA 1,0 vereinheitlichen.
2. 0,7 ist nur für den Korb belegt, nicht für US500 allein.
3. Python-Referenz für den Demo-Abgleich festlegen (SPY, Broker-CSV oder ^GSPC).
4. Walk-forward und Monte-Carlo (`qlab/walkforward.py`, `qlab/montecarlo.py`) haben noch keine Holdout-Sperre ab 2023 eingebaut.
5. Intraday Guide Full bricht auf Gold 1 h im TradingView-Gratis-Plan noch ab.
6. Alarmtest und Sonntagskerze im Pine/EA-Betrieb offen.
7. Demo-Server lehnt US500 ab: anderes Symbol oder anderen Demo-Broker klären.

## Nächste Schritte
1. Erledigt am 2026-12-01: Integration (#17) nach main gemergt, Einzel-PRs geschlossen.
2. H-AA8 (Pensionsfonds-Effekt) prüfen; H-MS2 ETF-Variante nachholen; `rk_alle` im Vorwärtstest beobachten.
3. Krypto-Zufallskontrolle: `check_crypto_kr.py --n-ctrl 100`.
4. EAs v5.01/v6.01 und `TrendMix_MS` in MetaEditor kompilieren; Prop-MC-Hauptlauf; Kalshi-Ergebnis r3 lesen.
5. ~~Holdout-Sperre in Walk-forward/Monte-Carlo nachrüsten~~ — erledigt 2026-12-02 (`qlab/holdout.py`, Draft-PR).
6. QA-Punkte 1–3 vor einem Demo-Start klären; Demo startet nur Nick.
Jede gerechnete Hypothese mit Eintrag in `results/trials_ledger.csv`.

## Arbeitsweise für parallele Threads
Jeder Thread arbeitet auf eigenem Branch mit Draft-PR. Neue Hypothesen-Nummern vorher auf allen offenen Branches prüfen (`git grep '^### H' origin/<branch> -- docs/HYPOTHESEN.md`). Gemeinsame Dateien nur unten anhängen, dann lassen sich Konflikte mechanisch lösen. Tests (Stand Integration: 1452 + 24 Papier-Korb + 51 Alpaca-Bot grün, ruff sauber): `python -m pytest tests -q`, `cd deploy/papier-korb && python -m pytest tests -q`, `cd deploy/alpaca-bot && python -m pytest tests -q`. Benötigt `pip install -r requirements.txt`.
