# Intraday Guide v5.2 – Anleitung (Lite und Full)

Dateien (Pine v6, Indikator), Stand 2026-11-28 (Lite und Full = v5.2):
- `Intraday_Guide_v5_Lite.pine` – **ruhige Fassung**: Tages-Bias, Marken, Signale mit Stop/Ziel/Größe, Tabelle mit 9 Zeilen, wenige Eingaben (34 in 5 Gruppen).
- `Intraday_Guide_v5_Full.pine` – **alles**: zusätzlich Tagescheck fürs Prop-Konto, News-Sperre, Drawdown-Grenze, Konsistenz-Hinweis, Prop-Profile, Noise-Band, Statistik mit Münzwurf-Vergleich, viele Marken (110 Eingaben in 12 Gruppen).
- `Intraday_Guide_v4.pine` – Vorgänger, bleibt als Rückfall.

**Geprüft:** Beide Dateien kompilieren im TradingView-Compiler mit 0 Fehlern und 0 Warnungen (Stand 2026-11-28, nach Welle 2). Das ist **kein** Test am Chart: Schau bitte selbst, ob Tabelle und Linien auf deinem Gerät gut lesbar sind (Handy, heller und dunkler Hintergrund).
**Backtest:** MT5-Backtest 2015–2026 auf 7 Märkten zeigt **keinen Vorteil der Signale nach Kosten**. Nutze die Signale daher als Filter oder Risiko-Hilfe, nicht als Handelsbefehl.
**Keine Anlageberatung.** Grundlage: `research/intraday/R1`–`R10` und der Recherche-Bericht `review/2026-11-28_R6_recherche.md`.

Namen von Eingaben stehen hier so, wie sie im Code stehen: ASCII-Schreibweise ohne Umlaute (z. B. „Kontogroesse“, „Ruecksetzer“). Suche sie genau so im Einstellungsfenster.

## Welche Version?
| | Lite | Full |
|---|---|---|
| Für wen | „Sag mir Bias, Richtung, Stop, Größe – fertig“ | Prop-Konto eng überwachen, alles selbst einstellen |
| Eingaben | Markt, Konto, Anzeige, Session-Zeiten, Handelstage und News-Pause (35 in 5 Gruppen) | 110 in 12 Gruppen |
| Tabelle | 9 Zeilen, Standard unten links (mit Leerzeile unter dem TradingView-Logo), Schalter „Grosse Tabellenschrift (Handy)“ | bis zu 32 Zeilen vorgesehen (plus Leerzeilen oben), Standard oben rechts, Status-Leiste gegenüber, „Tabelle kompakt (Handy)“ und „Grosse Schrift“ |
| Feste Regeln | OR 30 min, Ausbruch 60 min gültig, max. 3 Signale und 2 Verluste am Tag, Zeitstopp 240 min | alles einstellbar |
| Prop-Schutz | Tageszähler, Max. Lots, Gebühr, einfache Tagesverlust-Grenze, News-Pause | Tagescheck, Tageslimit, Drawdown-Art, Konsistenz-Hinweis, Prop-Profile, News-Sperre |

Beide rechnen Bias, Opening Range, VWAP und die Richtungsfilter gleich. Lite ist Full mit festen Standardwerten, ohne die Prop-Module, dafür mit Session-Hochs/-Tiefs und „Druck jetzt“. Was beide teilen, ist im Code gleich: Markt-Erkennung, Geldwert, Wochenend-Sperre, Größenfunktion und Alarmtext.

## Lite und Full auf einem Chart
Du kannst beide gleichzeitig auf einen Chart legen, zum Beispiel Full zum Überwachen und Lite als ruhige Übersicht.
- **Full steht oben rechts, Lite unten links.** Das sind die Standardwerte der Eingabe „Tabelle“ (bei Lite „Unten links“, bei Full „Oben rechts“). Vorher stand Lite unten rechts; bei rund 620 px Charthöhe lag die 31 Zeilen hohe Full-Tabelle dann über der Lite-Tabelle (Chart-Check 2026-11-30). Die Status-Leiste von Full steht unten in der Mitte. Ändere nicht beide auf dieselbe Seite. Bei kleinem Chart (unter rund 650 px Höhe) Full auf „Tabelle kompakt (Handy)“ stellen, sonst reicht die Full-Tabelle bis zur Lite-Tabelle (Nachtest 2026-11-30).
- Die **Marken-Linien und Signal-Labels sind doppelt**, weil beide dieselben Marken zeichnen. Schalte in einer Version Anzeigen aus (Lite: Gruppe „3 Anzeige“; Full: Gruppe „10 Anzeige“), z. B. „Signale“ (Lite: `showSig`-Schalter „Signale“) oder die Hoch/Tief-Marken.
- **Gib in beiden dieselben Konto-Werte ein** (Kontogroesse, Risiko, Geldwert), sonst nennen die Tabellen verschiedene Größen.
- Alarme: lege sie pro Indikator an und prüfe, dass nicht jedes Signal doppelt kommt. Am einfachsten Alarme nur für **eine** Version einrichten.
- Auf dem Handy ist der Platz knapp: Dort lieber nur eine Version benutzen.

## Einfügen (beide Versionen)
1. TradingView → unten **Pine Editor** → **Neu** → *Indikator*.
2. Alles markieren (Strg+A), Code aus der `.pine`-Datei einfügen (Strg+V), **Speichern**.
3. **Zum Chart hinzufügen**. Zeiteinheit **5 min bis 1 h** (Full auch 1 min).
4. Einstellungen (Zahnrad): „Markt / Session“, „Kontogroesse“, „Risiko pro Trade (%)“. Bei CFDs „Geldwert je 1,0 Kursbewegung fuer 1 Lot (0 = automatisch)“ prüfen oder eintragen (siehe unten), sonst zeigt die Tabelle „Größe – (Geldwert fehlt)“.

