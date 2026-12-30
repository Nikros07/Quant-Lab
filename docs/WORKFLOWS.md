# Workflows: CI und Cloud-Papierhandel

Alle Workflows liegen in `.github/workflows/`. Nur Papiergeld: keine Broker-Zugänge, keine Orders. Konsistenz zwischen Zeitplänen,
Ketten und CI prüft `tests/test_ci_konsistenz.py`.

| Workflow | Wann | Was | Ergebnis |
|---|---|---|---|
| `ci.yml` | jeder Pull Request, Push auf `main` | Lint (ruff), Prüfstand-Tests ohne Netz, Alpaca-Bot-Tests, Tests von `papier-ig` und `papier-korb`, Pine/MQL5-Strukturcheck | grün/rot am PR |
| `papier-ig.yml` | Mo–Fr 06–17 UTC alle 15 min (:03/:18/:33/:48), sonst stündlich :17, Abschlusslauf 19:17 UTC; zusätzlich eine Kette (Job `weiter` stößt den nächsten Lauf an) | Kerzen holen, Intraday Guide v5.2 neu durchrechnen, Papierkonten führen | Zweig `papier-ig-log`: `STATUS.md`, `RANGLISTE.md`, CSVs; `STATUS.md` steht auch auf der Seite jedes Laufs |
| `papier-korb.yml` | Mo–Fr 22:17 und 23:47 UTC | MA12-Korb (17 Märkte, Gewicht 0,7) bewerten, am Monatsanfang umschichten | Zweig `papier-korb-log`: `nav.csv`, `trades.csv`, `signals.csv`; letzte `nav.csv`-Zeilen auf der Seite des Laufs |
| `datenquellen.yml` | montags 05:41 UTC (und per Hand) | Tests mit Netzzugriff: Yahoo, Ken French, Shiller | grün/rot; rot heißt „eine Datenquelle hat sich geändert oder ist gesperrt“ |

## Wo sehe ich, ob alles in Ordnung ist?
- `STATUS.md` auf dem Zweig `papier-ig-log` (Pfad `deploy/papier-ig/log/STATUS.md`): oben „Alles in Ordnung“ oder die Warnung.
- Ein roter Papier-IG-Lauf heißt: veraltete Daten, fehlgeschlagene Selbstprüfung (Saldo ≠ Start + Brutto − Gebühren) oder keine Kurse. GitHub mailt das.
- Ausgefallene Zeitplan-Termine sind kein Datenverlust: jeder Lauf rechnet die ganze Historie neu.

## Häufige Änderungen
- **Konto oder Variante dazu** (`deploy/papier-ig/config.json`, Block `accounts`): Name eindeutig, `variant` `full` oder `lite`, `gruppe` `haupt`/`variante`/`muenze`, Stellschrauben unter `params`. Vor dem Push prüfen:
  `cd deploy/papier-ig && python -m igpaper --check-config` (Exit 0 = in Ordnung, 4 = Fehler in Klartext). Der Workflow prüft es vor jedem Lauf ebenfalls.
- **Alle Tests wie in der CI:** `python scripts/test_all.py` (`--nur korb`, `--netz`).
- **Lauf von Hand starten:** Actions → Workflow wählen → „Run workflow“. Probelauf der Kette auf einem Entwicklungszweig: `kette` = true.
- **Neuer Zeitplan:** Minuten im Cron *und* in der Wartezeit des Jobs `weiter` gemeinsam ändern, sonst fällt ein Termin aus (der Konsistenztest schlägt an).
- **Genauere Goldkurse:** Secret `OANDA_TOKEN` setzen; ohne Token rechnet der Lauf mit Yahoo.

## Grenzen
- GitHub verwirft bei Last Zeitpläne (04.–10.12.: nur etwa 12 von 200 Läufen); deshalb die Kette.
- Zeitplan-Workflows laufen nur, wenn die Datei auf `main` liegt.
