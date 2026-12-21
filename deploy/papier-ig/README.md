# Papier-IG: Intraday Guide v5.2 in der Cloud

Papierhandel des **Intraday Guide v5.2 (Full und Lite)** ohne Laptop, ohne offenen Browser und ohne Claude-Limit.
Kein echtes Geld, kein Broker, keine Schlüssel, keine Orders (`test_paper_only_no_broker_or_order_code`).

## Was läuft
- GitHub Actions (`.github/workflows/papier-ig.yml`) alle 15 Minuten Mo–Fr 06–17 UTC plus Abschlusslauf 19:17 UTC.
- Symbole: Gold (XAUUSD), EURUSD, USDJPY. Konten: `Cloud-Full`, `Cloud-Lite` (Hauptlinie A) und `Cloud-Full-B` (Vorwärtstest H-ID5 ab 11.12., siehe `docs/HYPOTHESEN.md`).
- Jeder Lauf holt 5-min-Kerzen (Yahoo, kostenlos), hängt fertige Kerzen ans Archiv, rechnet **die ganze Historie neu** durch
  und schreibt Status und Konten. Ein ausgefallener oder verspäteter Lauf verpasst deshalb nie ein Signal; der nächste holt es nach.
- Signale und Einstieg wie im Pine-Code: Signal zum Kerzenschluss (15 min), Einstieg zur Eröffnung der nächsten Kerze.

## Varianten im Hintergrund, Münzwurf und Rangliste (seit 21.12.)
- Konten tragen in `config.json` eine **Gruppe**: `haupt` (Standard, wie bisher: `Cloud-Full`, `Cloud-Lite`, `Cloud-Full-B`), `variante` (Hintergrund-Konten) und `muenze`.
  Die Hauptkonten sind unverändert (`test_hauptkonten_ergebnis_unveraendert_durch_weitere_konten`).
- Variantenkonten haben `params` (gleiche Stellschrauben wie `Cloud-Full-B`: `or_min`, `atr_mult`, `rr`, `max_sig`, `max_loss`, `max_hold`, `bo_fresh`, `max_ext`, `htf_len`, `min_left`, `atr_len`) und eine `beschreibung`. Jede läuft mit den gleichen FTMO-Regeln und Kosten.
- **Münzwurf** (`coin_prob`, `coin_seed` in `params`): Zufalls-Einstiege (Richtung per Münzwurf, Wahrscheinlichkeit je 15-min-Kerze, deterministisch aus Seed und Kerzenzeit) mit den gleichen Stop/Ziel/Zeit-Regeln, Zeitfenstern und Tageslimits wie der Guide. Wer den Münzwurf nicht klar schlägt, hat keinen Vorteil.
- **Rangliste** (`igpaper/ranking.py`, Ausgabe `RANGLISTE.md` und `state.json`): Netto-R je Trade (pnl_netto / 50 USD), Rang nach unterer Vertrauensgrenze (Mittel − 1 Standardfehler). **Top 2 erst ab 30 abgeschlossenen Trades**, Wechsel der Top 2 **höchstens einmal je 7 Tage**, Münzwurf nie in den Top 2.
- `STATUS.md` zeigt nur die Hauptkonten, die aktuellen Top 2 und den Münzwurf; alles andere steht in `RANGLISTE.md`.
- Mit vielen Varianten liegt eine allein durch Zufall vorn. Bewertet wird eine Variante erst nach 60 Trades gegen Hauptlinie und Münzwurf (siehe `docs/HYPOTHESEN.md`, H-GA2). Kein Edge belegt.

## Bausteine
| Datei | Inhalt |
|---|---|
| `igpaper/engine.py` | Nachbau der Signal-Logik: London-Session 08:00–16:30, Opening Range 30 min, VWAP, Ausbruch und Rücksetzer, EMA(50) der letzten fertigen Stunde, Vortagesschluss, ATR(14) auf 15 min, Stop 1,5 ATR, Ziel 2 R, Zeitstopp 240 min, Glattstellen, max. 3 Signale und 2 Verlust-Trades je Tag. Nicht nachgebaut (Standard aus): News-Sperre, Noise-Band, Trail, ADX, Bias-Sperre. |
| `igpaper/ledger.py` | Papierkonto mit FTMO-2-Step-Regeln (siehe Kopf der Datei und `ig-demo/FTMO-REGELN.md`): Tageslimit 500 auf Equity, Boden 9 000, Ziel 11 000 mit 4 Handelstagen, Ampel, eigener Tagesstopp 2 %, Hebel, 5 USD je Lot, Spread. |
| `igpaper/data.py` | Yahoo-Abruf und eingefrorenes Kerzen-Archiv. |
| `config.json` | Startzeit, FTMO-Zahlen, Symbole (Gold `GC=F`, EURUSD), Konten `Cloud-Full` und `Cloud-Lite`. |

Full und Lite unterscheiden sich nur in zwei Punkten, wie im Pine-Code: Full zählt den Tages-Trade beim Einstieg (Lite beim Signal)
und begrenzt das Risiko je Trade durch das Tagesbudget (Tageslimit, eigener Stopp, Drawdown-Abstand).

## Ausgabe (Zweig `papier-ig-log`, Ordner `deploy/papier-ig/log/`)
`STATUS.md` (eine Seite zum Lesen, oben Warnungen und Kurzfassung, dazu das Verlaufsbild `equity.svg`), `trades.csv` (jeder Trade und jedes übersprungene Signal mit Grund), `signals.csv`
(alle Signale seit 01.12. samt Schatten-R), `stand.csv` (Tageszeilen im Format von `FTMO_STAND.csv`), `state.json`, `bars/`.