## Zeiteinheiten 5 min bis 1 h
- Session, Opening Range, VWAP und die schnelle EMA werden **immer auf 5-min-Kerzen** gerechnet, ATR auf 15 min. Deshalb liegen VWAP, OR-Linien, Stop-Abstand und Bias auf 5 m, 15 m, 30 m und 1 h **auf denselben Werten**.
- Signale entstehen nur **zum Kerzenschluss** des Charts. Auf 1 h kommt dasselbe Signal also bis zu 55 min später als auf 5 min, manchmal gar nicht. Weniger, aber ruhigere Signale.
- Übergeordneter Trend: EMA(50) der letzten **abgeschlossenen** 1-h-Kerze, auf jeder Zeiteinheit gleich.
- Rücksetzer-Fenster: mindestens eine Chart-Kerze, damit auf 1 h keine Rücksetzer verloren gehen.
- **Lite:** unter 5 min und über 1 h bleibt die Ampel rot („nur 5-min- bis 1-h-Charts“). **Full** erlaubt bewusst auch **1 min** (Basis ist dann die 1-min-Kerze); über 1 h rot („Nur 1-min- bis 1-h-Charts“). Heikin Ashi, Renko usw. geben kein Signal („nur normale Kerzen“).
- Auf nicht erlaubten Zeiteinheiten (4 h, Tag …) fragt der Indikator **keine 5-min- und 15-min-Daten** mehr ab. Vorher zog Full auf 4 h die ganze 5-min-Historie und brach in TradingView Gratis mit „Script exceeded time limit“ ab, statt ROT zu zeigen (Chart-Check 2026-11-30).
- Empfehlung: **15 min** als Hauptchart, 5 min zum Feinschauen.

## Die Tabelle
### Lite (9 Zeilen)
1. **Bias heute:** BULLISCH, BAERISCH oder NEUTRAL, mit den drei Teilen (Erklärung unten).
2. **Druck jetzt:** **KAEUFER vorn**, wenn der Kurs über VWAP **und** über dem Session-Open liegt; **VERKAEUFER vorn** im umgekehrten Fall; sonst gemischt. VWAP = Durchschnittspreis aller Umsätze des Tages. Vor der Session steht hier die Lücke bis jetzt.
3. **Status:** die Ampel mit Grund.
4. **Warnung:** alle Hinweise in einer Zeile (siehe „Warnungen“). „-“ heißt: keine Warnung.
5. **Naechste Marken:** die nächste Marke über und unter dem Kurs.
6. **Stop / Ziel**
7. **Groesse / Risiko:** bei Futures mit Micro-Hinweis („Micro moeglich: n (MNQ …)“), wenn kein Mini passt. Die Micro-Zahl beachtet jetzt **Max. Lots** und **Max. Hebel**: Sie wird auf beide Grenzen gekappt.
8. **Zeit:** welche großen Sessions offen sind und wie viele Minuten deine Session noch hat.
9. **Heute:** Signale und Verluste gegen das Tageslimit; bei aktiver Tagesverlust-Grenze auch „Heute realisiert“.

### Full (Auswahl der wichtigsten Zeilen)
Titelzeile mit Ampel, „Markt geschlossen“, „Warnung“, „Grund“ (warum Rot/Gelb, und was fehlt), „Richtung“, „Tages-Bias (ungetestet)“, „Druck jetzt“, „Naechste Marken“, „1h-Trend“, „Tagesrichtung“, „Ausloeser“, „Abstand VWAP (ATR)“, „Zeitfenster“, „Trade: Groesse / Live“, „Groesse / Risiko“, „Hindernis vor Ziel“, „Tagesbudget“, „Drawdown“, **„Prop-Profil“** (nur bei gewähltem Profil), „Konsistenz“, „Trades heute“, Statistik-Zeilen, „Hinweis“ und – wenn eingeschaltet – „Diagnose“.
- **Tabelle kompakt (Handy)** zeigt nur: Ampel, Warnung, Grund, Stop/Ziel, Größe, Tagesbudget. So bleibt der Grund für Rot oder Gelb sichtbar.
- **Diagnose-Zeile** (Eingabe „Diagnose-Zeile (Typ, Markt, Geldwert, Wechselkurs)“, Standard aus): zeigt, was der Indikator erkannt hat. Bei Metallen steht dort „Geldwert 100 je Lot angenommen, beim Broker pruefen“.
- Lange Erklärungen stehen im Tooltip der Zelle (Mauszeiger oder Antippen).
- **Status-Leiste:** Standard ist eine eigene Leiste in der Mitte, gegenüber der Tabelle (Tabelle oben → Leiste unten, Tabelle unten → Leiste oben). Sie kann die Tabelle nicht überdecken. Mit „Status-Zeile am Kurs statt eigener Leiste“ kommt das alte Label direkt am Kurs zurück; liegt der Kurs oben rechts, überdeckt es dann Tabellenzeilen (Chart-Check 2026-11-30: „Statistik Chart“, „Vergleich Muenzwurf“).
- **Leerzeilen oben** („Tabelle oben: Leerzeilen davor“, Standard 2): Platz für die TradingView-Kopfzeile, die bei schmalem Fenster über die ganze Breite geht. Bei breitem Fenster auf 0 stellen.
- Die Zeile **„Prop-Profil“** ist mehrzeilig (Profil, Tageslimit, Drawdown, Konsistenz, Reset, Stand), damit die Tabelle nicht breiter als der Chart wird.

