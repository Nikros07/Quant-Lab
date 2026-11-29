# Demo-Prüfplan EA TrendFilter_MA12 v3.10 (nur Demokonto)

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

Prüfen: Einstieg und Stop in der Zeile stimmen mit Terminal-Reiter „Handel“ überein (Z. 648-699).

## Schritt 2: Echtes Stop-Level des Brokers

Ziel: Verhalten, wenn SL oder TP zu nah am Kurs liegt.

1. Im Journal `OnInit`-Zeile und in der Symbolspezifikation das `Stops Level` (SYMBOL_TRADE_STOPS_LEVEL) des Symbols notieren.
2. `InpUseTrail = true`, `InpTrailMult` klein (z. B. 0,5), damit der Stop nahe am Kurs liegt, oder `InpUseRR = true` mit `InpRR = 1,0` für ein nahes Ziel. Neuen Einstieg abwarten.

| Fall | Erwartet | Log-Zeile |
|---|---|---|
| SL näher als Stop-Level | SL wird nicht gesetzt, Position bleibt offen (ohne Stop) | `SL <x> liegt innerhalb des Stop-Levels (<y> unter Bid nötig) - nicht gesetzt` |
| TP näher als Stop-Level | Siehe Entscheidungsfrage C: Der EA prüft den TP nicht selbst, die Änderung kann der Broker ablehnen | erwartet: `SL/TP setzen fehlgeschlagen: <Code> <Text>` (so zu beobachten) |
| SL/TP unverändert am Folgetag | Keine Änderungsanfrage | keine `PositionModify`-Zeile (Z. 608-610) |

## Schritt 3: Ablehnung und Wiederholung

Ziel: Order wird abgelehnt (z. B. Markt geschlossen, `InpTradingOn` mit zu großem Lot per `InpFixedLots`, Handel am Terminal ausschalten über „Algo-Handel“ oder Konto mit nicht erlaubtem Handel).

| Aktion | Erwartet | Log-Zeile |
|---|---|---|
| Signal LONG, Kauf wird abgelehnt | Wiederholung frühestens nach 5 Minuten, höchstens 12 Versuche je Tagesbalken | `Kauf fehlgeschlagen: <Code> <Text>` im Abstand von mindestens 5 Minuten |
| 12 Versuche aufgebraucht | Bis zum nächsten Tag kein weiterer Versuch | `Wiederholversuche für Tagesbalken <Zeit> aufgebraucht - bis zum nächsten Tag keine weiteren Versuche` |
| Schließen schlägt fehl (Signal FLAT) | gleiche Drosselung | `Schließen fehlgeschlagen: <Code> <Text>` |
| Zu wenig freie Margin | Kauf übersprungen, **keine Wiederholung** (siehe Frage A) | `Nicht genug freie Margin (<x> nötig) – Kauf übersprungen` |
| Konto zu klein für Mindestlot (mehr als 125 % des Solls) | Kein Kauf, keine Wiederholung | `Konto zu klein: Mindestlot ...` dann `Lotgröße 0 – Kauf übersprungen` |

## Schritt 4: Keine doppelte Order

| Aktion | Erwartet | Log-Zeile |
|---|---|---|
| Nach abgelehntem Kauf Handel wieder erlauben, Wiederholung abwarten | Genau **ein** Kauf, danach Position „long“ | ein `LONG eröffnet: ...`, danach `Position: long` |
| Während Position offen: EA neu anhängen, Tageswechsel abwarten | Kein zweiter Kauf | kein weiteres `LONG eröffnet` |
| Terminal-Reiter „Handel“ nach allen Schritten | Eine Position je Magic-Nummer | Anzahl Positionen = 1 |

Hinweis: Auf Hedging-Konten zählt `FindPosition` mehrere Tickets zusammen (Z. 623-642); die Prüfung „nur eine Position“ gilt dort für den Normalbetrieb.

## Auffälligkeiten aus dem Code: Entscheidungsfragen für Nick (kein Fix vorgenommen)

- **A: Margin-Ablehnung ohne Wiederholung.** Bei zu wenig freier Margin (Z. 856-862) und bei Lot 0 (Z. 849-853) kehrt der EA zurück, ohne `ScheduleRetry`. Der Tagesbalken ist als erledigt markiert, es folgt erst am nächsten Tag ein neuer Versuch. Im Monatssystem heißt das: ein Tag Verzug, kein Dauerversuch. Soll das so bleiben (kein Order-Spam) oder soll auch hier gedrosselt wiederholt werden?
- **B: Fehlgeschlagene Stop-Anfrage nach erfolgreichem Kauf.** Wird der SL beim Einstieg wegen Stop-Level nicht gesetzt oder abgelehnt (Z. 617-618, 612-616), bleibt die Position ohne Stop und es gibt keine Wiederholung am selben Tag. Mit Trailing wird es am Folgetag erneut versucht, ohne Trailing nicht. Ist „Position ohne Stop bis zum nächsten Tag“ akzeptabel?
- **C: Stop-Level-Prüfung nur für den SL, nicht für das Ziel (TP).** Die Prüfung (Z. 611-616) vergleicht nur den SL mit dem Bid. Ein TP, der näher als das Stop-Level liegt, wird nicht vorab geprüft, sondern geht an den Broker. Folge: Die Änderung kann abgelehnt werden, und weil SL und TP in einem Aufruf stehen, kann dann auch der SL nicht gesetzt sein. Soll der TP eine eigene Vorprüfung bekommen?
- **D: Lot-Schutz gilt nicht bei `InpFixedLots`.** Feste Lots unter dem Broker-Minimum werden still auf das Minimum angehoben (Z. 726, 732); der 25-%-Schutz greift nur bei Exposure-Rechnung. Gewollt? (Im Test `test_fixed_lots_umgehen_25_prozent_schutz` festgehalten.)
- **E: Lot-Rundung auf 2 Nachkommastellen.** `NormalizeDouble(lots, 2)` (Z. 733) würde bei einem Broker mit Lot-Schritt 0,001 Stellen abschneiden. Für US500 wohl ohne Folge, vor Brokerwahl prüfen.
- **F: Wiederherstellung nach Neustart.** Die Monatssperre nach Stop wird nur für den **laufenden** Monat aus der Historie gelesen (Z. 675-698). Ein Neustart im Folgemonat startet ohne Sperre, was gewollt ist; relevant nur, falls der Broker Historie kürzt.
