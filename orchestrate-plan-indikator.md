# Orchestrate-Plan: Intraday Guide v5.1 – Analyse-Welle (Vorbereitung für die Firma)

Stand: 2026-11-24 · Planer: Opus 5.5 · Status: fertig (5 Berichte; Umsetzung durch die Firma ab Limit-Reset)

Freigabe: Nick schrieb „fang jetzt schon an mit /orchestrate“. Diese Welle ist **nur Analyse**, es wird kein Code geändert. Umgesetzt wird nach dem Limit-Reset durch die Firma (firma-agents), mit diesen Berichten als Eingabe.

Hauptordner: `C:\Users\spide\Desktop\Projekte\Quant-Lab`. Keine Worktrees nötig, weil jeder Worker nur seine eine neue Berichtsdatei schreibt.

## Ziel

Fünf unabhängige Prüfberichte zu `deploy/tradingview/Intraday_Guide_v5_Full.pine` und `deploy/tradingview/Intraday_Guide_v5_Lite.pine` (beide v5.1, TradingView-Compiler 0 Fehler, 0 Warnungen).

## Gesamtabnahme

`ls deploy/tradingview/review/2026-11-24_R*.md` zeigt 5 Dateien. Jede beginnt mit `# R<n>` und enthält die Befund-Tabelle.

## Festlegungen (gelten für alle Aufgaben)

- **Nur lesen:**
  - die beiden Pine-Dateien
  - `deploy/tradingview/Intraday_Guide_ANLEITUNG.md`
  - in `docs/LOGBUCH.md` die Einträge vom 2026-11-17
  - bei Bedarf `research/intraday/R1`–`R10`
- **Schreiben:** nur deine eine Berichtsdatei aus der Übersicht. Den Ordner `deploy/tradingview/review/` legst du an, falls er fehlt. Keine andere Datei ändern.
- **Verboten:** Git, weitere Agents, Installationen, Kompilieren. Einen Compiler hast du nicht, deshalb Syntax- und Typfragen als „vermutet“ markieren.
- **Hintergrund:**
  - Die Signale haben laut MT5-Backtest (H-ID1 bis H-ID3, 2015–2026, 7 Märkte) keinen Vorteil nach Kosten. Der Indikator ist eine Filter- und Risiko-Hilfe für Prop-Konten (Intraday, 5-Minuten- bis 1-Stunden-Charts).
  - Keine Vorschläge, Signalparameter auf alten Daten zu optimieren.
- **Chart-Befund von Nick** (Screenshot 2026-11-17, EURUSD 5m, Lite und Full gleichzeitig auf dem Chart):
  - Die Tabellen überlappten.
  - Lite zeigte 6069 Lots, weil der Geldwert 100 statt 100000 war.
  - Full meldete „Geldwert fehlt“.
  - Die Legende war voll.
  - Die Session-Presets passten nicht.

  In v5.1 soll das behoben sein. Prüfe, ob es vollständig behoben ist.
- **Berichtsformat** (genau so):
  ```
  # R<n>: <Titel>
  Geprüft: <Dateien, Zeilenbereiche> · Stand 2026-11-24
  ## Kurzfazit
  <3–5 Sätze: die wichtigsten Probleme>
  ## Befunde
  | ID | Datei:Zeile | Schwere | Befund | Vorschlag (konkret) | Sicherheit |
  |---|---|---|---|---|---|
  | R<n>-1 | Full:123 | hoch | … | … | sicher |
  ## Ideen (höchstens 5)
  - <Verbesserung mit Nutzen für Prop-Intraday, ohne Signal-Optimierung>
  ```
  - Schwere: hoch / mittel / niedrig. Sicherheit: sicher / vermutet.
  - Hat ein Thema keine Befunde, schreib das ausdrücklich in die Tabelle.

## Übersicht

