# Intraday Guide v5 – Anleitung (Lite und Full)

Dateien (Pine v6, Indikator), Stand 2026-11-17 (Full = v5.1):
- `Intraday_Guide_v5_Lite.pine` – **ruhige Fassung**: Tages-Bias, Marken, Signale mit Stop/Ziel/Größe, Tabelle mit 6 Zeilen, wenige Eingaben.
- `Intraday_Guide_v5_Full.pine` – **alles**: zusätzlich Tagescheck fürs Prop-Konto, News-Sperre, Drawdown-Grenze, Konsistenz-Regel, Noise-Band, Statistik mit Münzwurf-Vergleich, viele Marken.
- `Intraday_Guide_v4.pine` – Vorgänger, bleibt als Rückfall.

**Geprüft:** Lite kompiliert im TradingView-Compiler mit 0 Fehlern und 0 Warnungen. **Full v5.1 ist noch nicht im TradingView-Compiler geprüft** (Kompilier-Check folgt).
**Backtest:** MT5-Backtest 2015–2026 auf 7 Märkten zeigt **keinen Vorteil der Signale nach Kosten**. Nutze die Signale daher als Filter oder Risiko-Hilfe, nicht als Handelsbefehl.
**Keine Anlageberatung.** Grundlage: `research/intraday/R1`–`R10`.

## Welche Version?
| | Lite | Full |
|---|---|---|
| Für wen | „Sag mir Bias, Richtung, Stop, Größe – fertig“ | Prop-Konto eng überwachen, alles selbst einstellen |
| Eingaben | Markt, Konto, Risiko, Stop/Ziel, Anzeige | ~80, in 10 Gruppen |
| Tabelle | 6 Zeilen | bis ~20 Zeilen (kompakt-Modus fürs Handy) |
| Feste Regeln | OR 30 min, Ausbruch 60 min gültig, max. 3 Signale und 2 Verluste am Tag, Zeitstopp 240 min | alles einstellbar |
| Prop-Schutz | nur Tageszähler | Tagescheck, Tageslimit, Drawdown-Art, Konsistenz, News |

Beide rechnen Bias, Opening Range, VWAP und die Richtungsfilter gleich. Lite ist Full mit festen Standardwerten, ohne die Prop-Module, dafür mit Session-Hochs/-Tiefs und „Druck jetzt“.

## Full v5.1 (Stand 2026-11-17): was neu ist
- **Session-Marken:** Hoch und Tief der Sessions sind jetzt auch in Full sichtbar.
- **Beschriftung ohne Überlappung:** Nahe Marken stehen in einer Zeile untereinander statt übereinander.
- **Chart-Farben:** Linien und Tabelle passen sich dem Hintergrund an (wie in Lite).
- **Tabellenposition:** Standard oben rechts.
- **Wochenend-Fix:** Am Wochenende und zu Sessionbeginn stimmen Datum und Tageswerte jetzt.
- **Markt/Session automatisch:** Standard ist „Automatisch (nach Symbol)“. Forex und Gold → London, DAX → Berlin, US-Indizes → New York.
- **Geldwert je Punkt automatisch:** Futures laut Börse, Forex 100000, Gold 100, Silber 5000. Warnung, wenn ein eingetragener Wert nicht passt oder die Größe über 50 Lots liegt.
- **Aufgeräumte Anzeige:** Eingaben und Plot-Werte stehen nicht mehr in der Legende oder auf der Preisachse.
- **Zeitzonen:** Auswahl jetzt als Liste.
- **Lite und Full nicht zusammen:** Beide Tabellen stehen oben rechts, die Marken wären doppelt. Full enthält alles aus Lite. Also nur eine Version auf den Chart legen.

