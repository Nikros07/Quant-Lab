# R9: Ein Indikator, vier Zeiteinheiten (5m, 15m, 30m, 1h) in Pine Script v6

Stand: 2026-11-07. Zweck: Wie baut man den Intraday Guide (FULL und LITE) so, dass er auf 5m-, 15m-, 30m- und 1h-Charts dasselbe Verhalten hat? Themen: Volatilitäts-Skalierung, Opening Range bei langen Bars, Session-VWAP auf 1h, Signalhäufigkeit, TradingView-Limits.

## Quellenkennzeichnung

- **[DOKU-FETCH]** = Seite der offiziellen Pine-v6-Doku (tradingview.com/pine-script-docs) über das Abruf-Werkzeug gelesen. Das Werkzeug liefert eine **Zusammenfassung** des Seitentexts, nicht den Volltext. Zitierte Zahlen stammen aus dieser Zusammenfassung. Lange Seiten wurden nur teilweise gelesen (siehe Abschnitt 8).
- **[ABSTRACT]** = nur Zusammenfassung/Abstract einer Studie über eine Suchmaschine gesehen, Volltext nicht gelesen.
- **[EIGENE RECHNUNG]** = von mir mit Python aus Yahoo-Finance-Daten gerechnet (Skripte nur im Scratchpad, nicht ins Projekt übernommen). Kleine Stichprobe, siehe 2.3.
- **[NICHT VERIFIZIERT]** = nicht gefunden oder nicht geprüft.
- **[NICHT KOMPILIERT]** = Pine-Code von mir geschrieben, aber nicht im TradingView-Editor getestet. Ich habe hier keinen Zugriff auf TradingView. Jeder Snippet muss vor Einsatz im Editor kompiliert und auf mehreren Zeiteinheiten geprüft werden.

Evidenzstufen: **stark** = Primärquelle gelesen oder reproduzierbar gerechnet und plausibel; **schwach** = nur Abstract, kleine Stichprobe oder Einzelquelle; **keine** = nichts gefunden.

---

## 1. Kurzfazit

1. Die Wurzel-Zeit-Regel (Faktor √k) stimmt für die **mittlere Bar-Range** von ES, NQ und SPY zwischen 5m und 60m innerhalb weniger Prozent (eigene Rechnung, 48 bis 59 Handelstage). Eine reine Umrechnung der ATR zwischen den Zeiteinheiten ist damit für Indizes brauchbar.
2. Das eigentliche Problem ist nicht √k, sondern die **Tageszeit**: In der ersten Stunde ist die mittlere 5-Minuten-Bewegung bei ES und SPY rund 1,8-mal, bei NQ rund 2,2-mal so groß wie in der Stunde 14:00 bis 15:00 ET (eigene Rechnung). Eine ATR(14) auf 5m (70 Minuten Rückblick) schwankt deshalb über den Tag stark. Eine ATR(14) auf 1h (14 Stunden Rückblick, über zwei Handelstage) bleibt innerhalb eines Tages fast gleich. "Gleiche ATR-Vielfache" ergeben also auf 5m und 1h verschiedene Stopps, auch wenn √k stimmt.
3. Opening Range, VWAP und ATR sollten **immer aus einer festen Basis-Zeiteinheit (5m) kommen**, nicht aus den Chart-Bars. Das geht mit `request.security` oder `request.security_lower_tf` auf Charts ab 5m. Auf 1h-Bars weicht ein VWAP aus Chart-Bars im Mittel um 3 bis 6 Basispunkte vom 1-Minuten-VWAP ab (sehr kleine Stichprobe, 4 bis 6 Tage), ein VWAP aus 5m-Bars nur um 0,3 bis 0,7 Basispunkte.
4. Dieselbe Regel in Minuten erzeugt auf verschiedenen Zeiteinheiten **nicht dieselbe Signalzahl**: Ausbrüche aus einer 30-Minuten-OR pro Tag (nur Closes zählen) bei ES: 3,75 (5m), 2,12 (15m), 1,67 (30m), 1,19 (60m). Das ist kein Fehler, sondern eine Eigenschaft der Bar-Close-Logik. Es muss eine bewusste Entwurfsentscheidung sein (Abschnitt 5).
5. TradingView-Limits stehen in Abschnitt 6. Die für uns relevanten: 40 eindeutige `request.*`-Aufrufe (64 Ultimate), Intrabar-Limit 100K bis 200K je nach Plan, 500 Labels/Linien/Boxen höchstens, Historien-Puffer 5.000 Bars.

---

## 2. Volatilitäts-Skalierung zwischen Zeiteinheiten

### 2.1 Was die Literatur sagt (alles [ABSTRACT])

- **Intraday-Periodizität**: Andersen & Bollerslev (1997, Journal of Empirical Finance 4(2-3), S. 115-158) zeigen laut Abstract eine durchgängige Tagesperiodik der Volatilität bei Devisen und Aktien, die die Dynamik hochfrequenter Renditen stark beeinflusst. Quelle: https://scholars.duke.edu/publication/761297 (nur Abstract-Anfang gesehen). Das übliche Bild ist hohe Volatilität bei Eröffnung und Schluss, niedrige Mittagsvolatilität (U-Form). Diese Beschreibung der U-Form stammt aus einer Zusammenfassung der Suchmaschine zu derselben Arbeit, nicht aus dem Volltext.
- **Realisierte Volatilität und Periodik**: Dette, Golosnoy & Kellermann behaupten laut Abstract, dass das Ignorieren der Tagesperiodik Inferenz mit realisierten Maßen bei üblichen Abtastfrequenzen ungültig machen kann, und leiten Korrekturen her. Quelle: https://eldorado.tu-dortmund.de/items/f52a5ef4-501b-486e-b9a3-d3a6c28d2fbb/full (nur Abstract).
- **Wurzel-Zeit-Regel bei Sprüngen**: Danielsson & Zigrand (2006, Journal of Banking & Finance 30(10), S. 2701-2713) zeigen laut Abstract in einem Sprung-Diffusions-Modell, dass Skalieren eines Quantils mit √Zeit das Risiko tendenziell unterschätzt, umso mehr bei längerem Horizont, höherer Sprungintensität und höherem Konfidenzniveau. Quelle: https://researchonline.lse.ac.uk/id/eprint/16626 (nur Abstract). **Einschränkung**: Das betrifft Quantile (VaR) über Tage bis Jahre, nicht die mittlere Bar-Range zwischen 5m und 60m. Für unseren Fall ist es nur ein Hinweis, dass √k bei Sprüngen (Nachrichten, Daten) nicht für Extremwerte gilt.
- **Varianzquotient**: Lo & MacKinlay (1988, Review of Financial Studies 1(1), S. 41-66) vergleichen Varianzschätzer bei verschiedenen Abtastintervallen; unter einem Random Walk wächst die Varianz linear mit dem Intervall. Quelle: https://web.mit.edu/~alo/www/Papers/lo-mackinlay-88.html (nur Abstract/Zusammenfassung, Daten sind wöchentlich, nicht intraday).
- **Mikrostruktur-Rauschen**: Andersen, Bollerslev, Diebold & Labys zeigen laut Zusammenfassung, dass bei sehr hohen Abtastfrequenzen Verzerrungen durch Mikrostruktur entstehen und ein mittlerer Abtastabstand zu wählen ist. Quelle: https://economics.sas.upenn.edu/sites/default/files/filevault/working-papers/01-003.pdf (nur Suchauszug).

