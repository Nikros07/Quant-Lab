# Demo-Prüfplan EA TrendFilter_MA12 v3.12 (nur Demokonto)

Zweck: Die Schutzpfade des EA (`deploy/mt5/TrendFilter_MA12_v3.mq5`) einmal real im **Demokonto** auslösen. Kein echtes Geld, keine Anlageberatung. Zeilenangaben beziehen sich auf die `.mq5`-Datei.
Die Lot-Rechnung ist vorab ohne MT5 geprüft: `scripts/check_ea_lot_path.py`, `tests/test_ea_lot_path.py`.

## Vorbereitung

- Demokonto, Symbol z. B. US500, EA-Eingaben Standard (Stop-Modus 0), `InpTradingOn = true`, `InpLogCsv = true`.
- Log lesen: Reiter „Experten“ (Journal) im Terminal. CSV: `TrendFilter_MA12_v3_log.csv` im Common-Files-Ordner.
- Der EA prüft nur einmal pro neuem Tagesbalken (Z. 799) und ist bei Standard-Eingaben ohne Stop. Für die Schritte 2 bis 4 brauchst du Schalter (siehe je Schritt) und ein Signal LONG. Ist das Signal FLAT, passiert nichts: das ist dann kein Fehler.
- Nach jedem Schritt Ergebnis notieren (bestanden / abweichend, Uhrzeit, Journal-Auszug).

## Schritt 1: Neustart mit offener Position, Zustand bleibt

Aufbau: EA hält eine Long-Position (Demokonto). Zum Prüfen von Stop und Höchstkurs `InpUseTrail = true` setzen (sonst gibt es keinen Stop).

| Aktion | Erwartet | Log-Zeile |
|---|---|---|
| EA vom Chart entfernen, wieder anhängen (oder Terminal neu starten) | Keine zweite Position, keine neue Order. Stop der Position bleibt unverändert. | `Zustand wiederhergestellt: Position seit <Zeit>, Einstieg <Preis>, Stop <Preis>, Höchstkurs <Preis>` |
| Nächsten Tagesbalken abwarten | Signal LONG, Position „long“, kein neuer Kauf | `Signal ...: ... -> LONG \| Position: long`, kein `LONG eröffnet` |
| Variante: Position war im laufenden Monat per Stop beendet, dann Neustart | Kein Wiedereinstieg bis zum nächsten Monat | `Zustand wiederhergestellt: Position im Monat <YYYYMM> per Stop/Ziel beendet, kein Wiedereinstieg bis zum nächsten Monat` |

| G: Neustart mit Stops an (`InpStopMode` 2 bis 5 oder `InpUseTrail`), Position ohne SL, auch direkt nach Terminalstart (Tageshistorie evtl. noch nicht geladen) | Keine neue Order. SL wird neu bestimmt und per Änderung gesetzt; fehlen Daten, wird vorgemerkt und alle 300 s (höchstens 12 je Tagesbalken) wiederholt, bis der SL steht | `Position ohne SL nach Neustart: SL neu bestimmt ...` bzw. `WARNUNG: ... SL nicht bestimmbar ... vorgemerkt`, dann `SL-Neubestimmung nach Neustart, Versuch n/12` |

Prüfen: Einstieg und Stop in der Zeile stimmen mit Terminal-Reiter „Handel“ überein (Z. 648-699). Bei G: Position hat nach spätestens einigen Minuten einen SL (Reiter „Handel“), kein zweiter Kauf. Beachten (M2): Der neu bestimmte Stop kann höher liegen als der ursprüngliche; liegt er über dem Bid, schließt der Tageslauf die Position als „Struktur-Stop“, ein Ausstieg, den es ohne Neustart nicht gäbe. Das ist gewolltes Verhalten, kein Fehler.

## Schritt 2: Echtes Stop-Level des Brokers

Ziel: Verhalten, wenn SL oder TP zu nah am Kurs liegt.

1. Im Journal `OnInit`-Zeile und in der Symbolspezifikation das `Stops Level` (SYMBOL_TRADE_STOPS_LEVEL) des Symbols notieren.
2. `InpUseTrail = true`, `InpTrailMult` klein (z. B. 0,5), damit der Stop nahe am Kurs liegt, oder `InpUseRR = true` mit `InpRR = 1,0` für ein nahes Ziel. Neuen Einstieg abwarten.

