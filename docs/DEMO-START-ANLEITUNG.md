# Demo-Start: EA TrendFilter_MA12_v3 v3.12 auf US500 D1 (nur Demokonto)

Stand 2026-11-30. Ergänzt `docs/DEMO-TRENDFILTER.md` (Zweck, Tor, Betriebsfehler) und `docs/DEMO-PRUEFPLAN-EA.md` (Schutzpfade). Kein echtes Geld, keine Anlageberatung. Den Start macht Nick, Claude fasst kein Konto an.

## Vor dem Start (einmalig)

1. **Demokonto bestätigen.** Im MT5-Titel oder unter Datei > Konto öffnen muss „Demo“ stehen. Kein Live-Konto verbinden.
2. **EA neu kompilieren.** Die `TrendFilter_MA12_v3.ex5` im Repo ist vom 2026-10-29 (v3.10). Die `.mq5` ist v3.12. Also `TrendFilter_MA12_v3.mq5` nach `MQL5\Experts\QuantLab` kopieren, in MetaEditor öffnen, F7. Erwartet: 0 Fehler, 0 Warnungen. Im Journal später muss v3.12 stehen (`#property version "3.12"`).
3. **Symbol klären.** Beim Broker das Symbol heißt evtl. `US500`, `US500.cash` o. Ä. Es muss in der Marktübersicht sichtbar sein. `InpSymbol` bleibt leer, der EA nimmt das Symbol des Charts.
4. **Notieren (für das Protokoll):** Broker, Kontonummer (Demo), Kontostand, Kontowährung, Hebel, `Stops Level` und `Freeze Level` des Symbols (Rechtsklick Marktübersicht > Spezifikation), Long-Swap.
5. **Signal-Referenz festlegen.** Offen aus `DEMO-TRENDFILTER.md`: Welcher Ticker oder welche CSV dient als Python-Referenz für US500? Vorschlag: Tageskurse des Brokers als CSV (Spalten `date,close`) exportieren, damit Referenz und EA dieselben Kurse sehen. Vor der ersten Monatsprüfung entscheiden und im Protokoll eintragen.

## Start

1. Chart `US500` öffnen, Zeitrahmen **D1**.
2. Algo-Trading-Schalter in der Symbolleiste einschalten (grün).
3. EA aus dem Navigator (Experten > QuantLab > TrendFilter_MA12_v3) auf den Chart ziehen.
4. Im Dialog Reiter **Allgemein**: „Algo-Trading erlauben“ an.
5. Reiter **Eingaben** > **Laden** > `deploy/mt5/TrendFilter_MA12_v3_US500_D1_demo.set`. Prüfen, dass es Standardwerte sind: `InpTradingOn = true`, `InpLogCsv = true`, `InpStopMode = 0`, `InpUseTrail = false`, `InpUseRR = false`, `InpUseVol = false`, `InpExposure = 1.0`, `InpFixedLots = 0`, `InpMagic = 20261013`. (Die Kopfzeile der .set nennt noch v3.10, die Werte sind unverändert.)
6. OK. Oben rechts im Chart muss ein lachendes Gesicht neben dem EA-Namen stehen.
7. Reiter **Experten** (Terminal): Die OnInit-Zeilen lesen (Symboldaten, Haltekosten-Hinweis). Keine Zeile „Symbol nicht verfügbar“ oder „… muss zwischen … liegen“.
8. Das Signal heute ansehen:
   - Signal **FLAT**: Es passiert nichts. Das ist normal (NO TRADE ist Standard).
   - Signal **LONG**: Der EA kauft beim nächsten neuen Tagesbalken. Er prüft nur einmal je Tagesbalken, es kann also bis zum nächsten Handelstag dauern.
9. Screenshot des Charts mit EA-Smiley und Journal ins Protokoll legen (Start-Beleg).

## Ablauf in den 4 bis 8 Wochen

- **Täglich (30 Sekunden, optional):** Terminal läuft, Verbindung grün, Algo-Trading an, Reiter Experten ohne rote Fehler. Mehr ist nicht nötig, der EA entscheidet nur einmal im Monat.
- **Am ersten Handelstag nach Monatsende:** Monatsprüfung (siehe Protokoll-Vorlage): EA-Log mit Python-Referenz vergleichen, Befehle stehen in `DEMO-TRENDFILTER.md`. Exit-Code 0 = Übereinstimmung.
- **Terminal nie länger aus lassen als nötig.** Läuft MT5 auf dem Laptop, Ruhezustand abschalten oder einen VPS nehmen (Kosten vorher mit Nick klären, Budget < 5 €/Monat). Nach jedem Neustart prüfen: EA-Smiley an, Zeile `Zustand wiederhergestellt …` im Journal.
- **Nichts am EA oder an den Eingaben ändern** während der Laufzeit. Eine Änderung startet die Zählung neu und kommt als Eintrag ins Protokoll.

## Was als Betriebsfehler zählt (aus DEMO-TRENDFILTER.md)

EA lädt nicht · Order abgelehnt · Signal weicht von Referenz ab · doppelte Order · Stop falsch · Zustand nach Neustart verloren. Jeden Fall sofort mit Datum, Journal-Auszug und Screenshot ins Protokoll (Abschnitt „Vorfälle“).

## Optional: Schutzpfade im Demokonto prüfen

`docs/DEMO-PRUEFPLAN-EA.md` beschreibt, wie Neustart, Stop-Level und Ablehnung provoziert werden. Das ändert Eingaben (z. B. `InpUseTrail = true`) und gehört **nicht** in den Hauptlauf. Besser auf einem zweiten Demokonto oder erst nach dem Betriebstest, sonst ist der Hauptlauf nicht mehr „Standardwerte“. Besonders offen: Frage G (Neustart mit Stops an) und B/C (Stop-Level).

## Ende des Laufs

Nach 4 bis 8 Wochen (mindestens 1 bis 2 Monatsentscheidungen, für FREIGABE-CHECKLISTE 6.4 sind 6 nötig, das heißt: der Betriebstest allein reicht dafür nicht):

1. Protokoll abschließen, Tor-Entscheidung eintragen (bestanden / nicht bestanden / verlängern).
2. Kurzer Eintrag in `docs/LOGBUCH.md`, Häkchen in `docs/ROADMAP.md` Phase 6 und `docs/FREIGABE-CHECKLISTE.md` 4.1.
3. Echtes Geld gibt es nur nach FREIGABE-CHECKLISTE und Nicks ausdrücklichem Ja.

## Ehrliche Grenzen

Ein einzelner Markt hält die 20-%-Grenze nicht (MT5 US500 2012–2026: 27 % Equity-Drawdown). Der Renditevorteil ist nicht belegt (Tor 6.8 nicht bestanden). Dieser Lauf prüft Technik und Signaltreue, nicht Rendite.