## Größe, Grund und Geldwert
- **Größe = Risiko / ((Stop + Spread) × Geldwert je Punkt + Gebühr)**, abgerundet auf den Lot-Schritt. **Futures: ganze Kontrakte.** Die Größe steht immer mit Einheit da: „0.35 Lot“, bei Futures „1 Kontrakt“ / „3 Kontrakte“ (Tabelle, Status, Signal-Label, Alarm). Die Größe wird auf „Max. Kontrakte/Lots laut Prop-Firm (0 = aus)“ gekappt, die Anzeige sagt dann „(Max-Lots)“.
- **Geldwert je 1,0 Kursbewegung für 1 Lot** (nicht Pip, nicht Tick). Automatisch: Futures laut Börse, Forex 100000, Gold (XAU) 100. EURUSD 1 Lot = 100000, XAUUSD 1 Lot (100 oz) = 100. Bei Gold zeigt der Indikator „Geldwert 100 je Lot angenommen, beim Broker pruefen“; GRÜN bleibt möglich.
- **Silber (XAG) hat keinen sicheren Standard:** je Broker 1000 oder 5000. Ohne eigenen Eintrag in „Geldwert je 1,0 Kursbewegung fuer 1 Lot (0 = automatisch)“ kommt keine Größe und die Ampel ist höchstens GELB.
- **Index-CFDs:** Kontraktgröße je Broker (oft 1 oder 10) selbst nachlesen und eintragen; auch „Lot-Schritt (Futures automatisch 1)“ und „Kleinste Groesse (Futures automatisch 1)“ beim Broker prüfen. Ohne sicheren Geldwert gibt es kein GRÜN.
- Weicht ein eingetragener Wert um mehr als 50 % vom Standard ab, kommt „Geldwert pruefen“. Hat dein Broker wirklich eine andere Kontraktgröße, bleibt diese Warnung bestehen – das ist gewollt.
- **Gründe statt Zahl:** Ist keine Größe möglich, zeigen Tabelle, Label und Alarm „Groesse - (Grund)“ statt einer Zahl. Gründe genau so: `Geldwert fehlt`, `Geldwert pruefen`, `Budget leer`, `Stop zu weit`, `unter Mindestgroesse`. Bei einer Größe über „Max“ wird gekappt (kein Fehler).
- **Hebel-Hinweis:** Liegt Größe × Kurs × Geldwert über „Max. Hebel (Nominalwert / Konto, 0 = aus)“ × Konto (Standard 30), erscheint „Hebel pruefen“, die Ampel ist höchstens GELB.
- „Spread je Trade (in Kurs-Einheiten)“ (Lite) bzw. „Spread + Slippage je Trade (in Kurs-Einheiten)“ (Full) und „Gebuehr je Lot/Kontrakt hin und zurueck (Kontowaehrung)“ (beide) fließen in die Größe ein. Steht der Spread auf 0, warnt Lite („Spread 0 eingetragen - Ergebnis zu gut“); Full zeigt in der Statistik-Zeile „OHNE Kosten“, solange Spread und Gebühr 0 sind.

## Ampel / Status
| Farbe | Bedeutung |
|---|---|
| **ROT** | Sperre: falsche Zeiteinheit oder Kerzenart, Markt geschlossen (Handelstage), außerhalb der Session, News-Pause, OR läuft noch, zu spät für 3–4 h, Tageslimit, keine klare Richtung, (Full:) Tagescheck fehlt |
| **GELB** | Richtung klar, **warten auf den Auslöser**; oder zu weit vom VWAP; oder **Signal da, aber Geldwert unsicher/fehlt, Markt nicht erkannt, Hebel zu hoch, keine Größe** |
| **GRÜN** | Auslöser da, alle Regeln erfüllt, **sicherer Geldwert und eine Größe über 0** → Label mit Stop, Ziel, Größe. Einstieg zum Open der nächsten Kerze |
| **BLAU** | Signal-Trade läuft – Stop und Ziel stehen lassen |

Kein GRÜN gibt es bei unbekanntem oder unsicherem Geldwert und wenn der Markt nicht erkannt wurde (Warnung „Markt nicht erkannt“ – dann „Markt / Session“ selbst wählen; ohne Auswahl gilt New York als Rückfall).

## Tages-Bias (R8)
Drei Teile, je +1 / 0 / −1:
1. **Lücke:** Session-Eröffnung minus Session-Schluss vom Vortag, in Tages-ATR. Ab ±0,25 ATR zählt sie.
2. **Tagestrend:** Tagesschluss gestern über SMA20 über SMA50 (= +1) oder umgekehrt (= −1). Fehlen Daten, zeigt die Zeile „Trend ?“.
3. **Erste 30 Minuten:** Richtung der Opening Range – **nur**, wenn die OR mindestens so breit ist wie der Median der letzten 20 Sessions.

Summe ≥ +2 = **BULLISCH**, ≤ −2 = **BAERISCH**, sonst **NEUTRAL**. Vor Ende der OR steht „vorlaeufig“.
**Wichtig:** Für Trades mit 3–4 h Haltedauer ist der Bias **nicht belegt**. Signale gegen den Bias bekommen den Hinweis „gegen den Bias!“. In Full kann man sie sperren: Eingabe „Nicht gegen den Tages-Bias handeln (ungetestet)“, Standard aus.
**Ehrlich:** Kein Indikator sieht, was große Händler vorhaben. Bias und „Druck jetzt“ lesen nur Spuren ab.

