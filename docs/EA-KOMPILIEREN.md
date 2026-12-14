# EAs kompilieren und prüfen (Vorbereitung, Stand 2026-12-01)

Warum: Drei EAs sind seit ihrer letzten Änderung **nie kompiliert** worden (kein MetaEditor in der Cloud). Der CI-Check
`.github/scripts/check_pine_mql5.py` prüft nur Struktur (Klammern, Strings, Version), er ist kein Compiler.

| Datei | Version | Stand | Zuletzt kompiliert |
|---|---|---|---|
| `deploy/mt5/IG_v5_Full_EA.mq5` | 5.01 | Fixes aus `results/IG_EA_PRUEFUNG_2026-11-30.md` | nein (v5.00: 0/0) |
| `deploy/mt5/IG_v6_EA.mq5` | 6.01 | dieselben Fixes | nein (v6.00: 0/0, `compile_v6.log`) |
| `deploy/mt5/TrendMix_MS.mq5` | 1.00 | neu, H-MS (H-MS1 verworfen, kein Vorteil) | nein |

Alle drei brauchen nur `<Trade/Trade.mqh>` (liegt bei MT5 mit), keine fremden Bibliotheken.

## Schritte (Nick, ca. 10 Minuten)
1. Die drei `.mq5` in den MT5-Datenordner kopieren: `…\MetaQuotes\Terminal\<id>\MQL5\Experts\QuantLab\` (nicht den Installationsordner, siehe Logbuch 2026-10-20).
2. In MetaEditor je Datei **F7**. Erwartet: `0 errors, 0 warnings`. Bei Fehlern: Meldung samt Zeilennummer an den Agenten, nichts „wegkommentieren".
3. Paritätslauf v5.01 gegen v5.00 im Tester (gleiche Einstellungen, gleicher Zeitraum): **gleiche Deals erwartet**, weil die neuen Schutzfunktionen standardmäßig aus sind (`InpGuardOn` = false). Abweichung = Fehler in v5.01.
4. Erst danach `python scripts/check_p6_prop_mc.py` (ca. 6 min auf 4 Kernen) und die Prop-Auswertung.
5. `TrendMix_MS`: nur im Tester gegen die Python-Zahlen aus `scripts/check_hms_trendmix.py` abgleichen (1-Minuten-OHLC). Kein Demo-Start: H-MS1 ist verworfen (CFD-Finanzierungskosten fressen den Vorteil).

## Auffälligkeit (nicht behoben, nur gemeldet)
`IG_v5_Full_EA` und `IG_v6_EA` nutzen dieselbe Magic-Nummer `26110901` (`InpMagic`). Auf demselben Konto und Symbol würden sich beide Positionen gegenseitig sehen. Beim Parallelbetrieb eine der beiden ändern.

## Was das NICHT ist
Keine Freigabe fürs Echtgeld-Tor (Phase 7). Demo-Start entscheidet nur Nick.
