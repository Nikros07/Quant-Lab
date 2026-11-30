# Demo-Protokoll EA TrendFilter_MA12_v3 v3.12, US500 D1

Nur Demokonto, kein echtes Geld. Vorlage zum Ausfüllen, ein Exemplar je Lauf. Anleitung: `docs/DEMO-START-ANLEITUNG.md`.

## 1. Kopf

| Feld | Wert |
|---|---|
| Startdatum / Uhrzeit | |
| Geplantes Ende (4–8 Wochen) | |
| Broker / Server | |
| Demo-Kontonummer | |
| Startkapital, Währung, Hebel | |
| Symbol (Broker-Name) | |
| EA-Version im Journal (muss 3.12 sein) | |
| Kompiliert am, MetaEditor 0/0 | |
| .set-Datei | `TrendFilter_MA12_v3_US500_D1_demo.set` |
| Eingaben geändert gegenüber .set? | nein / ja: |
| Stops Level / Freeze Level | |
| Long-Swap (Punkte/Tag) | |
| Läuft MT5 auf | Laptop / VPS (Kosten/Monat): |
| Signal-Referenz (Ticker oder CSV) | |
| Signal beim Start | LONG / FLAT |
| Start-Screenshot abgelegt | ja / nein |

## 2. Wöchentliche Kurzkontrolle

| Datum | MT5 lief durchgehend | Smiley an | Neue Fehler im Journal | Position (long/flat) | Notiz |
|---|---|---|---|---|---|
| | ja/nein | ja/nein | keine / siehe Vorfälle | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |

## 3. Monatsprüfung (erster Handelstag nach Monatsende)

| Feld | Monat 1 | Monat 2 |
|---|---|---|
| Monat (YYYY-MM) | | |
| Monatsschlusskurs (EA-Log `month_close`) | | |
| MA12 (EA-Log `ma`) | | |
| EA-Signal (`signal`) | | |
| Aktion laut EA-Log (`action`) | | |
| Python-Referenzsignal | | |
| Stimmt überein? | ja/nein | ja/nein |
| `compare_results.py compare-mt5` Exit-Code (0/1/2) | | |
| Position im Terminal passt zum Signal | ja/nein | ja/nein |
| Genau eine Position je Magic 20261013 | ja/nein | ja/nein |
| Abweichung erklärt (Ursache, z. B. Kursquelle) | | |

Befehle: siehe `docs/DEMO-TRENDFILTER.md`, Abschnitt „Monatliche Prüfung“. Log-Datei: `TrendFilter_MA12_v3_log.csv` im Common-Files-Ordner (Spalten `date;symbol;month_close;ma;signal;action`).

## 4. Handelsliste (nur wenn Trades passieren)

| Datum/Zeit | Ereignis (LONG eröffnet / Schließen) | Lot | Kurs | Slippage (Punkte) | Journal-Zeile | Passt zum Signal? |
|---|---|---|---|---|---|---|
| | | | | | | |
| | | | | | | |
| | | | | | | |

## 5. Vorfälle (Betriebsfehler)

Zählt: EA lädt nicht · Order abgelehnt · Signal weicht von Referenz ab · doppelte Order · Stop falsch · Zustand nach Neustart verloren. Auch Terminal-Neustart, Verbindungsabbruch, Broker-Wartung festhalten.

| Datum/Zeit | Art | Journal-Auszug / Screenshot | Ursache | Behoben / Folgen | Zählung neu gestartet? |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |

## 6. Abschluss

| Frage | Antwort |
|---|---|
| Laufzeit in Wochen | |
| Anzahl Monatsentscheidungen | |
| Betriebsfehler gesamt | |
| Abweichungen zur Referenz, alle erklärt? | ja/nein |
| Betriebskosten (VPS o. Ä.) | |
| Demo-Ergebnis in % (nur zur Info, kein Tor) | |
| **Tor Phase 6: bestanden / nicht bestanden / verlängern** | |
| Entscheidung Nick (Datum) | |

Danach: `docs/LOGBUCH.md`, `docs/ROADMAP.md` (Phase 6) und `docs/FREIGABE-CHECKLISTE.md` (4.1, 6.4) nachziehen. Echtes Geld nur nach der Checkliste und Nicks ausdrücklichem Ja.

## Stand 2026-11-30 (Start)

- EA v3.12 läuft auf MetaQuotes-Demo, Symbol **IVV D1** (nicht US500: dort Handelsmodus DISABLED, Ablehnung 10017). Set und Code unverändert.
- Erster Kauf (136 Stück) wegen geschlossener NYSE erst ab 2026-12-01 ca. 15:30 MEZ erwartet.
- **Offen, von Nick/Evelin anzustoßen:** Nach 15:30 prüfen, ob im Experten-Log „Kauf … ausgeführt“ steht und eine IVV-Position mit Magic 20261013 existiert. Referenz-CSV muss IVV-Schlusskurse enthalten.
- Auf dem Konto liegen zwei fremde EURUSD-Positionen (Magic 0), nicht vom EA.
