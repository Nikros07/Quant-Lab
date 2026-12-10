# Nacht-Bericht 2026-12-09 (Aufgabe A, Quant-Lab)

- **Pine v3** (`deploy/tradingview/TrendFilter_MA12_v3.pine`): Skill pine-check, TradingView-Gast-Compiler 0 Fehler / 0 Warnungen, Prüfsumme gleich. Nichts zu beheben. Kein Chart-Test (braucht Konto).
- **Deck Folie 6/14**: Die alten Mängel waren schon in fc4461f behoben (Folie 6 „Tiefstes Jahr", Folie 14 „Median (Bootstrap)"). Alle 18 Folien gerendert und angesehen. Korrigiert: Diagrammtitel Folie 14 (die Balken stehen nicht „von klein nach groß") und Folie 16 (Pine ist jetzt kompiliert). PDF unsichtbar aus PowerPoint neu exportiert. Keine Zahl geändert.
- **Phase 6/7**: neue `docs/PHASE6-7-STARTMAPPE.md` (Reihenfolge, Entscheidungsbogen A–I für Nick). Demo-Journal und Kursquelle in `docs/DEMO-TRENDFILTER.md` festgelegt (Broker-Export, Gegenprobe `^GSPC`). Checkliste neu gezählt: 4/10/5/3 plus 1 nicht bestanden. ROADMAP-Verweis ergänzt.
- **Code**: `scripts/compare_results.py` liest den tab-getrennten MT5-Balkenexport, dazu 1 neuer Test. `pytest tests -W error`: 1265 bestanden.
- **Offen / braucht Nick**: Entscheidungsbogen ausfüllen; die Demo-Dauer widerspricht sich (ROADMAP 4–8 Wochen, Checkliste 6 Monatsentscheidungen). Neues Demokonto, MT5 neu starten, Demo starten. Push. Das Deck hat weiter den Stand vom 29.10. (EA v3.10, DSR und P5 fehlen) und braucht eine inhaltliche Überarbeitung.
- **Hinweis**: `pytest` ohne Pfad bricht ab (60 Importfehler, weil `deploy/alpaca-bot/tests` auch `tests` heißt). Immer `pytest tests` aufrufen.