Ich habe **keine** Veröffentlichung gefunden, die explizit das Verhältnis der ATR von 5m zu 15m/30m/60m für ES, NQ oder FX misst. Die Suche nach "ES futures 5-minute vs 1-hour ratio" lieferte nur allgemeine Arbeiten zur Tagesperiodik. Die Zahlen unten sind daher meine eigene Rechnung.

### 2.2 Eigene Rechnung: ATR-Verhältnisse und Tagesprofil [EIGENE RECHNUNG]

**Daten**: Yahoo Finance über `yfinance` 1.3.0, 5-Minuten-Bars der letzten 60 Kalendertage (Abruf 2026-11-07, Daten bis 2026-11-06). ES=F und NQ=F: 2026-08-28 bis 2026-11-06, 48 volle Regulärzeit-Tage (09:30 bis 16:00 ET, je 78 Bars). SPY: 59 Tage. GC=F und EURUSD=X im Fenster 08:00 bis 17:00 ET (47 bzw. 58 Tage). Die größeren Zeiteinheiten habe ich **aus denselben 5m-Bars zusammengesetzt** (15m = 3 Bars, 30m = 6, 60m = 12, verankert am Sitzungsbeginn 09:30). Nur komplette größere Bars zählen, deshalb fehlt bei 60m die letzte halbe Stunde (15:30 bis 16:00). Das verzerrt das 60m-Verhältnis leicht nach unten, weil diese Halbstunde etwas volatiler ist als der Mittag.

**Maß**: "mittlere True Range / Close in Basispunkten" entspricht einer einfachen ATR (SMA der True Range), nicht der RMA-ATR von Pine, die anders glättet. Die Verhältnisse sollten ähnlich sein, sind aber nicht nachgerechnet.

| Markt | 5m (Bp) | 15m / 5m | 30m / 5m | 60m / 5m | √3 / √6 / √12 |
|---|---|---|---|---|---|
| ES (RTH) | 8,34 | 1,74 | 2,47 | 3,58 | 1,73 / 2,45 / 3,46 |
| NQ (RTH) | 12,56 | 1,75 | 2,48 | 3,57 | 1,73 / 2,45 / 3,46 |
| SPY (RTH) | 7,87 | 1,75 | 2,49 | 3,59 | 1,73 / 2,45 / 3,46 |
| GC (08-17 ET) | 12,26 | 1,76 | 2,53 | 3,69 | 1,73 / 2,45 / 3,46 |
| EURUSD (08-17 ET) | 2,20 | 1,98 | 2,97 | 4,42 | 1,73 / 2,45 / 3,46 |

Bootstrap über Handelstage (2000 Ziehungen, Bar-Range statt True Range), 95-%-Intervall für das Verhältnis: ES 60m/5m 3,59 [3,47 bis 3,72]; NQ 3,57 [3,43 bis 3,72]; SPY 3,60 [3,48 bis 3,71]. Das √12-Ziel von 3,46 liegt knapp am unteren Rand oder knapp außerhalb. Für 15m und 30m liegt √k im oder direkt am Intervall. **Lesart**: Die Range wächst von 5m bis 60m minimal schneller als √k (etwa +1 bis +4 %). Das ist für einen Stopp-Abstand vernachlässigbar.

**EURUSD weicht deutlich ab** (1,98 / 2,97 / 4,42). Ich halte das **nicht** für ein echtes Marktverhalten, sondern vermute Datenartefakte: Yahoo-FX-Bars haben wenige Ticks, viele flache 5m-Bars (mittlere Range nur 1,86 Bp, rund 2 Pips) und Quotierungs-Rauschen (Lag-1-Autokorrelation der 5m-Renditen -0,051). Das ist eine Vermutung, nicht geprüft. Für FX brauche ich saubere Daten (z. B. Brokerdaten), bevor ich irgendeinen Faktor festlege.

**Autokorrelation und Varianzquotient** (Renditen innerhalb des Tages, ohne Übernachtlücke): Lag-1-Autokorrelation der 5m-Renditen ES -0,003, NQ -0,002, SPY -0,020, GC -0,045, EURUSD -0,051. Varianzquotient Var(k-Bar-Rendite) / (k × Var(5m-Rendite)): ES 0,95 / 0,96 / 0,96 (15m/30m/60m), NQ 0,89 / 0,89 / 0,85, SPY 0,91 / 0,93 / 0,88, GC 0,995 / 0,98 / 0,84, EURUSD 1,00 / 1,03 / 0,79. Werte unter 1 deuten auf leichtes Zurückschwingen zwischen den Zeiteinheiten hin; für Indizes sind es 4 bis 15 % weniger Varianz als linear. Das ist die Seite der Rendite-Varianz, nicht der Range, und geht in die andere Richtung als das Range-Verhältnis. Beides liegt innerhalb weniger Prozent der √k-Regel. Ich habe die Varianzquotienten **nicht** auf Signifikanz getestet.

**Tagesprofil (U-Form)**, mittlere absolute 5m-Rendite in Bp je Halbstunde (ET):

| Halbstunde | ES | NQ | SPY |
|---|---|---|---|
| 09:30 | 6,12 | 11,04 | 6,03 |
| 10:00 | 5,49 | 8,92 | 5,29 |
| 11:30 | 4,42 | 6,39 | 3,96 |
| 13:30 | 3,24 | 4,62 | 3,00 |
| 14:00 | 3,06 | 4,24 | 3,05 |
| 14:30 | 3,45 | 4,82 | 3,30 |
| 15:30 | 3,81 | 5,42 | 3,80 |

