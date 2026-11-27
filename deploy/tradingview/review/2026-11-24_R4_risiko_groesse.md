# R4: Risiko und Positionsgröße (Full und Lite)
Geprüft: Full:118-136, 140-150, 700-772, 975-1001, 1300-1360; Lite:28-34, 258, 316-331, 362-374, 384, 588-590 · Stand 2026-11-24

## Kurzfazit
Die Grundformel (Risiko / ((Stop + Spread) * Geldwert + Gebühr), abgerundet) stimmt, alle drei Handrechnungen treffen den Code. Der Geldwert-Fehler aus dem Chart-Befund (100 statt 100000) wird durch `pvWarn` und `qBig` abgefangen, aber `pvWarn` nur, wenn der Nutzer einen Wert einträgt. Größtes Restrisiko ist die Reihenfolge in `pvAuto`: Ein Gold-Symbol, das TradingView als "forex" führt, bekäme 100000 statt 100 (vermutet). Beim Trailing-Intraday-Drawdown zählt nur das realisierte Tages-P&L, nicht der offene Gewinn. Lite hat bewusst kein Tagesbudget, keinen Drawdown und keine Konsistenz-Regel.

## Handrechnungen
| Fall | Rechnung | Ergebnis | Codezeile | Abweichung |
|---|---|---|---|---|
| EURUSD, 100.000 USD, 0,5 %, Stop 10 Pips (0,0010) | Risiko 500; pv = 100000 * fxRate 1; 500 / (0,0010 * 100000) | 5,00 Lot | Full:718, 733-735, 756-757; Lite:321-326 | keine (Kosten Standard 0) |
| XAUUSD, Stop 5 USD | pv = 100; 500 / (5 * 100) | 1,00 Lot | Full:733, 756; Lite:319, 326 | keine, sofern Typ nicht "forex" (R4-1) |
| NQ-Future, Stop 20 Punkte | pv = pointvalue 20; 500 / (20 * 20) = 1,25, abgerundet | 1 Kontrakt; Micro 500 / (20*20/10) = 12,5, also 12 Micro | Full:733, 756-757, 767; Lite:327 | keine |