| Fall | Erwartet | Log-Zeile |
|---|---|---|
| SL näher als Stop-Level | SL wird nicht gesetzt, seit v3.11 vorgemerkt und alle 5 Min nur per Änderung wiederholt (höchstens 12 je Tag, keine zweite Order) | `SL <x> liegt innerhalb des Stop-Levels ...`, dann `SL <x> nicht gesetzt - Wiederholung alle 300 s ...`, `SL-Wiederholung <i>/12: SL <x>`, bei Erfolg `SL nach Wiederholung gesetzt` |
| TP näher als Stop-Level | Seit v3.11: TP wird weggelassen, SL allein gesetzt | `TP <x> liegt innerhalb des Stop-Levels (<y> über Bid nötig) - TP weggelassen, SL allein gesetzt` |
| SL/TP unverändert am Folgetag | Keine Änderungsanfrage | keine `PositionModify`-Zeile (Z. 608-610) |

## Schritt 3: Ablehnung und Wiederholung

Ziel: Order wird abgelehnt (z. B. Markt geschlossen, `InpTradingOn` mit zu großem Lot per `InpFixedLots`, Handel am Terminal ausschalten über „Algo-Handel“ oder Konto mit nicht erlaubtem Handel).

| Aktion | Erwartet | Log-Zeile |
|---|---|---|
| Signal LONG, Kauf wird abgelehnt | Wiederholung frühestens nach 5 Minuten: 1 Erstversuch + höchstens 12 Wiederholungen = 13 Versuche je Tagesbalken (im Tester belegt, Welle B) | `Kauf fehlgeschlagen: <Code> <Text>` im Abstand von mindestens 5 Minuten |
| 12 Wiederholungen aufgebraucht | Bis zum nächsten Tag kein weiterer Versuch | `Wiederholversuche für Tagesbalken <Zeit> aufgebraucht - bis zum nächsten Tag keine weiteren Versuche` |
| Schließen schlägt fehl (Signal FLAT) | gleiche Drosselung | `Schließen fehlgeschlagen: <Code> <Text>` |
| Zu wenig freie Margin | Kauf übersprungen, **keine Wiederholung** (siehe Frage A) | `Nicht genug freie Margin (<x> nötig) – Kauf übersprungen` |
| Konto zu klein für Mindestlot (mehr als 125 % des Solls), seit v3.11 auch bei `InpFixedLots` | Kein Kauf, keine Wiederholung (im Tester belegt, Welle C) | `Konto zu klein: Mindestlot ...` dann `Lotgröße 0 – Kauf übersprungen` |

## Schritt 4: Keine doppelte Order

| Aktion | Erwartet | Log-Zeile |
|---|---|---|
| Nach abgelehntem Kauf Handel wieder erlauben, Wiederholung abwarten | Genau **ein** Kauf, danach Position „long“ | ein `LONG eröffnet: ...`, danach `Position: long` |
| Während Position offen: EA neu anhängen, Tageswechsel abwarten | Kein zweiter Kauf | kein weiteres `LONG eröffnet` |
| Terminal-Reiter „Handel“ nach allen Schritten | Eine Position je Magic-Nummer | Anzahl Positionen = 1 |

Hinweis: Auf Hedging-Konten zählt `FindPosition` mehrere Tickets zusammen (Z. 623-642); die Prüfung „nur eine Position“ gilt dort für den Normalbetrieb.

## Auffälligkeiten aus dem Code: Entscheidungsfragen (Stand v3.10, Antworten unten)

- **A: Margin-Ablehnung ohne Wiederholung.** Bei zu wenig freier Margin (Z. 856-862) und bei Lot 0 (Z. 849-853) kehrt der EA zurück, ohne `ScheduleRetry`. Der Tagesbalken ist als erledigt markiert, es folgt erst am nächsten Tag ein neuer Versuch. Im Monatssystem heißt das: ein Tag Verzug, kein Dauerversuch. Soll das so bleiben (kein Order-Spam) oder soll auch hier gedrosselt wiederholt werden?
- **B: Fehlgeschlagene Stop-Anfrage nach erfolgreichem Kauf.** Wird der SL beim Einstieg wegen Stop-Level nicht gesetzt oder abgelehnt (Z. 617-618, 612-616), bleibt die Position ohne Stop und es gibt keine Wiederholung am selben Tag. Mit Trailing wird es am Folgetag erneut versucht, ohne Trailing nicht. Ist „Position ohne Stop bis zum nächsten Tag“ akzeptabel?
- **C: Stop-Level-Prüfung nur für den SL, nicht für das Ziel (TP).** Die Prüfung (Z. 611-616) vergleicht nur den SL mit dem Bid. Ein TP, der näher als das Stop-Level liegt, wird nicht vorab geprüft, sondern geht an den Broker. Folge: Die Änderung kann abgelehnt werden, und weil SL und TP in einem Aufruf stehen, kann dann auch der SL nicht gesetzt sein. Soll der TP eine eigene Vorprüfung bekommen?
- **D: Lot-Schutz gilt nicht bei `InpFixedLots`.** Feste Lots unter dem Broker-Minimum werden still auf das Minimum angehoben (Z. 726, 732); der 25-%-Schutz greift nur bei Exposure-Rechnung. Gewollt? (Im Test `test_fixed_lots_umgehen_25_prozent_schutz` festgehalten.)
- **E: Lot-Rundung auf 2 Nachkommastellen.** `NormalizeDouble(lots, 2)` (Z. 733) würde bei einem Broker mit Lot-Schritt 0,001 Stellen abschneiden. Für US500 wohl ohne Folge, vor Brokerwahl prüfen.
- **F: Wiederherstellung nach Neustart.** Die Monatssperre nach Stop wird nur für den **laufenden** Monat aus der Historie gelesen (Z. 675-698). Ein Neustart im Folgemonat startet ohne Sperre, was gewollt ist; relevant nur, falls der Broker Historie kürzt.