**Die 13 Korrekturen (kurz):**
1. News-Ausstieg: Die Sperre nutzt bei „bald“ und „jetzt“ dieselbe Zeitlogik.
2. Tagescheck: Signale, Wiederfreigabe und Alarme laufen über einen eigenen Tagescheck. Ampel-Grün verlangt ihn. Der Alarmtext zeigt „(Tagescheck fehlt)“.
3. Datum: Vor dem Open gilt das Datum der kommenden Session. Nach Schluss bleibt es das heutige.
4. Noise-Band: Ein Rasterwechsel zählt, sobald die Kerze eine Grenze erreicht oder überschreitet. Nur bei passendem Chart-Raster.
5. Pullback-Fenster: Mindestens die Chart-Kerzenzeit, damit nichts verloren geht.
6. Übergeordneter Trend: Auf 1 h wird nicht mehr die 4-h-Kerze genommen.
7. News-Liste: „8:30“, „08:30“ und „830“ werden alle gelesen. Vorher wurde „8:30“ verworfen. Gleiches gilt für die Frühschluss-Liste.
8. Rücksetzer: Eigene Zähler je Seite, zurückgesetzt bei jeder neuen Session. Wie in Lite.
9. Chartart: Nur normale Kerzen. Heikin Ashi, Renko usw. geben kein Signal.
10. Offenes Risiko: Zählt nur am heutigen Tag.
11. Gap-ATR: Wird vor seiner Nutzung berechnet.
12. Volumen und Richtung: Außerhalb der Session 0.
13. Trend: Kommt aus Tages- und SMA-Daten. Fehlen Daten, zeigt die Bias-Zeile „Trend ?“.

**Hinweis:** Die Korrekturen sind mit Pine v6 durchdacht, aber noch nicht in TradingView geladen. Vor dem Einsatz bitte einmal in den Pine-Editor laden.

## Lite: was du siehst (Stand 2026-11-08)
**Tabelle (8 Zeilen):**
1. **Bias heute:** BULLISCH, BAERISCH oder NEUTRAL, mit den drei Teilen (Erklärung unten).
2. **Druck jetzt:** **Käufer vorn**, wenn der Kurs über VWAP **und** über dem Session-Open liegt; **Verkäufer vorn** im umgekehrten Fall; sonst „gemischt“. Der VWAP ist der Durchschnittspreis aller Umsätze des Tages und die Messlatte großer Händler. Vor der Session steht hier die Lücke bis jetzt.
3. **Status:** die Ampel.
4. **Nächste Marken:** die nächste Marke über und unter dem Kurs, mit Abstand in ATR.
5. **Stop / Ziel**, 6. **Größe / Risiko** (bei NQ/ES/YM/RTY mit Micro-Hinweis, wenn kein Mini passt).
7. **Zeit:** welche großen Sessions gerade offen sind und wie viele Minuten deine Session noch hat.
8. **Heute:** Signale und Verluste gegen das Tageslimit.

**Linien (gepunktet, mit Namen am rechten Rand):**
- **Asien / London / NY H und T:** Hoch und Tief der **letzten fertigen** Session. Zeiten: Tokio 09:00–15:00, London 08:00–16:30, New York 09:30–16:00 (Ortszeit, Sommerzeit automatisch). Änderbar in Gruppe 4.
- **Heute H/T** (laufender Tag laut Tageskerze), **Vortag H/T**, **Schluss Vortag**, **Vorwoche H/T**.
- **6h H/T:** Hoch und Tief der letzten fertigen 6-h-Kerze (umstellbar auf 1h, 4h, 12h).
- Jede Linie liegt auf ihrem echten Preis. Liegen Marken eng beieinander (ca. 1/40 der Kursspanne der letzten 300 Kerzen), stehen ihre Namen in **einer** Zeile, von oben nach unten: „Vorwoche H 4082.87 | London H 4081.22 | NY H 4078.63“. Gleicher Preis: „London T / Heute T / 6h T 4027.43“.
- Laut R10 sind Marken **Hindernisse oder Ziele**, keine Einstiegssignale.
- **Farben passen sich dem Chart an:** Tabelle in einer leichten Tönung der Chart-Hintergrundfarbe, Schrift in der Textfarbe des Charts. Auf hellem Hintergrund kommen kräftige dunkle Linienfarben, auf dunklem helle. Tabelle standardmäßig **oben rechts** (oben links verdeckt sie Symbolname und Kauf-/Verkauf-Knöpfe).

**Ehrlich zum Bias:** Kein Indikator sieht, was große Händler vorhaben. Bias und „Druck jetzt“ lesen nur Spuren ab: Lücke, Tagestrend, Eröffnungsrichtung, Lage zum VWAP. Für Trades mit 3–4 h ist das **nicht belegt**.