Erste Stunde (09:30 und 10:00) gegen 14:00 bis 15:00 (Mittel aus 14:00 und 14:30), aus der Tabelle gerechnet: ES 5,8 / 3,25 = rund 1,8; NQ 9,98 / 4,53 = rund 2,2; SPY 5,66 / 3,18 = rund 1,8. Ein Anstieg zum Schluss ist sichtbar (15:30 über dem Nachmittagsminimum), aber schwächer als die Eröffnung. Bei GC liegt das Maximum um 08:30 ET (10,8 Bp), vermutlich wegen US-Datenveröffentlichungen (Vermutung, nicht geprüft), bei EURUSD ebenfalls um 08:30 (2,58 Bp gegen 0,81 Bp um 16:30).

### 2.3 Grenzen dieser Rechnung

- Nur etwa 48 bis 59 Handelstage (Spätsommer bis Herbst 2026), ein einziges Marktumfeld. Yahoo erlaubt für 5m nur 60 Tage.
- Yahoo-Futures sind eine fortlaufende Reihe (ES=F, NQ=F); Rollsprünge habe ich nicht geprüft. Ich habe innerhalb eines Tages gerechnet, deshalb sollten Rolls wenig stören.
- Die Bars sind aus 5m zusammengesetzt. Auf TradingView verwenden Futures-Charts andere Bar-Anker (1h-Bars beginnen bei Futures typischerweise zur vollen Stunde, bei US-Aktien um 09:30). Das ist [NICHT VERIFIZIERT] und wichtig für Abschnitt 3.
- Bei einem Stresstag mit großem Sprung kann das Verhältnis anders sein.

### 2.4 Konsequenz: wie bekommt man einen zeitrahmenunabhängigen Stopp?

Drei Wege, bewertet:

| Weg | Idee | Vorteil | Nachteil |
|---|---|---|---|
| A: Chart-ATR | `ta.atr(n)` auf der Chart-Zeiteinheit | einfach, kein `request` | 5m-ATR(14) = 70 Min Rückblick, 1h-ATR(14) = 14 Stunden; verschiedene Stopp-Abstände auf verschiedenen Charts |
| B: Skalierung | ATR mit Rückblick in **Minuten**, dann mal √(5 / Chart-Minuten) | kein `request`, keine Intrabar-Grenze | gilt nur als Näherung (Abweichung laut 2.2 bei Indizes bis etwa 4 %), ignoriert die U-Form |
| C: Feste Basis | `request.security(..., "5", ta.atr(n))` | identischer Wert auf allen Charts ab 5m | zählt als `request`-Aufruf, ab Chart-Zeiteinheit unter 5m nicht sinnvoll, auf 1h-Charts begrenzt die Historie (Abschnitt 6) |

**Empfehlung**: LITE nimmt Weg B (billig, robust). FULL nimmt Weg C und rechnet zusätzlich einen tageszeit-bereinigten Wert (siehe R5: durchschnittliche Bewegung zur selben Uhrzeit an den letzten Tagen), weil die U-Form der größere Fehler ist als √k. Die Rückblicklänge ist in **Minuten** festzulegen (z. B. 390 Minuten = eine Sitzung); der konkrete Wert ist eine Entwurfswahl, kein Ergebnis, und muss im Backtest geprüft werden.

**Snippet 1: Zeit in Minuten statt Bars, ATR-Umrechnung** [NICHT KOMPILIERT]

```pine
//@version=6
indicator("R9 Zeit-Helfer", overlay = true)

int   tfSec = timeframe.in_seconds()
float tfMin = tfSec / 60.0

// Minuten -> Anzahl Chart-Bars (mindestens 1)
f_bars(float minutes) => math.max(1, math.round(minutes / tfMin))

atrMinInput = input.float(390.0, "ATR-Rückblick (Minuten)", minval = 5.0)

// Weg B: Chart-ATR mit Rückblick in Minuten, auf 5-Minuten-Einheit umgerechnet
float atrChart = ta.atr(f_bars(atrMinInput))
float atr5eq   = atrChart * math.sqrt(5.0 / tfMin)

// Weg C: feste 5m-Basis, zum Bar-Beginn bekannter Wert (Muster aus der Repainting-Doku)
baseTf = tfSec >= 300 ? "5" : timeframe.period
int   atrLenBase = math.max(1, math.round(atrMinInput / 5.0))   // Länge in Bars der 5m-Basis
float atr5base = request.security(syminfo.tickerid, baseTf, ta.atr(atrLenBase)[1], lookahead = barmerge.lookahead_on)

plot(atr5eq, "ATR (Weg B)", color = color.orange)
plot(atr5base, "ATR (Weg C)", color = color.teal)
```

Hinweis zu Weg C: Die Länge im `request.security`-Aufruf wird in der **Basis**-Einheit gerechnet (5 Minuten je Bar), deshalb `atrLenBase`. Ob `ta.atr` mit einer Länge, die aus einem `input.float` berechnet wird, im Request-Kontext ohne Fehler läuft, ist [NICHT VERIFIZIERT]; im Zweifel `input.int` in Bars der Basis-Einheit verwenden. Das `[1]` plus `lookahead_on` ist das Muster, das die Repainting-Seite der Doku empfiehlt (Abschnitt 4 unten). Dass es sich bei einer **niedrigeren** Basis-Einheit (5m auf 1h-Chart) wie erwartet verhält (Wert der letzten abgeschlossenen 5m-Bar vor dem Chart-Bar-Beginn), folgere ich aus dem Doku-Satz, dass `lookahead_on` bei Anfragen auf niedrigere Einheiten die **erste** Intrabar liefert; getestet habe ich es nicht.

---

## 3. Opening Range / Initial Balance, wenn der Chart-Bar länger ist als das Fenster

### 3.1 Das Problem

Eine 30-Minuten-OR passt genau in einen 30m-Bar, aber in einen 1h-Bar nur zur Hälfte. Was die Doku über den Rahmen sagt [DOKU-FETCH]:

- `request.security()` auf niedrigerer Einheit liefert "nur eine einzelne Intrabar" je Chart-Bar (mit `lookahead_on` die erste, sonst die letzte). Für niedrigere Einheiten empfiehlt die Doku `request.security_lower_tf()`, das ein **Array** mit allen Intrabars des Chart-Bars liefert. Quelle: https://www.tradingview.com/pine-script-docs/concepts/other-timeframes-and-data/
- `request.security_lower_tf()` fragt nur Einheiten ab, die **kleiner oder gleich** der Chart-Einheit sind; bei einer größeren gibt es je nach `ignore_invalid_timeframe` einen Laufzeitfehler oder `na`. Standardwert von `ignore_invalid_timeframe` ist `false`, dann bricht das Skript mit Fehler ab. Quelle: gleiche Seite.
- Die Anzahl Intrabars je Chart-Bar kann schwanken (Arrays können leer sein); `array.size()` prüfen. Quelle: gleiche Seite.
- Limit: Skripte können bis zu 200.000 Intrabars aus einem Kontext niedrigerer Einheit holen; die Limits-Seite nennt je Plan 100K (Basic, Essential, Plus, Premium), 125K (Expert), 200K (Ultimate). Quelle: https://www.tradingview.com/pine-script-docs/writing/limitations/
- `request.security_lower_tf()` ist laut Doku "nicht immun gegen Repainting"; als Gegenmaßnahme wird `array.first()` genannt. Quelle: erste Seite oben.