| ID | Wer | Aufwand | Größe | Datei (nur diese) | Status |
|---|---|---|---|---|---|
| R1 | sonnet | low | M | `deploy/tradingview/review/2026-11-24_R1_full_logik.md` | geprüft |
| R2 | sonnet | low | M | `deploy/tradingview/review/2026-11-24_R2_lite_logik.md` | geprüft |
| R3 | haiku | medium | M | `deploy/tradingview/review/2026-11-24_R3_full_vs_lite.md` | geprüft |
| R4 | sonnet | low | M | `deploy/tradingview/review/2026-11-24_R4_risiko_groesse.md` | geprüft |
| R5 | haiku | medium | M | `deploy/tradingview/review/2026-11-24_R5_optik_anleitung.md` | geprüft |

## Aufgaben

### R1: Full – Logik, Laufzeit, Alarme

- **Ziel:** Alle Laufzeit- und Logikfehler in `Intraday_Guide_v5_Full.pine` mit Zeilennummer finden.
- **Themen** (je mindestens eine Zeile in der Tabelle):
  1. Umgang mit `na`
  2. `request.security`: lookahead, Kontext, Zeiteinheit größer oder kleiner als der Chart
  3. Session, Zeitzone, Sommerzeit, Wochenende, Tageswechsel
  4. Grenzen: `max_labels/lines/boxes`, Array-Indizes, Schleifen
  5. Signal-Sperren, damit dasselbe Signal nicht zweimal kommt
  6. Alarme: `alert`/`alertcondition`, Bedingung, Text, Frequenz
  7. Tagescheck und News-Sperre
- **Fertig, wenn:** die Datei im Format vorliegt und jedes Thema einen Befund oder „keine Befunde“ hat.

### R2: Lite – Logik, Laufzeit, Alarme

- Dieselben Themen wie R1, für `Intraday_Guide_v5_Lite.pine`.

### R3: Full gegen Lite – Abweichungen

- **Ziel:** Tabelle aller Abweichungen bei Teilen, die beide Dateien haben. Je Abweichung die Zeile in beiden Dateien und die Einordnung: gewollt (Lite vereinfacht bewusst) oder Fehler.
- **Teile:** Eingaben mit Standardwerten, Auto-Markt (`presetE`), Session-Marken, VWAP, Opening Range, Geldwert (`pvAuto`, `pvWarn`), Größe, Wochenend-Fix, Farben, Tabellenposition.

### R4: Risiko und Positionsgröße (beide Dateien)

- **Ziel:** Prüfen, ob Größe und Risiko richtig gerechnet werden. Nur prüfen, nichts ändern.
- **Themen:**
  1. Größe für Forex, Gold, Futures/Micro, Index-CFD: `fxRate`, Lot-Schritt, Mindestgröße
  2. Tagesbudget, Drawdown-Arten, Konsistenz-Regel, Kosten in R
- **Handrechnungen** (je Ergebnis und Codezeile):
  - EURUSD, Konto 100.000 USD, 0,5 % Risiko, Stop 10 Pips
  - XAUUSD, Stop 5 USD
  - NQ-Future, Stop 20 Punkte
  - Weicht der Code ab, ist das ein Befund.

### R5: Optik, Bedienung, Anleitung

- **Ziel:** Was ein Einsteiger auf dem Chart sieht, und ob die Anleitung zum Code passt.
- **Themen:**
  1. Tabelle: Zeilenzahl, Breite, Kompakt-Modus fürs Handy
  2. Farben auf hellem und dunklem Chart
  3. Überlappende Labels
  4. Standardwerte für Einsteiger
  5. Legende und Preisachse
  6. Anleitung gegen Code: Stimmen Namen von Eingaben, Standardwerte und Schritte? Veraltete Stellen mit Zeile in der Anleitung auflisten.

## Protokoll

- 2026-11-24: Welle gestartet (3 Sonnet, 2 Haiku). Gleichzeitig integriert Runde 2 aus `orchestrate-plan.md`; dabei werden keine Dateien geteilt.