## Kursquelle: OANDA (genau) oder Yahoo (Rückfall)
TradingView zeigt `OANDA:XAUUSD` und `OANDA:EURUSD`. Mit einem kostenlosen OANDA-Demo-Zugang holt der Lauf **dieselben Kurse samt Tick-Volumen**
(VWAP wie in TradingView, Gold als Spot statt Futures). Ohne Token rechnet der Lauf wie bisher mit Yahoo.

**Einrichten (einmalig, ca. 5 Minuten, nur Evelin):**
1. Kostenloses OANDA-Demo-Konto ("fxTrade Practice") anlegen, im Konto unter *Zugang zur API verwalten* einen Token erzeugen.
2. GitHub: Repository > Settings > Secrets and variables > Actions > *New repository secret*, Name `OANDA_TOKEN`, Wert = der Token.
3. Der nächste Lauf nutzt OANDA automatisch. Der Token liest nur Kerzen, er wird nie gespeichert oder ausgegeben (Test erzwingt das).

Beim ersten Lauf mit OANDA wird alles mit den neuen Kursen **neu gerechnet** (ab 03.12.). Der bisherige Yahoo-Stand bleibt als Kopie in `verlauf/` (Zweig `papier-ig-log`),
damit man vergleichen kann. `STATUS.md` zeigt die Kursquelle oben an.

## Robustheit
- **Selbstprüfung** je Lauf: Saldo muss Start + Brutto-Ergebnis − Gebühren entsprechen, sonst wird der Lauf rot.
- **Datenalter:** ist in der Handelszeit (Mo–Fr 07–17 UTC) die neueste Kerze älter als 45 Minuten, wird der Lauf rot. Rote Läufe schicken GitHub-Mails; das Ergebnis wird vorher trotzdem gesichert.
- Das Sichern auf `papier-ig-log` versucht es bis zu 4-mal (zwei Läufe können sich überschneiden).
- Jeder Lauf prüft Lücken in den Handelszeiten (Mo–Fr 07–17 UTC, ab 3 fehlenden 5-min-Kerzen) und meldet sie in `STATUS.md` und `state.json`.
  OANDA füllt Lücken beim nächsten Lauf selbst nach (Abruf ab der letzten gespeicherten Kerze); Yahoo liefert die letzten 60 Tage.
- Fällt ein Abruf aus, rechnet der Lauf mit dem Archiv weiter und zeigt eine Datenwarnung; ein Lauf ohne jede Kursdaten ist rot.
- Das Kerzen-Archiv ist eingefroren: einmal gespeicherte Kerzen ändern sich nie mehr, ein Lauf rechnet immer dieselbe Historie.

## Wichtige Grenzen (ehrlich)
- **Ohne OANDA-Token:** Yahoo liefert für Gold nur den Futures-Kurs `GC=F` (ca. 25 Punkte über dem OANDA-Spot), Forex ohne Volumen. Ausbruch und Rücksetzer
  hängen an Schwellen (Opening-Range-Hoch) und können dadurch um eine Kerze oder ganz abweichen. Die Cloud-Konten sind dann eine eigene, vergleichbare Papier-Rechnung,
  kein Spiegel der TradingView-Konten.
- Das Cloud-Konto folgt **mechanisch jedem Signal** (kein Ermessen wie FOLGEN/ANGEPASST/ÜBERSPRUNGEN im TradingView-Test). Alle Trades sind simuliert, keine Order wird platziert.
- Gold-Kontraktwechsel bei Yahoo (`GC=F`) kann einen Kurssprung ins Archiv bringen; dann Archiv-Zeile prüfen.
- Papierhandel zeigt keine Ausführungsprobleme; Spread nur pauschal. Ergebnisse sind eher zu gut. Kein Edge belegt (siehe Anleitung, Backtest ohne Vorteil).
- Nicht gegen TradingView-Charts abgeglichen, solange kein OANDA-Token gesetzt ist.

## Lokal
```
pip install -r requirements.txt
python -m pytest -q tests
python -m igpaper --dir log            # holt Yahoo-Kerzen, rechnet, schreibt nach log/
python -m igpaper --offline --dir log  # nur aus dem Archiv
```

## Neustart eines Kontos
Konto verletzt (NICHT_BESTANDEN) oder bestanden: `start` in `config.json` auf das neue Datum setzen (alte Zeilen bleiben im Log-Zweig),
nur nach Evelins Ja.

## Erstlauf
Der Erstlauf wurde am 03.12.2026 per Push auf den Entwicklungszweig getestet (grün, `papier-ig-log` entstand mit STATUS.md).
Ein Push auf `claude/project-thread-gzwvwv` schreibt ebenfalls den Log-Zweig; auf main laufen Zeitplan und Handstart.

## Kette gegen verworfene Zeitplan-Läufe (seit 10.12.)
GitHub hat zwischen 04. und 10.12. nur ca. 12 der ca. 200 geplanten Zeitplan-Läufe gestartet (bei Last werden Zeitpläne verspätet oder verworfen).
Weil jeder Lauf alles neu rechnet, ging kein Signal verloren, aber STATUS.md war oft Stunden alt. Darum startet der Job `weiter` nach jedem Lauf auf
`main` den nächsten Lauf selbst (`workflow_dispatch` durch `GITHUB_TOKEN` ist erlaubt): Mo–Fr 06–17 UTC zu :03/:18/:33/:48, sonst stündlich zu :17.
Der Zeitplan bleibt als Wiederanlauf. Steht schon ein Lauf in der Warteschlange, wird kein zweiter angestoßen (keine Verdopplung).
`STATUS.md` zeigt eine „Lauflücke“-Notiz, wenn der vorige Lauf am selben Handelstag mehr als 90 min her war. Kosten: keine (öffentliches Repo).
Testen auf einem Zweig: Workflow von Hand starten mit `kette = true`; zum Stoppen den laufenden Lauf abbrechen.