## Entscheidungen und Stand v3.11 (2026-11-30)

Entschieden von der Geschäftsführung unter Nicks Delegation („mach so wie du denkst“). Nick kann jede Entscheidung zurückdrehen.

| Frage | Entscheidung | Stand |
|---|---|---|
| A Margin ohne Wiederholung | bleibt so | Ein Tag Verzug statt Order-Spam; im Tester belegt (Welle B). |
| B SL nach Kauf gescheitert | behoben in v3.11 | SL wird vorgemerkt und nur per `PositionModify` wiederholt. Nicht im Tester auslösbar, hier in Schritt 2 prüfen. |
| C TP ohne Vorprüfung | behoben in v3.11 | TP zu nah: wird weggelassen, SL allein gesetzt. Nicht im Tester auslösbar, Schritt 2. |
| D Fixed Lots ohne Schutz | behoben in v3.11 | Mindestlot über 125 % der festen Lots: kein Kauf. Im Tester belegt (0,001 bei Minimum 0,1: 0 Deals). |
| E Rundung auf 2 Stellen | behoben in v3.11 | Stellen aus dem Lot-Schritt. Python-Nachbau mit Tests; Tester-Lauf mit Lot-Schritt 0,001 offen (kein passendes Symbol bekannt). |
| F Neustart, nur laufender Monat | bleibt so | Gewollt. |
| 12 oder 13 Versuche | Text korrigiert, EA bleibt | 1 Erstversuch + 12 Wiederholungen. |

Regression: v3.10 und v3.11 auf US500 D1 2012–2022 liefern dieselben 16 Deals (Zeit, Richtung, Volumen, Preis) und denselben Endsaldo (`results/EA_v311_regression.md`, `results/mt5_v311/`). Lauf im Modell 2 (Eröffnungskurse), weil Modell 1 im Tester ab 2017 hing; der EA wertet nur den Tagesbalken aus.

### Neu aus der Gegenprüfung (offen, für Nick)

- **G: Neustart bei Position ohne SL (in v3.12 umgesetzt, Demo-Prüfung offen).** Der EA bestimmt den SL nach Neustart neu und setzt ihn per PositionModify; fehlen Daten (z. B. direkt nach Terminalstart), wird gedrosselt wiederholt (300 s, höchstens 12 je Tagesbalken). Standard ist `InpStopMode = 0` (kein Stop), dort ohne Folge. Prüfen in Schritt 1 (Neustart mit Stops an, auch direkt nach Terminalstart).
- **M2: neu bestimmter Stop kann abweichen.** Er wird aus heutigen Daten berechnet, kann höher liegen als der ursprüngliche und, liegt er über dem Bid, zum Ausstieg („Struktur-Stop“) führen, den es ohne Neustart nicht gäbe. Bewusst nicht im Code geändert.
- **Bekannte niedrige Befunde (N1 bis N5):** N1 `g_stopLvl` wird in G auch bei gescheitertem PositionModify gesetzt. N2 Freeze-Level-Prüfung konservativ, bei Freeze 0 ohne Wirkung. N3 bei `iTime` = 0 nur Log-Spam nach 12 Versuchen. N4 ohne `InpUseRR` wird ein Fremd-TP entfernt. N5 bei mehreren Positionen gleicher Magic nur das letzte Ticket. Alle ohne Order-Risiko.
- **Freeze-Level** (`SYMBOL_TRADE_FREEZE_LEVEL`) wird nicht vorab geprüft. Eine Ablehnung deswegen fängt die SL-Wiederholung auf. Bei der Brokerwahl ansehen.