## Einfügen (beide Versionen)
1. TradingView → unten **Pine Editor** → **Neu** → *Indikator*.
2. Alles markieren (Strg+A), Code aus der `.pine`-Datei einfügen (Strg+V), **Speichern**.
3. **Zum Chart hinzufügen**. Zeiteinheit **5 min bis 1 h**.
4. Einstellungen (Zahnrad): Markt/Session, Kontogröße, Risiko. Bei CFDs **Geldwert je 1,0 Kursbewegung** eintragen (siehe unten), sonst zeigt die Größe „?“.

## Zeiteinheiten 5 min bis 1 h
- Session, Opening Range, VWAP und die schnelle EMA werden **immer auf 5-min-Kerzen** gerechnet, ATR auf 15 min. Deshalb liegen VWAP, OR-Linien, Stop-Abstand und Bias auf 5 m, 15 m, 30 m und 1 h **auf denselben Werten**.
- Signale entstehen nur **zum Kerzenschluss** des Charts. Auf 1 h kommt dasselbe Signal also bis zu 55 min später als auf 5 min, manchmal gar nicht (wenn der Ausbruch innerhalb der Stunde wieder zurückläuft). Weniger, aber ruhigere Signale.
- Übergeordneter Trend: EMA(50) der letzten **abgeschlossenen** 1-h-Kerze, auf jeder Zeiteinheit gleich (Lite und Full seit v5.1; Full nimmt nicht mehr die 4-h-Kerze).
- Rücksetzer-Fenster: mindestens eine Chart-Kerze, damit auf 1 h keine Rücksetzer verloren gehen (Lite und Full).
- Unter 5 min und über 1 h bleibt die Ampel rot („nur 5-min- bis 1-h-Charts“).
- Empfehlung: **15 min** als Hauptchart (guter Kompromiss), 5 min zum Feinschauen.

## Tages-Bias (R8)
Drei Teile, je +1 / 0 / −1:
1. **Lücke:** Session-Eröffnung minus Session-Schluss vom Vortag, gemessen in Tages-ATR. Ab ±0,25 ATR zählt sie. Vor dem Open zählt die Lücke „bis jetzt“.
2. **Tagestrend:** Tagesschluss gestern über SMA20 über SMA50 (= +1) oder umgekehrt (= −1).
3. **Erste 30 Minuten:** Richtung der Opening Range (Schluss nach 30 min gegen Eröffnung) – **nur**, wenn die OR mindestens so breit ist wie der Median der letzten 20 Sessions (sonst 0).

Summe ≥ +2 = **BULLISCH**, ≤ −2 = **BAERISCH**, sonst **NEUTRAL**. Vor Ende der OR steht „vorläufig“.
**Wichtig:** Für Trades mit 3–4 h Haltedauer ist der Bias **nicht belegt** (R8). Er ist eine Orientierung, kein Signal. Signale gegen den Bias bekommen den Hinweis „gegen den Bias!“. In Full kann man sie sperren („Nicht gegen den Tages-Bias handeln“, Standard aus).

## Ampel / Status
| Farbe | Bedeutung |
|---|---|
| **ROT** | Sperre: falsche Zeiteinheit, außerhalb der Session, OR läuft noch, zu spät für 3–4 h, Tageslimit, keine klare Richtung |
| **GELB** | Richtung klar, **warten auf den Auslöser** (oder zu weit vom VWAP – Rücksetzer abwarten) |
| **GRÜN** | Auslöser da, alle Regeln erfüllt → Label mit Stop, Ziel, Größe. Einstieg zum Open der nächsten Kerze |
| **BLAU** | Signal-Trade läuft – Stop und Ziel stehen lassen |

## Richtung (beide Versionen)
- **1-h-Trend:** Kurs über/unter EMA(50) der letzten abgeschlossenen Stunde, EMA steigt/fällt.
- **VWAP-Seite:** Long nur über, Short nur unter dem Session-VWAP.
- Full zusätzlich: Tagesrichtung (Standard *laufend*), optional ADX und Bias-Sperre.

