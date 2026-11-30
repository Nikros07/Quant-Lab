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
| – | `claude/project-thread-5xq127` | H-AA1–H-AA7 Anti-Algorithmus-Batterie (alle widerlegt), H-AA8 nur vorbereitet |
| – | `claude/project-thread-q462vh` | Vorab-Festlegung H-MA4 Seed-Stabilität (noch nicht gerechnet) |
| – | `claude/project-thread-uaqhtx` | Vorab-Festlegung H-MS1/H-MS2 Multi-Symbol-Trend-Mix mit GA (noch nicht gerechnet) |
| – | `claude/project-thread-kwpbo2` | Prop-Monte-Carlo `qlab/prop.py` (FTMO 2-Step, Topstep 50K), P6-Skript |
| – | `claude/project-thread-pt3by6` | Vorab-Festlegung Prüfblock KR (H-KR1–H-KR5), noch nicht gerechnet |

Konflikte gab es nur in Anhänge-Dateien (`docs/HYPOTHESEN.md`, `docs/LOGBUCH.md`, `results/trials_ledger.csv`): beide Seiten behalten. `docs/ROADMAP.md` Phase 3/4 zu einer Zeile zusammengefasst. Branches, die nach diesem Lauf noch Commits bekommen haben, sind **nicht** enthalten: vor dem Merge nach `main` mit `git log integration/2026-11-30..origin/<branch>` prüfen.

## Ergebnis-Stand
- Kein belegter Vorteil nach Kosten (H1–H31, H-AA, H-WF1). Bestes System bleibt Trendfilter MA12 als „Geld sicher halten“-Lösung.
- Risikogrenze: p95 des Bootstrap-MaxDD unter 25 % (nach H22), dafür Korb-Gewicht 0,7.
- Vorab festgelegt, aber noch nicht gerechnet: H-MA4, H-MS1/H-MS2, H-KR1–H-KR5, H-AA8. Diese zuerst abarbeiten, Nummern nicht neu vergeben.

## Offene Punkte (aus der QA)
1. Pine-Voreinstellung Gewicht 0,7 vs. EA 1,0 vereinheitlichen.
2. 0,7 ist nur für den Korb belegt, nicht für US500 allein.
3. Python-Referenz für den Demo-Abgleich festlegen (SPY, Broker-CSV oder ^GSPC).
4. Walk-forward und Monte-Carlo (`qlab/walkforward.py`, `qlab/montecarlo.py`) haben noch keine Holdout-Sperre ab 2023 eingebaut.
5. Intraday Guide Full bricht auf Gold 1 h im TradingView-Gratis-Plan noch ab.
6. Alarmtest und Sonntagskerze im Pine/EA-Betrieb offen.
7. Demo-Server lehnt US500 ab: anderes Symbol oder anderen Demo-Broker klären.

## Nächste Schritte
1. PR `integration/2026-11-30 → main` prüfen und von Evelin/Nick mergen lassen; danach die Einzel-PRs #1–#7 schließen.
2. Offene Vorab-Festlegungen rechnen (siehe oben), je mit Eintrag in `results/trials_ledger.csv`.
3. Holdout-Sperre in Walk-forward/Monte-Carlo nachrüsten (mit Test).
4. QA-Punkte 1–3 vor einem Demo-Start klären; Demo startet nur Nick.

## Arbeitsweise für parallele Threads
Jeder Thread arbeitet auf eigenem Branch mit Draft-PR. Neue Hypothesen-Nummern vorher auf allen offenen Branches prüfen (`git grep '^### H' origin/<branch> -- docs/HYPOTHESEN.md`). Gemeinsame Dateien nur unten anhängen, dann lassen sich Konflikte mechanisch lösen. Tests: `python -m pytest tests -q` und `cd deploy/papier-korb && python -m pytest tests -q`.
