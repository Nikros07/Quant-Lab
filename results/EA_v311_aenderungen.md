# EA TrendFilter_MA12_v3 — v3.11 (2026-11-29)

Fixes zu Demo-Prüfplan Fragen B, C, D, E. A und F bleiben unverändert. Signal, Monats-Takt und alle übrigen Pfade unverändert; keine neuen Eingaben, daher `.set` unverändert.

| Fix | Zeilen (`deploy/mt5/TrendFilter_MA12_v3.mq5`) | Verhalten |
|---|---|---|
| B | Globals ab ~Z. 133, `ApplySlTp` ~Z. 617-665, `RetryPendingSl` ~Z. 675, Aufruf am Anfang von `OnTick` ~Z. 898 | `ApplySlTp` liefert jetzt true/false. Scheitert ein SL (Stop-Level oder Ablehnung), wird er vorgemerkt. Wiederholung nur per `PositionModify` alle 5 Min, höchstens 12 je Tagesbalken (eigener Zähler), mit Log-Zeilen. Nach Erschöpfung nächster Versuch am Folgetag. Keine zweite Order möglich. Ohne Position: Vormerkung entfällt. |
| C | `ApplySlTp` ~Z. 630-637 | TP unter Bid + Stop-Level: Log-Zeile, TP wird weggelassen, SL allein gesetzt. |
| D | `CalcLots` ~Z. 826-832 | Feste Lots unter Mindestlot und Mindestlot > 125 % der festen Lots: Log-Zeile, Rückgabe 0 (kein Kauf). Sonst wie bisher auf Minimum angehoben. |
| E | `LotDigits` ~Z. 781, `CalcLots` letzte Zeile | Rundung mit den Nachkommastellen von SYMBOL_VOLUME_STEP (Schritt <= 0: 2 Stellen wie bisher). |

Version 3.11 im Kopf (Änderungsverlauf), `#property version` und Startmeldung.

Python-Nachbau: `scripts/check_ea_lot_path.py` (`lot_digits`, D-Schutz, E-Rundung). Tests: `tests/test_ea_lot_path.py`, alter Test „Fixed Lots umgehen Schutz“ ersetzt durch Schutz-Tests (0,001 bei Min 0,1; Grenze 125 %), Lot-Schritt 0,001 und `lot_digits`. B und C sind reine MQL-Pfade und im Nachbau nicht abgebildet.

## Prüfung
- MetaEditor (`%APPDATA%\MetaTrader 5\MetaEditor64.exe /compile`) auf der installierten Kopie `...\MQL5\Experts\QuantLab\TrendFilter_MA12_v3.mq5`: **0 errors, 0 warnings**, Log `v311_compile.log` im selben Ordner; `.ex5` neu (23:23).
- Byte-Gleichheit Projektdatei und installierte Kopie: `cmp` gleich.
- `pytest -W error -p no:cacheprovider`: Lot-Tests 22 grün, gesamte Suite 1253 grün.
- Backup der vorherigen installierten v3.10-Quelle im Scratchpad.

## Offen
- B und C sind nicht im Tester ausgelöst (Tester liefert kaum Ablehnungen); bleiben auf Code-Review und Demo-Prüfplan angewiesen.
- Der `.ex5`-Stand in MT5 wird erst nach Neustart des EA/Terminals aktiv; keine Holdout-Läufe gemacht.