## Auslöser
- **Ausbruch:** erster Schlusskurs (5-min-Basis) außerhalb der Opening Range, gültig 60 min, **je Seite einmal am Tag**. Hat der Kurs schon beide Seiten gebrochen: kein Ausbruchssignal mehr.
- **Rücksetzer:** nach dem Ausbruch zurück an EMA(45 min) oder VWAP (in den letzten 30 min), dann Kerze in Trendrichtung.
- Immer: höchstens 2 ATR vom VWAP entfernt („nicht hinterherlaufen“).

## Stop, Ziel, Größe
- Stop = 1,5 × ATR(14) auf 15 min. Ziel = CRV 2. Zeitstopp 240 min. Glattstellen kurz vor Session-Ende. **Nichts über Nacht.**
- Größe = Risiko / ((Stop + Spread) × Geldwert je Punkt), abgerundet auf den Lot-Schritt. **Futures: ganze Kontrakte**, Geldwert automatisch.
- **Geldwert je 1,0 Kursbewegung für 1 Lot** (CFDs, beim Broker prüfen): EURUSD 100000, XAUUSD 100 (1 Lot = 100 oz), Index-CFDs je nach Broker (oft 1 oder 10). Nicht Pip, nicht Tick.

## Full: jeden Morgen der Tagescheck
1. **„Tages-Eingaben gelten für“** auf das heutige Datum setzen (JJJJ-MM-TT). Ohne das bleibt die Ampel rot (abschaltbar).
2. **Heute realisiert**, **echte Trades heute**, **davon Verluste**, **offenes Risiko** eintragen – auch von anderen Charts.
3. Termine des Tages (CPI, FOMC, NFP …) mit Datum in die Liste, Zeitzone New York.
4. Bei Trailing-Drawdown: **höchsten Stand** und **Kontostand bei Tagesbeginn** vom Prop-Dashboard übernehmen.

Full-Einstellungen (einmal): Tageslimit der Prop-Firm (FTMO 2-Step 5 %, 1-Step 3 % – **eigene Regeln prüfen**), Drawdown-Art, Gebühr je Kontrakt, Max. Kontrakte, Konsistenz-Regel, Frühschluss- und Kein-Handel-Tage. Risiko pro Trade bei 3-%-Tageslimit höchstens ~0,4 %.

## Full: Marken
VWAP (+Bänder), Opening Range, Vortag Hoch/Tief und Session-Schluss, **Overnight-Hoch/-Tief**, runde Zahlen, optional Initial Balance (erste 60 min) und Vorwoche. Laut R10 sind Marken **Hindernisse oder Ziele**, keine Einstiegssignale: Liegt eine Marke zwischen Einstieg und Ziel, nennt die Tabelle sie.

## Full: Statistik richtig lesen
- Jedes Signal wird **virtuell** gehandelt (Einstieg nächstes Open, Kosten abgezogen), daneben ein **Münzwurf-Trade** mit gleichem Stop/Ziel/Zeitstopp.
- „Vorsprung ±x R = keine Aussage“: Unterschied kleiner als zwei Standardfehler – der Normalfall unter ~100 Trades.
- „Statistik ab Datum“: Einstellungen auf älteren Daten wählen, danach nur ab diesem Datum ansehen.

## Alarme
„Alarm erstellen“ → Bedingung „IG Lite“ bzw. „IG Full“ → „Beliebiger alert()-Aufruf“ (Text mit Stop-Abstand, Größe, Bias) oder die festen Bedingungen Long/Short. Immer „Einmal pro Kerzenschluss“.

## Bekannte Grenzen
- **Kein Backtest, kein belegter Vorteil.** Die Chart-Statistik ist In-Sample.
- Auf 1-h-Charts reicht die 5-min-Historie nur für die letzten Wochen bis Monate; ältere Kerzen zeigen dann keine OR/VWAP.
- Frühschluss-Tage kennt nur Full (Liste). Lite rechnet mit der normalen Session-Länge.
- Bei CFDs ist das Volumen nur Tick-Volumen; der VWAP ist trotzdem brauchbar, aber nicht identisch mit dem Börsen-VWAP.