## Richtung und Auslöser
- **1-h-Trend:** Kurs über/unter EMA(50) der letzten abgeschlossenen Stunde, EMA steigt/fällt. **VWAP-Seite:** Long nur über, Short nur unter dem Session-VWAP. Full zusätzlich: „Tagesrichtung“ (Standard laufend), optional „ADX als Sperre (ohne Beleg)“.
- **Ausbruch:** erster Schlusskurs (5-min-Basis) außerhalb der Opening Range, gültig 60 min, **je Seite einmal am Tag**. Haben beide Seiten gebrochen: kein Ausbruchssignal mehr.
- **Rücksetzer:** nach dem Ausbruch zurück an EMA(45 min) oder VWAP, dann Kerze in Trendrichtung.
- Immer: höchstens 2 ATR vom VWAP („nicht hinterherlaufen“).
- **Stop** = 1,5 × ATR(14) auf 15 min (Eingabe „Stop = ATR x“, in Full auf 0,5 bis 4 ATR begrenzt). **Ziel** = CRV 2. Zeitstopp 240 min. Glattstellen kurz vor Session-Ende. **Nichts über Nacht.**
- **Fällt ein Einstieg aus** (Full), zählt er nicht als Tages-Trade.

## Lite: Eingaben im Überblick
- **1 Markt:** „Markt / Session“ (Standard „Automatisch (nach Symbol)“), „Eigene Session“, „Eigene Zeitzone“.
- **2 Konto und Trade:** „Kontogroesse“ (100000), „Kontowaehrung“ (USD), „Risiko pro Trade (%)“ (0.5), „Tagesverlust-Grenze (% des Kontos, 0 = aus)“ (0.0), „Heute realisiert (Kontowaehrung, Verlust negativ)“ (0.0), „Geldwert je 1,0 Kursbewegung fuer 1 Lot (0 = automatisch)“ (0.0), „Lot-Schritt (Futures automatisch 1)“ (0.01), „Kleinste Groesse (Futures automatisch 1)“ (0.01), „Max. Kontrakte/Lots laut Prop-Firm (0 = aus)“ (0.0), „Max. Hebel (Nominalwert / Konto, 0 = aus)“ (30.0), „Spread je Trade (in Kurs-Einheiten)“ (0.0), „Gebuehr je Lot/Kontrakt hin und zurueck (Kontowaehrung)“ (0.0), „Stop = ATR(15 min) x“ (1.5), „Ziel = Risiko x (CRV)“ (2.0).
- **3 Anzeige:** Schalter für Linien, Session-Hochs/-Tiefs, Signale, „Tabelle“ (Standard „Unten links“), „Marken-Namen links vom letzten Balken“ (an), „Grosse Tabellenschrift (Handy)“.
- **4 Session-Zeiten fuer Hochs/Tiefs:** Asien 0900-1500 (Tokio), London 0800-1630, New York 0930-1600 (jeweils Ortszeit).
- **5 Handelstage und News-Pause:** „Handelstage“ (Mo-Fr), „Frueher Schluss heute (HH:MM, Session-Zeitzone)“, „News-Pause 1: Beginn (HHMM, Session-Zeitzone)“, „News-Pause 1: Ende (HHMM, Session-Zeitzone)“ und dieselben zwei Eingaben für „News-Pause 2“ (Standard je 0 = aus).

### Lite: Tagesverlust-Grenze und Heute realisiert
Die Grenze prüft **nur** den Wert, den du bei „Heute realisiert (Kontowaehrung, Verlust negativ)“ einträgst (z. B. -800), nicht die virtuellen Signal-Trades. Jeden Tag neu eintragen. Ist „Tagesverlust-Grenze“ größer 0 und der Wert noch 0, erscheint der Hinweis „Heute realisiert eintragen“. Ist die Grenze erreicht, wird die Ampel ROT, es kommen keine neuen Signale und der Alarm „Tageslimit erreicht“. Standard 0 = aus. Dein Prop-Tageslimit prüfst du zusätzlich bei der Firma selbst.

### Lite: News-Pause
Zwei Zeitfenster als HHMM ohne Doppelpunkt, in der Zeitzone der Session, z. B. Beginn 830, Ende 900. Beginn = Ende = aus. In der Pause: ROT, keine neuen Signale; ein laufender Signal-Trade wird nicht beendet. Minuten 60–99 (z. B. 875) sind ungültig: Das Fenster wird ignoriert, die Warnzeile sagt es.

## Lite: Linien
- **Asien / London / NY H und T:** Hoch und Tief der **letzten fertigen** Session (Zeiten in Gruppe 4, Full: Gruppe 11). **Heute H/T**, **Vortag H/T**, **Schluss Vortag**, **Vorwoche H/T**, **6h H/T** (umstellbar auf 1h, 4h, 12h).
- Jede Linie liegt auf ihrem echten Preis. Liegen Marken eng beieinander (Abstand kleiner als das **Größere** aus 0,15 × ATR, 1/40 der Kursspanne der letzten 300 Kerzen und 2 Ticks), stehen ihre Namen in **einer** Zeile. Ob sich Labels auf deinem Chart trotzdem überdecken, bitte selbst prüfen.
- Marken sind **Hindernisse oder Ziele**, keine Einstiegssignale (R10).
- **Farben:** Tabelle in einer leichten Tönung der Chart-Hintergrundfarbe. Level-Linien sowie VWAP-, OR- und EMA-Linien wählen auf hellem Chart dunklere Farben. Die Schrift auf farbigen Zellen ist auf hellem Chart dunkel. Wie gut das aussieht, hängt von deinem Chart ab.