### 3.2 Zwei Wege

**Weg A (empfohlen): zustandsbehaftete Funktion in der Basis-Einheit (5m), per `request.security_lower_tf` als Tupel von Arrays.** Die Funktion läuft Bar für Bar auf 5m-Bars und merkt sich OR-Hoch/Tief (Zustand im 5m-Kontext), VWAP und Ausbruchsereignisse. Der Chart-Bar bekommt am Ende alle Intrabar-Werte als Arrays; Ausbruchsereignisse innerhalb des Chart-Bars gehen so nicht verloren (wichtig auf 1h). Die Doku zeigt Tupel von Intrabar-Daten (Beispiel "Tuples of intrabar data" mit `[open, high, low, close]`), ein Tupel aus einer selbst geschriebenen Funktion mit `bool`-Anteilen habe ich **nicht** in der Doku gefunden.

**Weg B: `request.security()` mit derselben Funktion, jeweils nur der letzte Wert.** Gut für Pegel (OR-Hoch/Tief gelten nach Ende der OR den ganzen Tag), schlecht für Ereignisse (Ereignisse innerhalb des Chart-Bars werden verschluckt). Spart die Array-Behandlung.

**Snippet 2: OR, VWAP, Ausbruch im 5m-Takt, überall dieselben Werte** [NICHT KOMPILIERT]

```pine
//@version=6
indicator("R9 Basis-Takt-Demo", overlay = true)

orMin  = input.int(30, "Opening Range (Minuten)", minval = 5, step = 5)
sessIn = input.session("0930-1600", "Session (Börsenzeit)")
tzIn   = input.string("America/New_York", "Zeitzone der Session")

baseTf = timeframe.in_seconds() >= 300 ? "5" : timeframe.period

// Läuft im Basis-Takt (5m). Rückgabe: OR-Hoch, OR-Tief, OR fertig?, VWAP, Ausbruchsereignis (+1 / -1 / 0)
f_base(int orMinutes, string sess, string tz) =>
    int  tS   = time(timeframe.period, sess, tz)
    bool inS  = not na(tS)
    bool newS = inS and not inS[1]
    var int   t0 = na
    var float hi = na
    var float lo = na
    var float pv = 0.0
    var float vv = 0.0
    if newS
        t0 := time
        hi := high
        lo := low
        pv := 0.0
        vv := 0.0
    else if inS and time < t0 + orMinutes * 60000
        hi := math.max(hi, high)
        lo := math.min(lo, low)
    if inS
        pv += hlc3 * volume
        vv += volume
    bool  orDone = inS and time >= t0 + orMinutes * 60000
    float vwap   = inS and vv > 0 ? pv / vv : na
    int   st     = orDone ? (close > hi ? 1 : close < lo ? -1 : 0) : 0
    float ev     = st != 0 and st != nz(st[1]) ? float(st) : 0.0
    [hi, lo, orDone, vwap, ev]

[hiA, loA, doneA, vwA, evA] = request.security_lower_tf(syminfo.tickerid, baseTf, f_base(orMin, sessIn, tzIn))

float orH = na
float orL = na
float vw  = na
bool  done = false
bool  longEv = false
bool  shortEv = false
if array.size(hiA) > 0
    orH     := array.last(hiA)
    orL     := array.last(loA)
    vw      := array.last(vwA)
    done    := array.last(doneA)
    longEv  := array.max(evA) > 0
    shortEv := array.min(evA) < 0

plot(done ? orH : na, "OR-Hoch", color = color.green, style = plot.style_linebr)
plot(done ? orL : na, "OR-Tief", color = color.red, style = plot.style_linebr)
plot(vw, "VWAP (5m-Basis)", color = color.orange, style = plot.style_linebr)
plotshape(longEv, "Ausbruch oben", shape.triangleup, location.belowbar, color.green)
plotshape(shortEv, "Ausbruch unten", shape.triangledown, location.abovebar, color.red)
```

Eigenschaften und Grenzen (alles [NICHT KOMPILIERT], logisch hergeleitet):

- Die Bar-Zeit `time` ist in Pine die **Öffnungszeit** der Bar (Doku Sessions-Seite: `time()` liefert die Öffnungszeit; [DOKU-FETCH]). Eine 5m-Bar zählt zur OR, wenn ihre Öffnung vor `Start + OR-Minuten` liegt. Das passt nur, wenn die OR ein Vielfaches der Basis-Einheit ist (30 = 6 × 5).
- `time(timeframe.period, sess, tz)` wird **im Kontext der Basis-Einheit** ausgewertet, weil die Funktion dort läuft. Das setzt voraus, dass `timeframe.period` im Request-Kontext die angeforderte Einheit ist; das ist [NICHT VERIFIZIERT].
- Session-Strings: Die Doku-Seite zeigt Formate wie "0930-1700:146" (Beginn-Ende, Wochentage optional); `time()` gibt `na` außerhalb der Session. Börsenzeit ist Standard, wenn keine Zeitzone angegeben ist; das Chart kann eine andere Zeitzone anzeigen. Quelle: https://www.tradingview.com/pine-script-docs/concepts/sessions/ [DOKU-FETCH]. Für DAX oder FX andere Sessions und Zeitzonen eintragen (z. B. "0900-1730" mit "Europe/Berlin"); die Ränder habe ich für diese Märkte **nicht** geprüft.
- Wenn die Session lückenlos über Mitternacht läuft (FX, Futures global), muss `newS` anders definiert werden (eigenes Start-Fenster statt Sessionwechsel).
- Nach Ende der OR hält `hi`/`lo` den Wert; in Echtzeit kann die OR innerhalb der ersten Minuten noch wachsen. Deshalb wird nur gezeichnet und gehandelt, wenn `done` wahr ist.
- Die Ereignisse sind **Bar-Close-Ereignisse der 5m-Basis**. Auf 1h meldet `array.max(evA) > 0`, dass es **irgendwo in dieser Stunde** ein solches Ereignis gab. Das Signal erscheint aber erst am **Ende** des 1h-Bars, mit bis zu 55 Minuten Verzögerung gegenüber dem 5m-Chart. Ob man in Echtzeit auf 1h früher alarmieren kann (der Chart-Bar wird bei jedem Tick neu gerechnet), habe ich nicht geprüft.
- Historie: Auf einem 1h-Chart mit 5m-Basis kostet jeder 1h-Bar etwa 12 Intrabars (US-Aktien-Sitzung: rund 7 Bars/Tag, Futures nahezu rund um die Uhr). Mit dem 100K-Limit sind das 8.333 Stunden-Bars [EIGENE RECHNUNG: 100.000 / 12], also bei ES mit 23 Handelsstunden/Tag grob 360 Tage. Bei einer 1-Minuten-Basis nur 1.666 Stunden-Bars. Ältere Bars liefern dann `na` bzw. leere Arrays; der Code muss das aushalten (`array.size(...) > 0` ist drin).

