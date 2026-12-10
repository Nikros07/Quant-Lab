# Demo-Betrieb Trendfilter MA12 (US500, D1)

Stand 2026-11-24, ergänzt 2026-12-09 (Kursquelle, Journal). Gehört zu ROADMAP Phase 6. Überblick und Reihenfolge: `docs/PHASE6-7-STARTMAPPE.md`.

## Zweck

Dieser Test prüft den Betrieb, nicht die Rendite. Der EA `TrendFilter_MA12_v3.mq5` (v3.12) läuft auf einem Demokonto. Wir schauen, ob er zuverlässig läuft und ob seine Signale zur Python-Referenz passen.

Das Tor ist bestanden nach 4 bis 8 Wochen ohne Betriebsfehler und mit einer erklärbaren Abweichung zur Python-Referenz.

Die Einstellungen liegen in `deploy/mt5/TrendFilter_MA12_v3_US500_D1_demo.set`. Sie entsprechen den Standardwerten aus dem Quelltext (Modus 0, wie in v2).

## Start (nur Nick)

1. Demokonto in MT5 öffnen.
2. Den EA aus `MQL5\Experts\QuantLab` auf den D1-Chart `US500` ziehen.
3. Die Datei `deploy/mt5/TrendFilter_MA12_v3_US500_D1_demo.set` laden.
4. Algo-Trading einschalten.
5. Im Experten-Log prüfen, dass der EA läuft.

## Monatliche Prüfung

Am ersten Handelstag nach Monatsende das Signal aus dem EA-Log mit der Python-Referenz vergleichen.

**Kursquelle (festgelegt 2026-12-09):** Die Referenz rechnet mit denselben Kursen wie der EA, also mit den D1-Schlusskursen des Demo-Brokers. Yahoo `^GSPC` dient nur als Gegenprobe, weil sich Schlusszeit und Kurs des CFD leicht vom Index unterscheiden. Ein knapper Monat (Kurs sehr nah am MA12) kann deshalb bei Yahoo anders ausfallen als beim Broker, ohne dass der EA falsch rechnet. `SPY` passt nicht: Der ETF hat einen anderen Kurs als der Index.

1. Kurse aus MT5 holen: Ansicht → Symbole (Strg+U) → Reiter „Balken“ → `US500`, Zeitrahmen D1, Zeitraum ab 2012 → Anfrage → Balken exportieren. Die Datei ist tab-getrennt (`<DATE>`, `<CLOSE>` …), das Skript liest sie direkt (seit 2026-12-09, Test `test_reference_aus_mt5_balkenexport_mit_tabs`).
2. Referenz erzeugen. `--to` auf das letzte abgeschlossene Monatsende setzen, sonst gilt der alte Standard 2026-10-01:

```
.venv\Scripts\python.exe scripts/compare_results.py reference --csv <US500_D1.csv> --to <JJJJ-MM-TT> --out <Referenz.csv>
```

   Gegenprobe ohne Broker-Datei: `--symbol ^GSPC` statt `--csv`.
3. Abgleich mit dem EA-Log `TrendFilter_MA12_v3_log.csv` aus `%APPDATA%\MetaQuotes\Terminal\Common\Files` (Trenner `;`):

```
.venv\Scripts\python.exe scripts/compare_results.py compare-mt5 --log <EA-Log.csv> --reference <Referenz.csv>
```

Exit-Code 0 heißt: volle Übereinstimmung. Exit-Code 1 heißt: Abweichungen. Exit-Code 2 heißt: Eingabe- oder Datenfehler.

## Journal (eine Zeile je Monatsentscheidung)

Das Tor braucht 4 bis 8 Wochen ohne Betriebsfehler; FREIGABE-CHECKLISTE Punkt 6.4 verlangt mindestens 6 Monatsentscheidungen. Hier eintragen:

| Nr. | Monatsende | Signal EA | Signal Referenz (Broker) | Gegenprobe `^GSPC` | Aktion EA (Datum, Kurs) | Exit-Code | Betriebsfehler? | Bemerkung |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | |
| 2 | | | | | | | | |
| 3 | | | | | | | | |
| 4 | | | | | | | | |
| 5 | | | | | | | | |
| 6 | | | | | | | | |

Zusätzlich je Monat: Neustarts des Terminals, Verbindungsabbrüche und Broker-Meldungen aus dem Journal notieren. Die Schutzpfade (Neustart, Stop-Level, Ablehnung, doppelte Order) prüft `docs/DEMO-PRUEFPLAN-EA.md` einmalig, getrennt von diesem Journal.

## Was als Betriebsfehler zählt

- Der EA lädt nicht.
- Eine Order wird abgelehnt.
- Das Signal weicht von der Referenz ab.
- Eine Order kommt doppelt.
- Der Stop sitzt falsch.
- Nach einem Neustart ist der Zustand verloren.

## Ehrliche Grenzen

- Ein einzelner Markt hält die 20-%-Grenze nicht. MT5 US500 2012–2026 hatte 27 % Equity-Drawdown.
- Der belegte Verlustvorteil gilt für den 17-Märkte-Korb (`base1x`). Dafür bräuchte es 17 Charts mit je 1/17. Das ist nicht Teil dieses Tests.
- Echtes Geld gibt es nur nach `docs/FREIGABE-CHECKLISTE.md` und Nicks ausdrücklichem Ja.