## Full: jeden Morgen der Tagescheck
1. **„Tages-Eingaben gelten fuer (JJJJ-MM-TT)“** auf heute setzen. Sonst bleibt die Ampel rot mit „Tagescheck fehlt“ (abschaltbar mit „Ampel nur mit heutigem Tagescheck“).
2. **„Heute realisiert inkl. Gebuehren (Kontowaehrung, Verlust negativ)“**, **„Echte Trades heute (alle Charts)“**, **„Davon Verlust-Trades“**, **„Offenes Risiko echter Trades: Verlust von jetzt bis Stop (Kontowaehrung)“** eintragen – auch von anderen Charts.
3. Bei offenen Positionen: **„Offener G/V jetzt (Kontowaehrung)“** (Standard 0).
4. Bei Trailing-Drawdown: **„Hoechster Stand fuer Trailing (vom Prop-Dashboard)“** und **„Kontostand bei Tagesbeginn (0 = Startkapital)“** vom Prop-Dashboard übernehmen.
5. Termine des Tages (CPI, FOMC, NFP …) mit Datum in „Termine mit Datum, …“, Zeitzone „Zeitzone der Termine“ (Standard America/New_York).
6. Gilt heute ein früher Schluss, trage „Frueher Schluss heute (HH:MM, Session-Zeitzone)“ ein. Ist heute kein Handelstag (Eingabe „Handelstage“, Standard Mo-Fr), zeigt die Tabelle „Markt geschlossen“.

### Equity statt Kontostand
Tageslimit und Drawdown rechnen in **jeder** Drawdown-Art mit **Equity = Kontostand bei Tagesbeginn + Heute realisiert + Offener G/V jetzt**. **Offenes Risiko** heißt: der Verlust, wenn alle offenen Trades vom aktuellen Kurs bis zum Stop laufen. **Puffer = Equity − Offenes Risiko − Grenze.** Die Tabellenzeile „Drawdown“ zeigt „Grenze“, „Puffer“ und „Richtwert je Trade“. „Trailing intraday“ nutzt weiter den „Hoechster Stand“ aus dem Prop-Dashboard.

### Full: Einstellungen (einmal)
- **7 Konto und Tagescheck:** „Kontogroesse laut Prop-Firm (Startkapital)“ (100000), „Risiko pro Trade (%)“ (0.5), „Eigener Tagesstopp (%)“ (1.0), „Tageslimit der Prop-Firm (%)“ (5.0; gilt nur bei „Eigene Regeln“), „Max. Hebel (Nominalwert / Konto, 0 = aus)“ (30.0), „Max. Trades pro Tag“ (3), „Nach so vielen Verlust-Trades Schluss“ (2) und die Größen-Eingaben (siehe „Größe, Grund und Geldwert“).
- **8 Drawdown-Grenze:** „Drawdown-Art“ (Standard `aus`; sonst statisch, trailing Tagesschluss oder trailing intraday), „Max. Drawdown als Betrag (Kontowaehrung)“, „Trailing-Grenze steigt nicht ueber Startkapital (Lock)“ (an).
- **Risiko-Faustregel:** Bei 3-%-Tageslimit Risiko pro Trade höchstens ~0,4 %.

## Prop-Profile
**Stand 11/2026. Die Regeln deiner eigenen Firma prüfst du immer selbst nach**: Programme, Regeln und Zeiten ändern sich oft. Ein Profil ist nur eine Abkürzung für Standardwerte, keine Zusage.

Nur **Full**. Eingabe **„Prop-Profil“** in Gruppe „7a Prop-Profil“, Standard **„Eigene Regeln“** (dann gelten deine Eingaben aus den Gruppen 7 bis 9). Ein Profil ersetzt nur: Tageslimit, Drawdown-Art und -Betrag, Konsistenz (an/aus und Prozent). Alles andere (Risiko, Hebel, Max. Lots, News) stellst du selbst ein.

| Profil im Code | Tageslimit | Drawdown | Konsistenz |
|---|---|---|---|
| FTMO 2-Step | 5 % | 10 %, statisch | keine |
| FTMO 1-Step | 3 % | 10 %, trailing Tagesschluss | 50 % |
| Topstep Combine 50K / 100K / 150K | 1.000 / 2.000 / 3.000 USD | 2.000 / 3.000 / 4.500 USD, trailing Tagesschluss | 55 % |
| Tradeify Growth 50K | 1.250 USD | 2.000 USD, trailing Tagesschluss | 35 % (Funded) |
| MFFU Pro 50K / 100K / 150K | keines (Tageslimit-Prüfung aus) | 2.000 / 3.000 / 4.500 USD, trailing Tagesschluss | 50 % (nur Evaluation) |
| MFFU Rapid EOD 25K / 50K | 500 / 1.000 USD, weich (Pause) | 1.000 / 2.000 USD, trailing Tagesschluss | 30 % (nur Evaluation) |
| FundedNext Stellar 2-Step | 5 % | 10 %, statisch | keine |
| E8 Pro | 2,5 % | 8 %, statisch | keine |

Die Namen in der Optionsliste lauten genau: „MFFU Pro 50K“, „MFFU Pro 100K“, „MFFU Pro 150K“, „MFFU Rapid EOD 25K“, „MFFU Rapid EOD 50K“, „FundedNext Stellar 2-Step“, „E8 Pro“.