### 3.3 Wenn nur Pegel gebraucht werden: Variante B (kürzer)

Wenn nur die OR-Linien gebraucht werden und Ereignisse auf der Chart-Einheit entstehen sollen, reicht `[hi, lo, done] = request.security(syminfo.tickerid, baseTf, f_base(...))` ohne Arrays. Dann gilt auf der 1h-Einheit der Wert der **letzten** 5m-Bar im Chart-Bar (historisch bestätigt). Vorsicht: Mit `barmerge.lookahead_on` ohne `[1]`-Versatz würden historische Bars Daten aus der Zukunft sehen; die Doku nennt das "dangerously misleading" und verbietet es in Veröffentlichungen (Repainting-Seite, [DOKU-FETCH]).

### 3.4 Feste niedrigere Einheit als Notlösung

Wo Arrays und Zustandsfunktionen Probleme machen, kann man auf dem Chart (ab 5m) nur die OR-Bars in `request.security(..., "5", ...)` per `ta.highest`/`ta.lowest` über genau `orMin/5` Bars holen, sobald die Zeit `Start + orMin` erreicht ist. Diese Variante habe ich nicht ausgeschrieben, weil Weg A klarer ist.

---

## 4. Session-VWAP auf 1h-Bars

### 4.1 Messung: VWAP aus gröberen Bars gegen 1-Minuten-VWAP [EIGENE RECHNUNG]

Methode: Aus 1-Minuten-Bars (Yahoo, letzte 7 Tage) den kumulativen VWAP mit typischem Preis (High+Low+Close)/3 je Minute berechnet (Referenz). Dann dieselben Minuten zu 5m-, 15m-, 30m- und 60m-Bars gebündelt (Volumen summiert, typischer Preis aus Bar-High/Low/Close) und den kumulativen VWAP **am Bar-Ende** gegen den Referenz-VWAP in derselben Minute verglichen. Abweichung in Basispunkten.

| Markt (volle 1m-Tage) | Bars | mittlere abs. Abw. (Bp) | mittleres Tages-Maximum (Bp) | größtes Maximum (Bp) |
|---|---|---|---|---|
| ES (4 Tage) | 5m | 0,29 | 1,46 | 2,40 |
| | 15m | 2,32 | 8,55 | 16,88 |
| | 30m | 1,85 | 5,07 | 10,27 |
| | 60m | 3,06 | 7,39 | 16,15 |
| NQ (4 Tage) | 5m | 0,46 | 5,27 | 8,06 |
| | 15m | 3,56 | 14,75 | 35,28 |
| | 30m | 1,99 | 6,28 | 9,22 |
| | 60m | 4,80 | 12,21 | 24,80 |
| SPY (6 Tage) | 5m | 0,74 | 3,06 | 4,88 |
| | 15m | 3,62 | 9,28 | 22,80 |
| | 30m | 4,18 | 8,61 | 22,82 |
| | 60m | 6,42 | 13,14 | 31,99 |

**Lesart**: Aus 5m-Bars ist der VWAP praktisch gleich dem 1m-VWAP (unter 1 Bp im Mittel). Ab 15m ist die Abweichung mehrere Basispunkte; die mittlere 5m-Range von ES liegt bei 8,3 Bp (Abschnitt 2.2), ein 60m-VWAP kann also im Mittel um etwa ein Drittel bis die Hälfte einer 5m-Range danebenliegen, an einzelnen Tagen mehr als eine ganze 5m-Range. **Die Stichprobe ist sehr klein (4 bis 6 Tage)**; die Rangfolge 15m > 30m bei ES/NQ ist vermutlich Zufall. Aussage nur: gröbere Bars machen den VWAP messbar ungenauer, 5m reicht praktisch. Das Volumen stammt von Yahoo; bei SPY ist es Börsenvolumen eines Handelsplatzes-Mixes, bei ES ein Kontraktvolumen. Ob die Ergebnisse auf TradingView-Daten gleich sind, ist [NICHT VERIFIZIERT].

### 4.2 Folge für Pine

- VWAP **im 5m-Kontext rechnen** und per `request.security_lower_tf` (Snippet 2) oder `request.security` auf den Chart holen. Der kumulierte VWAP am **Ende des Chart-Bars** (letztes Array-Element) ist der Wert, den die Messung oben beschreibt.
- Die eigene Funktion in Snippet 2 setzt den VWAP am Sitzungsbeginn zurück. Die eingebaute `ta.vwap(src, anchor, stdev_mult)` hat laut den Doku-Release-Notes die Parameter `anchor` (Bedingung für Neustart) und `stdev_mult` (Standardabweichungsbänder, dann Tupel `[vwap, upper, lower]`); Quelle: https://www.tradingview.com/pine-script-docs/release-notes/ (nur über Suchmaschine bestätigt, Signatur und Standardwert von `anchor` **nicht** gelesen, [NICHT VERIFIZIERT]). Ich habe die Eigenlösung gewählt, weil sie ohne diese Annahme auskommt. Ein Vergleich Eigenlösung gegen `ta.vwap` auf demselben Chart fehlt noch.
- Bei FX und CFDs ohne echtes Volumen ist ein volumengewichteter VWAP nur ein Tick-Volumen-VWAP. Nicht geprüft, wie TradingView-Tickvolumen sich zu Brokervolumen verhält.

---

## 5. Signalhäufigkeit je Zeiteinheit und "Regeln in Minuten"

### 5.1 Messung: Ausbrüche aus der 30-Minuten-OR [EIGENE RECHNUNG]

Definition: OR = Hoch/Tief der ersten 30 Minuten (6 × 5m-Bars, 09:30 bis 10:00). Ein "Ereignis" ist ein Wechsel auf "Bar-Close außerhalb der OR" nach 10:00, gezählt auf Bars der jeweiligen Zeiteinheit (aus 5m zusammengesetzt, am Sitzungsbeginn verankert). Das ist **kein Handelssystem** und sagt nichts über Gewinn.