## Befunde
| ID | Datei:Zeile | Schwere | Befund | Vorschlag (konkret) | Sicherheit |
|---|---|---|---|---|---|
| R4-1 | Full:733, Lite:319 | hoch | `pvAuto` prüft `isFxS` vor "XAU"/"XAG". Meldet ein Feed für Gold/Silber den Typ "forex", kommt 100000 statt 100 (Faktor 1000). Eine Warnung gibt es nur bei eingetragenem `pvOver`. | XAU/XAG-Prüfung vor `isFxS` stellen: `str.startswith(tkU,"XAU") ? 100 : str.startswith(tkU,"XAG") ? 5000 : isFxS ? 100000 : na`. | vermutet |
| R4-2 | Full:736, Lite:320 | mittel | `pvWarn` greift nur bei Eingabe `pvOver` und nur wenn `pvAuto` existiert. Index-CFDs und Krypto (`pvAuto` = na) sind ungeprüft; ein falscher Eintrag fällt nur über `qBig` (q > 50) auf. | Plausibilität: Hinweis, wenn q * close * Geldwert größer als etwa 20 * Konto ist. | sicher |
| R4-3 | Full:999 | mittel | Ist die Größe 0 (Tagesbudget leer, Mindestgröße nicht erreicht, Stop zu weit), zeigt das Signal-Label "Groesse unbekannt" (`q > 0 ? fmtQ(q) : "unbekannt"`). Die Größe ist aber bekannt und 0. Der Alarm (Zeile 1001) zeigt "0". | `sizeKnown ? (q > 0 ? fmtQ(q) : "0 - nicht handeln") : "unbekannt"`. | sicher |
| R4-4 | Lite:326-330 | niedrig | Futures-Stop über Risiko ergibt 0 Kontrakte (richtig, nicht aufrunden). In Lite steht "0 - Stop zu weit" nur in der Tabelle, nicht im Signal-Label. | Label-Text wie R4-3. | sicher |
| R4-5 | Full:710-711, Tooltip Full:140 | mittel | "Trailing intraday" soll laut Tooltip offenen Gewinn berücksichtigen. `balNow = balStart + pnlT` kennt nur realisiertes P&L, offener Gewinn echter Trades hat keine Eingabe. Die Grenze steigt zu spät, `ddRoomE` wird zu groß angezeigt. | Eingabe "Offener Gewinn echter Trades" in `balNow`/`peakEff` einrechnen, oder Tooltip auf "nur realisiert, `ddPeak` vom Prop-Dashboard nehmen" ändern. | sicher |
| R4-6 | Full:719-721 | mittel | `riskCapDD = ddRoomE / (kDD * maxLoss + 1)` ist laut Kommentar "Entwurf ohne Beleg". Bei Intraday-Trailing, CRV 2, maxLoss 2 wird auf Abstand/7 gedeckelt: konservativ, aber nicht hergeleitet. | Anzeige "je Trade max" (Zeile 1305) als "Richtwert" kennzeichnen. | sicher |
| R4-7 | Full:705-706 | niedrig | `ownRoom`/`propRoom` rechnen immer mit `acct` (Startkapital). Firmen messen das Tageslimit teils vom Tagesstart-Kontostand (`balSod`). Der Tooltip (Zeile 128) warnt, der Code kann nur Startkapital. | Eingabe "Bezug Tageslimit: Start/Tagesstart"; `propRoom` dann mit `balStart`. | sicher |
| R4-8 | Full:703 | niedrig | `pnlEff = min(pnlToday, 0)`: Gewinne vergrößern das Tagesbudget nicht. Konservativ und gewollt, kein Fehler. | Nichts ändern; in der Anleitung erwähnen. | sicher |
| R4-9 | Full:727 | mittel | Konsistenz "Gesamt": `heute <= c*bisher/(1-c)` ist richtig. Bei `totProf <= 0` ist `consCap` na (keine Sperre), obwohl bei Gesamtgewinn 0 jeder Gewinn ein 100-%-Tag wäre; der Tabellentext (Zeile 1307) erklärt das nur. Ein früherer bester Tag, der die Grenze schon verletzt, wird nicht erkannt (nur "heute" wird geprüft). | Eingabe "Bester Tag bisher" und Prüfung `bester <= c*(totProf+heute)`. | sicher |
| R4-10 | Full:728 | niedrig | `consHit` nutzt realisiertes P&L; offene Gewinne zählen nicht. Für Konsistenz zählt oft der geschlossene Tag, daher meist akzeptabel. | Hinweis in der Anleitung. | vermutet |
| R4-11 | Full:770-771 | niedrig | `costRFor` rechnet die Gebühr mit `pv` (Mini), die Micro-Größe nutzt `pv/microDiv` (Zeile 767). Kosten in R werden bei Micro-Anzeige zu klein gezeigt. | Bei Micro mit `pv/microDiv` rechnen oder Text auf Mini beziehen. | sicher |
| R4-12 | Full:1416, Lite:34, 371 | niedrig | Kosten: Spread wirkt auf Größe, R und (Lite) auf `exitR`. Full warnt bei 0 Kosten ("OHNE Kosten", Zeile 1416), Lite zeigt keinen solchen Hinweis; Lite hat auch keine Gebühr (`commLot`). | Lite: Hinweis "Spread 0 eingetragen" in der Tabelle. | sicher |
| R4-13 | Full:134-135, 738-739 | niedrig | Lot-Schritt/Mindestgröße sind nur für Futures automatisch (min. 1). Index-CFDs mit Schritt 0,1 oder 1 werden mit Standard 0,01 gerundet, bis der Nutzer sie setzt. | Tooltip: "Index-CFD: Schritt und Minimum beim Broker nachlesen". | sicher |
| R4-14 | Full:731-735, Lite:258, 318 | niedrig | Fehlt der Wechselkurs (`fxRate` na), wird `pv` na und die Größe fehlt mit "Geldwert fehlt", ohne den Grund zu nennen. Keine falsche Zahl. | Hinweis "Wechselkurs nicht verfügbar". | sicher |
| R4-15 | Lite:324-330, 384 | niedrig | Lite hat kein Tagesbudget, keinen Drawdown, keine Konsistenz, keine `minLot`/`maxQty`/`commLot`; Größe immer mit vollem Risiko, auch nach Verlusten. Bewusst vereinfacht (3 Signale, 2 Verluste). | Im Lite-Tabellenkopf "keine Prop-Limits" vermerken. | sicher |
| R4-16 | Full:1349-1352, Lite:588-590 | niedrig | `pvWarn` (Abweichung > 50 %) fängt den Chart-Befund (6069 Lots) ab. Bei absichtlich abweichender Broker-Kontraktgröße bleibt die Warnung dauerhaft rot. | Tooltip-Hinweis dazu. | sicher |

## Ideen (höchstens 5)
- Positionswert-Plausibilität: Hinweis, wenn q * Kurs * Geldwert ein Vielfaches des Kontos ist (Hebel-Schutz für Prop-Konten).
- Eingabe "Bester Tag bisher" für die Konsistenz-Regel, damit frühere Verstöße sichtbar werden.
- Offenen Gewinn echter Trades als Eingabe für Trailing-Intraday-Grenzen.
- Broker-Vorlagen (Lot-Schritt, Mindestgröße, Geldwert) im Dropdown.
- Größe 0 immer mit Grund anzeigen (Budget leer, Stop zu weit, Mindestgröße).