- **FundedNext:** Ein Tagesgewinn hebt das Tageslimit an (Beispiel 100K: 2.000 Gewinn = 7.000 Limit, nach dem Reset wieder 5 %). Das Profil rechnet nur mit 5 % vom Startkapital, die Tabelle sagt „Tagesgewinn hebt das Limit an - pruefen“. Prüfe das echte Limit im Dashboard.
- **MFFU:** Die Konsistenz-Regel gilt nur in der Evaluation (Tabelle: „(Eval)“), nicht in der Funded-Phase. Pro hat bewusst kein Tageslimit. Rapid hat ein weiches Tageslimit (Pause). Die Reset-Uhrzeit von Pro ist unklar, Rapid EOD: 18:00 America/New_York. Rapid 50K in der Funded-Phase ist nicht abgedeckt (Tageslimit nicht belegt).
- **E8:** Die Zeitzone der Serverzeit (Reset 00:00) ist unklar. Der Tagesverlust von 2,5 % ist offiziell belegt, andere Quellen nennen 2 % oder 4 %; prüfe deinen Vertrag.
- Weitere Programme (Apex, Take Profit Trader, The5ers, FundingPips, andere MFFU-Programme) sind **nicht** enthalten, weil ihre Werte in der Recherche unklar blieben. Nutze dafür „Eigene Regeln“.
- **USD-Beträge** (Topstep, Tradeify, MFFU) werden über dein Konto in Prozent umgerechnet. Passt „Kontogroesse laut Prop-Firm (Startkapital)“ oder die Währung nicht zur Profilgröße (50K/100K/150K, USD), zeigt die Warnzeile **„Konto passt nicht zum Profil“**.
- **Topstep: Tageslimit des Profils anwenden** (Eingabe, Standard an): Das Tageslimit ist bei Topstep optional, bei TopstepX entfällt es. Aus = nur das Drawdown-Limit zählt.
- Die Tabellenzeile **„Prop-Profil“** zeigt Profil, wirksame Werte, Reset-Zeit und Zeitzone als Text und „Stand 11/2026 - Regeln pruefen“. Reset-Zeit: FTMO 00:00 Europe/Prague; Topstep „17:00 America/Chicago (unsicher)“, Tradeify „Reset unklar (18:00 America/New_York, nur Zweitquelle)“ – nur Text, es wird damit nichts gerechnet.
- Bei den Trailing-Profilen führst du den höchsten Stand selbst über „Hoechster Stand fuer Trailing (vom Prop-Dashboard)“ (ohne Eintrag gilt der Kontostand bei Tagesbeginn). Die Sperre am Startsaldo folgt der Eingabe „Lock“, nicht dem Profil.
- Die Tagesverlust-Basis ist je Firma verschieden (z. B. Kontostand zum Reset, Equity, Startkapital). Prüfe sie bei deiner Firma.

## Full: Konsistenz
Eingaben in Gruppe 9: „Konsistenz-Regel beachten“ (aus), „Bezug“ (Gesamtgewinn oder Gewinnziel), „Bester Tag hoechstens (%)“ (50.0), „Bester Tag bisher“, „Gewinn gesamt bisher“ (ohne heute), „Gewinnziel (bei Bezug Gewinnziel)“. Regel: max(bester Tag, heute) ≤ Prozent × (Gewinn gesamt + heute). **Das ist nur ein Hinweis, es sperrt nichts**, denn die Regel gilt bei Auszahlung oder Bestehen, nicht pro Tag. Die Zeile „Konsistenz“ zeigt „heute hoechstens +X“ (X = k/(1−k) × Gewinn gesamt bisher); sie erscheint nur, wenn der Gewinn gesamt über 0 und k unter 100 % liegt, sonst „noch kein Gesamtgewinn“ bzw. „aus“. Bei einem Profil gelten dessen Prozent.

## Full: News, Termine, Marken, Statistik
- **News-Sperre:** Termine in „Termine mit Datum, je Zeile JJJJ-MM-TT HH:MM“, dazu zwei tägliche Zeiten („Taeglich um (HHMM)“) und „Sperre +- Minuten“ (15). „Signal-Trade vor Termin schliessen“ (an). Auch „8:30“, „08:30“ und „830“ werden gelesen. Es gibt keinen automatischen Kalender – Termine trägst du selbst ein. „Fruehschluss-Tage“ und „Kein-Handel-Tage“ stehen in Gruppe 1.
- **Marken:** VWAP (+Bänder), Opening Range, Vortag Hoch/Tief und Schluss, Overnight-Hoch/-Tief, runde Zahlen, optional Initial Balance und Vorwoche. Liegt eine Marke zwischen Einstieg und Ziel, nennt die Tabelle sie.
- **Statistik:** Jedes Signal wird **virtuell** gehandelt (Einstieg nächstes Open, Kosten abgezogen), daneben ein **Münzwurf-Trade** mit gleichem Stop/Ziel. „Vorsprung … = keine Aussage“ ist der Normalfall unter ~100 Trades. „Statistik ab Datum“ hilft beim Prüfen auf älteren Daten. Sie ist In-Sample.

## Alarme
„Alarm erstellen“ → Bedingung „IG Lite“ bzw. „IG Full“ → „Beliebiger alert()-Aufruf“ oder die festen Bedingungen („Long-Signal“, „Short-Signal“; Full zusätzlich „Signal-Trade beendet“, „Session-Ende“). Einstellung „Einmal pro Kerzenschluss“.
- **Signal-Alarm:** beginnt mit „IG v5.2: LONG/SHORT … Stop-Abstand … Groesse …“. Ist keine Größe möglich, steht „Groesse - (Grund)“. „Markt nicht erkannt“ wird angehängt. Full: bei fehlendem Tagescheck vorn „TAGESCHECK FEHLT: “. Lite hängt Stop-, Ziel-Preis, „Hebel pruefen“ und den Bias an.
- **Lite:** „Tageslimit erreicht - heute keine neuen Signale“ (einmal je Session); „Signal-Stopp erreicht (virtuell)“ und „Signal-Ziel erreicht (virtuell)“ kommen sofort bei der Berührung (nicht erst zum Kerzenschluss, die Alarm-Einstellung „Einmal pro Kerzenschluss“ gilt für diese beiden nicht); „Session endet bald“ nur bei laufendem Signal-Trade.
- **Full:** „Signal-Trade beendet“, „Stop auf Einstand setzen“, „Session endet in … min“.