| Markt | Zeiteinheit | Ereignisse/Tag | Tage mit ≥ 1 Ereignis | erste Richtung = Richtung auf 5m |
|---|---|---|---|---|
| ES (48 Tage) | 5m | 3,75 | 98 % | 100 % |
| | 15m | 2,12 | 96 % | 92 % |
| | 30m | 1,67 | 96 % | 90 % |
| | 60m | 1,19 | 92 % | 83 % |
| NQ (48 Tage) | 5m | 2,85 | 96 % | 100 % |
| | 15m | 1,71 | 92 % | 90 % |
| | 30m | 1,31 | 90 % | 85 % |
| | 60m | 1,02 | 83 % | 79 % |
| SPY (59 Tage) | 5m | 3,71 | 98 % | 100 % |
| | 15m | 2,19 | 97 % | 95 % |
| | 30m | 1,69 | 95 % | 90 % |
| | 60m | 1,17 | 92 % | 85 % |

**Lesart**: Auf 5m gibt es rund dreimal so viele Ereignisse wie auf 60m. Auf 60m wird die erste Ausbruchsrichtung des Tages in 79 bis 85 % der Tage gleich wie auf 5m erkannt (ES/NQ/SPY), aber später. Mit mehr Ereignissen pro Tag kommen mehr Fehlausbrüche; wie viele davon profitabel sind, ist **nicht** gemessen. R6 und der Kontext zu ORB (Nettoergebnis rund null in unabhängiger Replikation) sprechen dagegen, dass mehr Ereignisse mehr Ertrag bedeuten.

### 5.2 Entwurfsregeln für "dieselben Regeln auf allen Zeiteinheiten"

1. **Alle Zeitparameter in Minuten** (OR-Länge, ATR-Rückblick, Abkühlzeit, Haltedauer, Swing-Länge), im Code mit `f_bars()` in Bars umrechnen (Snippet 1). Bars auf Chart-Einheit sind kleiner als 1 nie erlaubt (`math.max(1, ...)`).
2. **Pegel und Maße aus der Basis-Einheit** (5m): OR, VWAP, ATR, Vortags-Hoch/Tief. Dann sind die Linien auf allen Charts identisch.
3. **Auslöser auf der Chart-Einheit**: Ein Signal entsteht am Close eines Chart-Bars. Das ist ehrlich und für Nick nachvollziehbar. Wer 5m-Timing will, nimmt den 5m-Chart. Ein "Ereignis irgendwo im Chart-Bar" (Snippet 2) ist die Alternative, hat aber die Verzögerung aus Abschnitt 3.2.
4. **Abkühlzeit in Minuten** statt Bars (Snippet 3), damit ein 5m-Chart nicht dreimal so oft feuert wie ein 15m-Chart.
5. **Tageslimit** der Signale (z. B. höchstens N pro Sitzung), N als Eingabe; Wert aus Backtest, nicht aus dieser Arbeit.
6. **Signal nur auf bestätigten Bars** (`barstate.isconfirmed`); die Doku sagt, das helfe gegen Repainting, funktioniere aber **nicht innerhalb von `request.security`** (Bar-States-Seite, [DOKU-FETCH]). Innerhalb des Basis-Kontexts gilt stattdessen: nur Werte mit `[1]`-Versatz oder fertige Ereignisse verwenden.

**Snippet 3: Abkühlzeit in Minuten** [NICHT KOMPILIERT]

```pine
cooldownMin = input.int(30, "Abkühlzeit (Minuten)", minval = 5)
int cdBars = f_bars(cooldownMin)       // f_bars aus Snippet 1
var int lastSigBar = na
bool canFire = na(lastSigBar) or bar_index - lastSigBar >= cdBars
bool sigLong = longEv and canFire and barstate.isconfirmed   // longEv aus Snippet 2
if sigLong
    lastSigBar := bar_index
```

**Snippet 4: Vortagswerte, eine Anfrage** [NICHT KOMPILIERT]

```pine
[pdH, pdL, pdC] = request.security(syminfo.tickerid, "D", [high[1], low[1], close[1]], lookahead = barmerge.lookahead_on)
```

