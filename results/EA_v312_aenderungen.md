# EA TrendFilter_MA12_v3 — v3.12 (2026-11-30)

Restmängel aus der Gegenprüfung von v3.11 (Demo-Prüfplan „Neu aus der Gegenprüfung“: Frage G, Freeze-Level, plus F3/F4). Signal, Monats-Takt und Standardpfad (`InpStopMode = 0`) unverändert; keine neuen Eingaben, `.set` unverändert.

| Fix | Stelle (`deploy/mt5/TrendFilter_MA12_v3.mq5`) | Verhalten |
|---|---|---|
| G | neu `RestoreMissingSl()`, Aufruf am Ende des Positionszweigs von `RestoreState` | Nach Neustart mit Position ohne SL und (`InpStopMode > 0` oder `InpUseTrail`, nur bei `InpTradingOn`): SL wird wie beim Einstieg neu bestimmt (Modus 4/5: `EntryFvgStop`, 2/3: `EntryStructStop`, Trail: Chandelier bzw. Stufen aus Einstieg und Höchstkurs; mit `InpUseRR` bleibt ein vorhandener TP erhalten, sonst Standard-TP). Setzen nur über `ApplySlTp` (= `PositionModify`, bei Ablehnung Vormerkung aus B), nie eine Order. Nicht bestimmbar (Vola/Einstieg/Daten fehlen, z. B. direkt nach Terminalstart): Log „WARNUNG: Position ohne SL nach Neustart, SL nicht bestimmbar …“, Neubestimmung wird vorgemerkt (M1) und in `RetryRestoreSl()` (OnTick) gedrosselt wiederholt: höchstens 1 Versuch je 300 s, höchstens 12 je Tagesbalken, nur über `RestoreMissingSl` → `ApplySlTp` → `PositionModify`, nie eine Order. Ende bei gesetztem SL oder geschlossener Position. |
| F2 | `ApplySlTp`, `minDist` | Mindestabstand = max(`SYMBOL_TRADE_STOPS_LEVEL`, `SYMBOL_TRADE_FREEZE_LEVEL`) × Point (gilt für TP-Vorprüfung und SL-Prüfung). |
| F3 | `ApplySlTp` (Anfang), `RetryPendingSl` (Anfang) | Bid ≤ 0: Log „Kein gültiger Bid …“, SL/TP vorgemerkt (auch reines TP), Versuch beim nächsten Tick ohne Stop-Level-Meldung; solange Bid ≤ 0 zählen die Wiederholungen nicht gegen die 12 je Tag. |
| F4 | Rebalance-Block in `OnTick` | `diff` mit `NormalizeDouble(…, LotDigits(vstep))`; die auf Schritte abgerundete Menge ebenso, Abrunden mit Epsilon 1e-9 (wie in `CalcLots`). Wirkt nur mit `InpUseVol`. |

Version 3.12 im Kopf (Änderungsverlauf), `#property version` und Startmeldung.

Python-Nachbau (`scripts/check_ea_lot_path.py`, `tests/test_ea_lot_path.py`): unverändert. Der Nachbau bildet `LotDigits`/`CalcLots` ab, die in v3.12 nicht angefasst sind; G, F2, F3 und der Rebalance-Pfad (F4) sind reine MQL-Pfade ohne Nachbau.

## Prüfung
- MetaEditor auf der installierten Kopie `%APPDATA%\MetaQuotes\Terminal\E2545764F63985F1684C30ACC04A8B31\MQL5\Experts\QuantLab\TrendFilter_MA12_v3.mq5`: **0 errors, 0 warnings**, Log `v312_compile.log` im selben Ordner; `.ex5` 30.11. 09:31.
- Projektdatei und installierte Kopie: `cmp` gleich.
- Referenz für die Regression: v3.11 (= `git HEAD` der Projektdatei) liegt installiert als `TrendFilter_MA12_v311ref.mq5/.ex5` (0/0 kompiliert, Log `v311ref_compile.log`), analog zu `v310ref`.
- `PYTHONIOENCODING=utf-8 .venv/Scripts/python.exe -m pytest tests -q -W error -p no:cacheprovider`: **1264 passed** (195 s).
- Diff gegen v3.11: 75 Zeilen neu, 5 geändert, nur in `ApplySlTp`, `RetryPendingSl`, `RestoreState`/`RestoreMissingSl`, Rebalance-Block und Versionstexte.

## Offen
- G, F2, F3 sind nicht im Tester ausgelöst (Neustart mit Position, Freeze-Level und Bid ≤ 0 lassen sich dort kaum erzeugen); Code-Review (DEV-R) und Demo-Prüfplan.
- Bekannt: Liegt der in G neu bestimmte feste Stop (Modus 2/4) über dem aktuellen Bid − Mindestabstand, wird er nicht gesetzt, vorgemerkt und alle 5 Min (höchstens 12/Tag) wiederholt; die Log-Zeile nennt den Grund. Neu bestimmter Stop kann vom ursprünglichen abweichen (Daten von heute).
- **M2 (nicht im Code geändert, bewusst):** Der in G neu bestimmte Stop wird aus heutigen Daten berechnet und kann **höher** liegen als der ursprüngliche. Liegt er über dem Bid, wird er in `g_stopLvl` gesetzt, `ApplySlTp` lehnt ab, und der Tageslauf schließt die Position als „Struktur-Stop“. Das kann zu einem Ausstieg führen, den es ohne Neustart nicht gäbe.
- Bekannte niedrige Befunde (DEV-R, kein Handlungsbedarf): N1 `g_stopLvl` wird in G auch bei gescheitertem `PositionModify` gesetzt (wie beim Einstieg). N2 Freeze-Level ist kein Mindestabstand für neue Stops; `max(Stop, Freeze)` ist konservativ und bei Freeze 0 wirkungslos. N3 liefert `iTime` Balken 0, ist die Tagesdrosselung nach 12 Versuchen wirkungslos (nur Log-Spam, kein Order-Risiko; vorbestehend). N4 ohne `InpUseRR` entfernt `PositionModify` einen Fremd-TP (praktisch ohne Bedeutung). N5 bei mehreren Positionen gleicher Magic wählt `RestoreState` nur das letzte Ticket. N6 Kopfkommentar-Rahmen (in dieser Runde behoben).
- Regression gegen v3.11 im MT5-Tester macht DEV-T; der `.ex5`-Stand wird erst nach Neustart des EA/Terminals aktiv.