## Warnungen
Die Zeile „Warnung“ nennt, je nach Lage:
- **Beide:** „Markt nicht erkannt“ (Lite: „… - Session waehlen (US als Rueckfall)“, Full: „… (US-Session angenommen)“), „Wechselkurs … fehlt“ (Full: „Wechselkurs fehlt“), „Geldwert fehlt“, „Geldwert pruefen“, „Hebel pruefen“, „Frueher Schluss heute ausserhalb der Session - ignoriert“ (Lite; Full: „Fruehschluss-Zeile ungueltig“).
- **Lite zusätzlich:** Silber-Hinweis, Metall-Hinweis „Geldwert 100 je Lot angenommen, beim Broker pruefen“, „Groesse ueber 50 - Geldwert pruefen“, „Spread 0 eingetragen - Ergebnis zu gut“, „News-Pause: Minuten 60-99 ungueltig - Fenster ignoriert“, „Heute realisiert eintragen“.
- **Full zusätzlich:** „Konto passt nicht zum Profil“, „Groesse unplausibel gross“, „Tages-Eingaben ohne Datum“, „Tagesstopp nicht unter Prop-Limit“, „Tagesstopp ueber 40 % des Puffers“, „Konsistenz-Regel verletzt“. Der Silber-Hinweis steht in Full im Grund, der Gold-Hinweis („Geldwert 100 je Lot angenommen …“) in der Diagnose-Zeile.

## Kleine Hinweise zu Eigenheiten
Das sind Verhalten, keine Fehler. Am Code ändert sich dadurch nichts.
- **Alte Historie (R2-4, R1-7):** Die 5-min-Daten, aus denen Session, OR, VWAP und Signale entstehen, reichen auf vielen Konten nur Wochen bis wenige Monate zurück. Auf 1-h-Charts sind ältere Tage deshalb leer oder unvollständig, und die letzte, noch laufende Stunde ist nur eine halbe Kerze. Prüfe Statistik und ältere Tage nur auf 5 oder 15 min.
- **1 h bei Session-Ende zur halben Stunde (R2-5):** London und DAX enden um 16:30 (bzw. 17:30). Die letzte 1-h-Kerze läuft über das Ende hinaus. Die Tabelle zeigt dann „ausserhalb deiner Session“, und ein offener Signal-Trade endet dort als „Zeit“. Harmlos. Für die letzte Stunde nimm den 15-min-Chart.
- **Eigene Session über die Zeitumstellung (R1-9, R2-7):** Wählst du „Eigene Session“ über Mitternacht (z. B. 1800–1700) und läuft sie über den Tag der Zeitumstellung, kann der Session-Beginn an diesem einen Tag um eine Stunde falsch liegen. Die fertigen Sessions („Markt / Session“) sind davon nicht betroffen. An solchen Tagen die Linien nachprüfen.
- **Alarme: nur ein Weg (R1-18):** Richte pro Indikator **entweder** „Beliebiger alert()-Aufruf“ **oder** die festen Bedingungen („Long-Signal“, „Short-Signal“ …) ein, nie beides. Sonst kommt jedes Signal doppelt. Der alert()-Weg trägt den vollen Text mit Stop und Größe.
- **Lite am Handy (R5-7):** Lite hat keinen Kompakt-Modus. Es gibt nur den Schalter „Grosse Tabellenschrift (Handy)“. Wer die Tabelle knapp will, nimmt Full mit „Tabelle kompakt (Handy)“.
- **Eigener Tagesstopp und Prop-Restbudget sind zwei getrennte Rechnungen (R4-8):** Der **eigene Tagesstopp** („Eigener Tagesstopp (%)“) zählt nur Verluste: Ein Gewinn am Tag vergrößert dieses Budget nicht, es soll dich nach einem guten Start nicht zum Nachlegen verleiten. Das **Prop-Restbudget** („Prop-Rest“ in der Zeile „Tagesbudget“, aus „Tageslimit der Prop-Firm (%)“ bzw. Profil) rechnet dagegen mit der echten Tages-Equity, Gewinne und Verluste. Das kleinere von beiden gilt als Tagesbudget.
- **Konsistenz zählt Geschlossenes (R4-10):** „Heute hoechstens +X“ und der Konsistenz-Hinweis nutzen den **realisierten** Tagesgewinn. Ein offener Gewinn zählt erst, wenn du schließt. Wer kurz vor Schluss einen großen offenen Gewinn hat, rechnet ihn selbst dazu.
- **Bezug des Tageslimits (R4-7):** Das Tageslimit wird immer vom **Startkapital** gerechnet (Eingabe „Kontogroesse laut Prop-Firm (Startkapital)“). Manche Firmen messen vom Kontostand oder von der Equity bei Tagesbeginn (bei FundedNext steigt das Limit nach einem Gewinntag). Dann weicht das Limit der Tabelle ab: Nimm den Wert aus dem Dashboard der Firma und stell „Eigener Tagesstopp (%)“ vorsichtig darunter. Eine Eingabe, die den Bezug des Tageslimits wählt, gibt es bisher nicht (die Eingabe „Bezug“ in Gruppe 9 gilt nur für die Konsistenz).
- **Kosten in R bei Micro (R4-11):** Die Kosten-Angabe in R (Gebühr und Spread) wird mit dem Geldwert des **Mini-Kontrakts** gerechnet. Zeigt die Tabelle eine Micro-Größe (MNQ, MES …), sind die Kosten in R dort eher zu klein dargestellt. Die Größe selbst ist davon nicht betroffen. Rechne Gebühr je Micro-Kontrakt bei Bedarf selbst nach.