Das ist das Muster "Ausdruck um mindestens eine Bar versetzen plus `lookahead_on`" aus der Repainting-Seite (https://www.tradingview.com/pine-script-docs/concepts/repainting/, [DOKU-FETCH]).

### 5.3 Anzahl Bars je Tag (reine Rechnung, keine Messung)

Reguläre US-Sitzung (6,5 Stunden): 78 Bars (5m), 26 (15m), 13 (30m), 7 (1h; 6 volle plus eine halbe, wenn der Anker bei 09:30 liegt). Futures-Sitzungen rund um die Uhr haben entsprechend mehr. Daraus folgt: Ein ATR-Rückblick von 14 Bars deckt 70 Minuten (5m), 3,5 Stunden (15m), 7 Stunden (30m) oder 14 Stunden (1h) ab.

---

## 6. TradingView-Limits, die uns betreffen

Alle Zahlen aus der Limits-Seite https://www.tradingview.com/pine-script-docs/writing/limitations/ [DOKU-FETCH], sofern nicht anders gesagt:

| Limit | Wert laut Doku | Folge |
|---|---|---|
| Eindeutige `request.*()`-Aufrufe | 40; 64 mit Ultimate-Plan. Identische Aufrufe mit gleichen Argumenten verwenden Daten wieder und zählen meist nicht doppelt. Aufrufe in Bibliotheken zählen mit. | FULL: ein Tupel-Aufruf Basis-5m, ein Tagesaufruf, optional ein Höher-Zeitrahmen-Aufruf: 3 bis 4 von 40. |
| Tupel-Elemente über alle `request.*` | 127 | Reicht; nur bei sehr vielen Werten UDT nutzen. |
| Intrabars (niedrigere Einheit) | letzte bis zu 200.000; Basic/Essential/Plus/Premium 100K, Expert 125K, Ultimate 200K | siehe Rechnung unten |
| Historien-Puffer (`[]`) | 5.000 Bars (OHLC und `time` 10.000); Überschreiten = Laufzeitfehler | Rückblicke in Minuten klein halten, vor allem auf 5m. |
| Mindestanzahl Chart-Bars (wenn Historie vorhanden) | 40.000 Ultimate, 25.000 Expert, 20.000 Premium, 10.000 Essential/Plus, 5.000 sonst | 5.000 Bars 5m = rund 64 reguläre US-Tage (78/Tag) bzw. 18 Tage bei 23-Stunden-Futures [EIGENE RECHNUNG]. |
| Zeichnungen | 50 Linien/Boxen/Labels Standard; mit `max_*_count` bis 500 (Polylines 100). Labels mit `na` zählen mit. | OR/VWAP als `plot` mit `linebr`, nicht als Zeichnung je Tag; nur wenige Labels, alte löschen. |
| Plots | 64 | reicht. |
| Schleifen | 500 ms je Schleife auf einer Bar | Array-Schleifen über ≤ 12 Intrabars unkritisch. |
| Gesamt-Ausführungszeit | je Kontotyp, **Zahl steht nicht auf der abgerufenen Seite** | [NICHT VERIFIZIERT], Zahlen 20 s / 40 s aus meinem Gedächtnis nicht übernehmen. |
| Kompilierte Größe | 100.256 Tokens | FULL klein halten. |
| Variablen je Scope | 1.000 | kein Problem. |
| Sammlungen | 100.000 Elemente | kein Problem. |

**Intrabar-Rechnung** [EIGENE RECHNUNG]: Anzahl nutzbarer Chart-Bars = Plan-Limit / (Chart-Minuten / Basis-Minuten). Mit 5m-Basis: 1h-Chart 8.333 Bars (100K), 30m-Chart 16.666, 15m-Chart 33.333, 5m-Chart (Basis = Chart) kein zusätzlicher Verbrauch erwartet (Annahme, nicht geprüft). Mit 1m-Basis nur 1.666 / 3.333 / 6.666 Bars. Daher **5m statt 1m als Basis**: weniger Verbrauch, VWAP praktisch gleich (Abschnitt 4).

**`max_bars_back`**: Die Execution-Model-Seite beschreibt nur die automatische Puffergröße ("Each resulting buffer contains only the amount of past data required"); eine Aussage zu `max_bars_back` selbst stand in dem gelesenen Teil nicht (Seite nur zu etwa 80 % gelesen). Praxis: Rückblick über `time`-basierte Fenster mit `ta.highest`-Längen aus `f_bars` kann den Puffer dynamisch groß machen; im Editor auf "Pine Script could not determine the referencing length" achten [NICHT VERIFIZIERT].

**Zeiteinheiten-Format**: Es gibt kein "1H"; eine Stunde ist "60". Minuten 1 bis 1440, Sekunden nur 1/5/10/15/30/45, `timeframe.in_seconds()` liefert Sekunden (Timeframes-Seite, https://www.tradingview.com/pine-script-docs/concepts/timeframes/, [DOKU-FETCH]). Sekunden-Basis ist nicht nötig. Ob Sekunden-Daten oder 1-Minuten-Daten je Plan verfügbar sind, ist [NICHT VERIFIZIERT] (die Support-Seite dazu enthielt keine Angabe).

**Repainting-Regeln** (Repainting-Seite, [DOKU-FETCH]): Historisch liefert `request.security` nur bestätigte Werte, in Echtzeit unbestätigte, die beim Neuladen neu gerechnet werden. `lookahead_on` ohne Versatz = Zukunftsleck. Empfohlenes Muster: Ausdruck um mindestens eine Bar versetzen plus `lookahead_on`. Die Doku nennt `lookahead_off` nicht als Weg zu nicht-repaintenden Höher-Zeitrahmen-Daten. Für `request.security_lower_tf` sagt die Doku "nicht immun", mit `array.first()` als Gegenmittel; ob der Chart-Bar-Wert des **letzten** Elements in Echtzeit springt und im Verlauf korrigiert wird, ist erwartbar, aber nicht geprüft.

---

## 7. Konkrete Entwurfsregeln

**Für beide Versionen**

1. Mindest-Chart-Einheit 5m, höchste 1h. Unter 5m: Warnhinweis oder `baseTf = timeframe.period`. Über 1h: nicht unterstützt.
2. Jede Zeitangabe als `input.int` in **Minuten**; Umrechnung nur über `f_bars()`.
3. OR, VWAP, ATR und Vortagspegel kommen aus der festen 5m-Basis (oder Tages-Anfrage mit `[1]` + `lookahead_on`), nie aus den Chart-Bars.
4. Die Auslöser prüfen auf bestätigten Chart-Bars; pro Signal Abkühlzeit in Minuten und Tageslimit.
5. Eine einzige Tupel-Anfrage für alle Basis-Werte statt vieler Einzelaufrufe (Limit 40).
6. Alle Pegel als `plot(..., style = plot.style_linebr)` statt als Zeichnungen je Tag.
7. Vor Veröffentlichung auf 5m, 15m, 30m, 1h vergleichen: gleiche OR-Linien, gleicher VWAP, gleiche ATR (innerhalb der Rundung), Signalzahl wie in 5.1 erwartet.

**FULL**

- Basis-5m-Tupel (ATR, tageszeit-bereinigte erwartete Bewegung nach R5, OR, VWAP, Ereignisse), Vortagspegel, optional ein Höher-Zeitrahmen-Bias.
- Stopp-Abstand in Vielfachen der 5m-Basis-ATR (Weg C) mit Minuten-Rückblick, zusätzlich Anzeige der tageszeit-bereinigten Bewegung, damit die U-Form sichtbar bleibt.
- Anzeige: Signalzahl der Basis (5m-Takt) und der Chart-Einheit nebeneinander, damit Nick den Unterschied sieht.

**LITE**

- Weg B: Chart-ATR mit Minuten-Rückblick, auf 5m-Einheit umgerechnet; VWAP und OR trotzdem per Basis-Aufruf (nur 1 Aufruf), weil das die größten Abweichungen verhindert.
- Nur Auslöser auf Chart-Close, max. N Signale pro Tag, Abkühlzeit.
- Keine Zeichnungen je Tag, keine Labels-Flut.

---

## 8. Was nicht verifiziert wurde

1. Kein Pine-Code wurde im TradingView-Editor kompiliert oder auf mehreren Zeiteinheiten getestet. Insbesondere offen: Funktion mit `var`-Zustand und `bool`-Tupel in `request.security_lower_tf`; `timeframe.period` im Request-Kontext; `input.float`-Länge bei `ta.atr` im Request-Kontext; Verhalten von `[1]` + `lookahead_on` bei niedrigerer Basis-Einheit.
2. Doku-Zusammenfassungen: Das Abruf-Werkzeug fasst zusammen. Von der Seite "Other timeframes and data" (rund 290.000 Zeichen) wurden die Zeichen 0 bis 200.000 in zwei Abrufen zusammengefasst; der Abschnitt `request.security_lower_tf()` lag im Bereich 100.000 bis 200.000. Der Bereich ab 200.000 (rund 90.000 Zeichen) ergab keine inhaltliche Aussage zu unserem Thema und wurde nicht weiter geprüft. Execution-Model-Seite: nur Zeichen 0 bis 100.000 von 124.583. Alle Zitate sind sinngemäß aus Zusammenfassungen übernommen, nicht wörtlich vom Original geprüft.
3. Gesamt-Ausführungszeit-Limit (Sekunden je Plan) und `max_bars_back`-Verhalten: nicht auf den gelesenen Seiten gefunden.
4. Signatur und Standardwert von `anchor` bei `ta.vwap`; Vergleich Eigen-VWAP gegen `ta.vwap`.
5. Welche niedrigen Einheiten (Sekunden, 1 Minute) je Plan verfügbar sind; Dauer der Historie je Plan außer den Mindestzahlen der Limits-Seite.
6. Bar-Anker der 1h-Bars auf TradingView je Instrument (Aktien 09:30, Futures vermutlich volle Stunde). Wirkt auf Abschnitt 5.1 und die Rangfolge der Zeiteinheiten bei Futures.
7. FX-Verhältnisse (EURUSD): Yahoo-Daten untauglich (Datenartefakt vermutet, nicht belegt). DAX/CFD gar nicht gerechnet. Keine Daten zu NQ-Futures außerhalb der US-Sitzung.
8. Literatur: Keine Arbeit gefunden, die ATR-Quotienten ES/NQ/FX zwischen 5m und 1h veröffentlicht; Studien nur als Abstract gesehen. Die √k-Aussage bei Sprüngen (Danielsson & Zigrand) betrifft Quantile über lange Horizonte.
9. Alle Statistiken: 48 bis 59 Tage, eine einzige Marktphase; keine Aussage zu Gewinnbarkeit, keine Kosten, keine Mehrfachtest-Korrektur.
10. Signalverzögerung von Echtzeit-Ereignissen auf 1h-Charts (wann der Alarm kommt) und Alarmverhalten bei `request.security_lower_tf`.

---

## 9. Ergebnistabelle

| Befund | Beleg (stark/schwach/keine) | Folge für den Indikator |
|---|---|---|
| Mittlere Bar-Range zwischen 5m und 60m wächst bei ES/NQ/SPY etwa wie √k (+1 bis +4 %), Bootstrap-Intervall über Tage eng | schwach (eigene Rechnung, 48 bis 59 Tage, Yahoo, eine Marktphase) | ATR kann zwischen Zeiteinheiten mit √(Minutenverhältnis) umgerechnet werden (LITE, Weg B); Abweichung unter ~4 % einplanen |
| FX-Verhältnis (EURUSD) weicht stark von √k ab (1,98 / 2,97 / 4,42) | keine (vermutlich Datenartefakt von Yahoo, nicht geprüft) | Für FX keine Skalierungskonstante festlegen; erst mit Broker- oder TradingView-Daten messen |
| Erste Handelsstunde hat rund 1,8-fach (ES/SPY) bis 2,2-fach (NQ) die mittlere 5m-Bewegung der Stunde 14:00 bis 15:00 | schwach (eigene Rechnung; Literatur zur U-Form nur als Abstract) | Der große Fehler ist die Tageszeit, nicht √k; Stopp aus tageszeit-bereinigter Bewegung (FULL) und Rückblick in Minuten |
| ATR(14) in Bars deckt je nach Einheit 70 Min bis 14 Std ab | stark (Rechnung aus Bar-Länge) | Rückblick immer in Minuten angeben, `f_bars()` verwenden |
| √-Regel unterschätzt Extremrisiko bei Sprüngen (Quantile, lange Horizonte) | schwach (nur Abstract Danielsson & Zigrand 2006) | Für Mittelwerte ok, für Extremstopps (Daten-Spikes) Puffer oder Obergrenze einplanen |
| Autokorrelation der 5m-Renditen klein (ES/NQ -0,003/-0,002, SPY -0,02, GC -0,045, EURUSD -0,051); Varianzquotient 0,85 bis 0,96 bei Indizes | schwach (eigene Rechnung, nicht auf Signifikanz getestet) | Kein Zusatzfaktor für Autokorrelation nötig; bei FX/Gold leichtes Rauschen beachten |
| `request.security` auf niedrigerer Einheit liefert nur eine Intrabar je Chart-Bar; `request.security_lower_tf` liefert alle als Array | stark (Doku, per Zusammenfassung) | Für OR und Ereignisse auf Charts über 5m `request.security_lower_tf` mit 5m-Basis |
| Intrabar-Limit 100K (Basic bis Premium) bis 200K (Ultimate); bei 5m-Basis auf 1h rund 8.333 Chart-Bars | stark (Doku-Zahl) / schwach (Umrechnung eigene) | 5m statt 1m als Basis; Indikator muss mit leeren Arrays in älterer Historie umgehen |
| Max. 40 eindeutige `request.*` (64 Ultimate); identische Aufrufe wiederverwendet; Tupel-Limit 127 | stark (Doku) | Ein Tupel-Aufruf für alle Basis-Werte; FULL braucht etwa 3 bis 4 |
| Historien-Puffer 5.000 Bars (OHLC/`time` 10.000) | stark (Doku) | Rückblick klein, keine Bar-Offsets über 5.000 |
| Zeichnungen max. 500 (Standard 50); Plots 64 | stark (Doku) | Linien als `plot` mit `linebr`; Labels sparsam |
| VWAP aus 5m-Bars weicht im Mittel 0,3 bis 0,7 Bp vom 1m-VWAP ab, aus 60m-Bars 3 bis 6 Bp (Tagesmaxima bis ~13 Bp) | schwach (eigene Rechnung, nur 4 bis 6 Tage) | VWAP immer aus 5m-Basis rechnen, nie aus 1h-Chart-Bars |
| Ausbrüche aus 30-Min-OR pro Tag auf ES: 3,75 (5m), 2,12 (15m), 1,67 (30m), 1,19 (60m); gleiche erste Richtung wie 5m in 79 bis 100 % der Tage | schwach (eigene Rechnung, 48 bis 59 Tage, keine Ertragsaussage) | Signalzahl hängt von der Chart-Einheit ab; bewusst entscheiden: Auslöser auf Chart-Close, Abkühlzeit in Minuten, Tageslimit |
| `lookahead_on` ohne `[1]`-Versatz = Zukunftsleck; Muster `expression[1]` + `lookahead_on` empfohlen; `barstate.isconfirmed` wirkt nicht in `request.security` | stark (Doku, per Zusammenfassung) | Alle HTF-Anfragen nach diesem Muster; keine Signale aus unbestätigten Basis-Werten |
| Gesamt-Ausführungszeit-Limit, `max_bars_back`-Verhalten, `ta.vwap`-Signatur | keine (nicht gefunden) | Beim Testen im Editor prüfen; keine Annahmen im Code |
| Pine-Snippets in diesem Bericht | keine (nicht kompiliert) | Erst im TradingView-Editor kompilieren und auf 5m/15m/30m/1h vergleichen, bevor etwas veröffentlicht wird |
