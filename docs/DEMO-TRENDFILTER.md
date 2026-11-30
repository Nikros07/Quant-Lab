# Demo-Betrieb Trendfilter MA12 (US500, D1)

Stand 2026-11-24. Gehört zu ROADMAP Phase 6.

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

Die Referenz wird aus den Tageskursen erzeugt:

```
python scripts/compare_results.py reference --symbol SPY --out <Referenz.csv>
```

Der Abgleich mit dem EA-Log (Trenner `;`):

```
python scripts/compare_results.py compare-mt5 --log <EA-Log.csv> --reference <Referenz.csv>
```

Exit-Code 0 heißt: volle Übereinstimmung. Exit-Code 1 heißt: Abweichungen. Exit-Code 2 heißt: Eingabe- oder Datenfehler.

Hinweis: Der Befehl für `US500` nutzt den Yahoo-Ticker oder eine CSV mit Spalten `date,close`. Welcher Ticker passt, ist noch offen und wird vor der ersten Prüfung festgelegt.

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