## Bekannte Grenzen
- **Kein belegter Vorteil** (der MT5-Backtest zeigt keinen Vorteil nach Kosten). Die Chart-Statistik ist In-Sample.
- Auf 1-h-Charts reicht die 5-min-Historie nur für die letzten Wochen bis Monate.
- Frühschluss-Tage: Full über Liste und „Frueher Schluss heute“, Lite nur über „Frueher Schluss heute“ (nur der heutige Tag).
- Pine kennt keinen Wirtschaftskalender: Alle News-Zeiten trägst du selbst ein.
- Bei CFDs ist das Volumen nur Tick-Volumen; der VWAP ist brauchbar, aber nicht identisch mit dem Börsen-VWAP.
- Geldwerte für Forex, Metall- und Index-CFDs sind Annahmen, die du beim Broker prüfen musst (TradingView liefert sie dafür nicht belegt).
- Lite rechnet kein Tagesbudget, keinen Drawdown und keine Konsistenz.

## Nachtrag v5.2 (2026-11-30, aus dem Chart-Check)
- **Einheit:** Größe mit „Lot“ bzw. „Kontrakt(e)“ (Lite und Full, gemeinsame Funktion `fmtQU`).
- **Full Status:** eigene Leiste gegenüber der Tabelle statt Label am Kurs (überdeckte „Statistik Chart“ und „Vergleich Muenzwurf“). Altes Verhalten per Schalter.
- **Full Tabelle:** Leerzeilen oben gegen die TradingView-Kopfzeile, „Prop-Profil“ mehrzeilig.
- **Zeiteinheit:** auf 4 h, Tag usw. keine 5-min-/15-min-Abfragen mehr (Full und Lite), damit ROT statt „Script exceeded time limit“ kommt.
- **Full Rechenlast:** „Basis-Historie (Kerzen der 5-min-/15-min-Abfrage)“, Standard 8000. Full brach auf Gold 1 h in TradingView Gratis am Zeitlimit ab. Ältere Chart-Kerzen bekommen dann keine Signale und zählen nicht in der Statistik. Auf 4 h zeigt die Ampel „ROT - Zeiteinheit (1 min bis 1 h)“ statt „Tagescheck fehlt“.
- **Marken-Namen** (Lite und Full): Standard links vom letzten Balken, damit sie nicht an der Preisachse abgeschnitten werden („Vorwoc“, „Heute I“). Schalter „Marken-Namen links vom letzten Balken“.
- **Tabellen-Hintergrund** fast deckend in der Chartfarbe (vorher schienen Kerzen und VWAP durch).
- **Lite-Tabelle** Standard unten links (vorher unten rechts, überlappte mit Full).
- **Gleichlauf-Test (R3-10):** `tests/test_pine_gleichlauf.py` prüft, dass die GEMEINSAM-Blöcke in Lite und Full gleich sind.
- **Compiler:** noch nicht im TradingView-Compiler geprüft (siehe Prüfliste, Abschnitt E). Signal-Logik unverändert.

## Änderungsverlauf v5.2 (2026-11-28)
- **Geldwert:** Metalle vor Forex; Silber ohne eigenen Eintrag = keine Größe (Geldwert pruefen), Gold 100 mit Hinweis.
- **Größe:** eine Funktion für Tabelle, Label und Alarm; Grund statt Zahl; kein GRÜN ohne sicheren Geldwert; Hebel-Hinweis (Max. Hebel 30).
- **Lite neu:** Max. Lots, Gebühr je Lot, Tagesverlust-Grenze mit „Heute realisiert“, News-Pause, Handelstage, früher Schluss, Warnzeile (9 Zeilen), Tabelle unten rechts, schnellere Stopp-/Ziel-Alarme.
- **Full neu:** Prop-Profil (FTMO 2-Step/1-Step, Topstep 50K/100K/150K, Tradeify Growth 50K, MFFU Pro 50K/100K/150K, MFFU Rapid EOD 25K/50K, FundedNext Stellar 2-Step, E8 Pro), Equity-Rechnung mit „Offener G/V jetzt“, Konsistenz als Hinweis mit „heute hoechstens +X“, Handelstage, früher Schluss heute, Kompakt-Modus mit Grund, Diagnose-Zeile, „Markt nicht erkannt“, ausgefallener Einstieg verbraucht keinen Tages-Trade.
- **Lite:** Micro-Hinweis beachtet jetzt Max. Lots und Max. Hebel.
- **Compiler:** Stand 2026-11-28: beide Dateien im TradingView-Compiler 0 Fehler, 0 Warnungen.
- **Anleitung:** Zeilen-/Gruppenzahlen mit dem Code abgeglichen, Abschnitte „Prop-Profile“ und „Lite und Full auf einem Chart“ neu, Farb-Aussage präzisiert.
- **Runde 3:** Abschnitt „Kleine Hinweise zu Eigenheiten“ (R1-7, R1-9, R1-18, R2-4, R2-5, R2-7, R4-7, R4-8, R4-10, R4-11, R5-7) und neue `CHART-PRUEFLISTE_v52.md` für den Test am Chart.
- Signal-Logik unverändert.
