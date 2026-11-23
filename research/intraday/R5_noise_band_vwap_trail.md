# R5: Noise Area (Zarattini, Aziz & Barbon 2024) – Regeln, Ergebnisse, Nachbauten, Pine-Skizze

Stand: 2026-11-06. Zweck: Prüfen, ob die "Noise Area" (zeitabhängige Bänder aus dem durchschnittlichen Bewegungsbetrag je Tageszeit) plus VWAP-Trailing-Stop in den Intraday Guide (Nick, Prop-Konto, 3–4 h Haltedauer, 1–15-min-Charts) passt.

Kennzeichnung der Quellenqualität:
- **[PRIMÄR-VOLLTEXT]** = ich habe den vollen Text (PDF, Version vom 3. Feb. 2025) gelesen und die Stelle geprüft.
- **[README]** = GitHub-Projektbeschreibung eines Einzelnen, nur die Seite gelesen, keinen Code, nichts nachgerechnet.
- **[BLOG]** = Blogseite, nur Text gelesen.
- **[EIGENE RECHNUNG]** = von mir aus belegten Zahlen abgeleitet, mit Annahme genannt.
- **[NICHT VERIFIZIERT]** = nicht gefunden oder nicht prüfbar.

Alle Backtest-Zahlen unten sind **In-Sample-Backtests** bzw. Einzelpersonen-Replikationen. Die Autoren sind keine neutralen Dritten: Aziz betreibt Trading-Ausbildung (Bear Bull Traders), Zarattini und Barbon sind bei Concretum Research, die u. a. Backtest-Software (R-Candles) und Code anbieten (laut Autorenbiografie im Paper). Das ist ein möglicher Interessenkonflikt.

---

## 1. Die Regeln genau (alles [PRIMÄR-VOLLTEXT], Abschnitt 3, S. 6–10)

### 1.1 Bänder
Für Tag t und Tageszeit HH:MM:

1. Für die letzten 14 Tage (i = 1..14): `move(t-i, 9:30→HH:MM) = | Close(t-i, HH:MM) / Open(t-i, 9:30) − 1 |`. Also Betrag der prozentualen Bewegung vom **Tageseröffnungskurs** bis zum Kurs um HH:MM.
2. `sigma(t, HH:MM) = Mittelwert über i=1..14 von move(t-i, HH:MM)`. Das ist ein einfacher Mittelwert **je Minute des Tages** (jede Tageszeit hat ihr eigenes sigma). Der heutige Tag geht nicht ein.
3. Grundform: `Upper = Open(t) × (1 + sigma)`, `Lower = Open(t) × (1 − sigma)`.
4. **Gap-Anpassung (Endform, die für alle Ergebnisse gilt):**
   - `Upper = max(Open(t), Close(t−1, 16:00)) × (1 + VM × sigma)`
   - `Lower = min(Open(t), Close(t−1, 16:00)) × (1 − VM × sigma)`
   - Nach Gap-down wird das obere Band um die Gap-Größe nach oben verschoben, nach Gap-up das untere Band nach unten.
5. VM (Volatility Multiplier) = 1 in allen Hauptergebnissen. Die Bänder sind in Prozent des Referenzkurses symmetrisch.

Hinweis zu Figur 1 (S. 8): Im vereinfachten Beispiel brauchte es bis 10:30 −0,30 % für ein Verkaufssignal, das war die Hälfte des Werts bis 15:30. Das ist ein Beispiel, kein allgemeiner Wert. Das durchschnittliche Bewegungsmaß wächst laut Paper im Tagesverlauf und erreicht sein Maximum um 16:00.

### 1.2 Einstiegszeiten
- Handel **nur zu HH:00 und HH:30** (alle 30 Minuten), um "Übertrading durch kurzfristige Schwankungen" zu vermeiden. Die erste Position wird um 10:00 genommen (S. 21). Die Ausführung geschieht zur genannten Zeit, auch wenn der Kurs schon Minuten früher außerhalb der Fläche war (Figur 2: Ausführung 10:30).
- Kurs über der Noise Area: Long. Kurs darunter: Short. Innerhalb: keine Position.
- **Belegt ist keine Ablation**, die zeigt, dass das 30-Minuten-Raster besser ist als Handeln bei jedem Bruch. Der Nutzen des Rasters ist nur behauptet.

### 1.3 Ausstiege
Drei Varianten wurden getestet:
1. **Gegenband** (Basis): Ausstieg am Schluss (16:00) oder beim Durchbruch zum gegenüberliegenden Band (dann Umkehr in die Gegenrichtung).
2. **Aktuelles Band + VWAP** (Hauptmodell): `Long-Stop = max(UB(t,HH:MM), VWAP(t,HH:MM))`, `Short-Stop = min(LB, VWAP)`. Sobald der Kurs das aktuelle Band oder den VWAP kreuzt, wird geschlossen. Stops werden **nur zu den Halbstunden-Zeitpunkten** geprüft (S. 9).
3. **Nur VWAP** (nur FAQ Q22, siehe 3.3).

VWAP wird nur aus Handelszeiten-Daten berechnet (Fußnote 2). Im Python-Code der Autoren (Seite von Concretum, [BLOG]-Zusammenfassung, Code selbst nicht gelesen) ist VWAP die kumulierte Summe aus Volumen × (High+Low+Close)/3 geteilt durch kumuliertes Volumen je Tag.

**Alle Positionen werden spätestens zum Marktschluss 16:00 geschlossen.**

Wichtige Beobachtung zum Python-Code [BLOG, nicht selbst geprüft]: Dort ist die Position eine reine Funktion des Zustands zu jedem 30-Minuten-Zeitpunkt: Long, wenn `Close > UB` **und** `Close > VWAP`; Short, wenn `Close < LB` und `Close < VWAP`; sonst flach. Das deckt sich mit der Paper-Regel (Einstieg über dem Band, Ausstieg unter max(Band, VWAP)), enthält aber den VWAP-Zusatz schon beim Einstieg, den der Paper-Text nicht ausdrücklich nennt. Ob das in der Matlab-Version genauso ist, habe ich nicht geprüft.

### 1.4 Positionsgröße
- Basis: 100 % des Kontostands zum Tagesbeginn: `Shares = AUM(t−1) / Open(t)`.
- **Volatility Targeting (nur das 1.985-%-Ergebnis):** `Shares = AUM(t−1) / Open(t) × min(4, 2 % / sigma_SPY(t))`. sigma_SPY ist die Standardabweichung der Tagesrenditen der letzten 14 Tage (Formel mit 1/13, also Stichproben-Std). Ziel 2 % Tagesvolatilität, **max. Hebel 4×**. (Die Code-Seite spricht von einer "15-Tage-Volatilität"; Abweichung zur Papierformel nicht geklärt.)

### 1.5 Kosten im Backtest
- Startkapital 100.000 USD, Kommission **0,0035 USD je Aktie** (Interactive-Brokers-Einstiegsrate; sinkt auf 0,0020 ab 300.000 Aktien/Monat, das traf laut Paper an ca. 20 % der Tage zu), Slippage **0,001 USD je Aktie**.
- Slippage-Messung der Autoren: über 1.000 Market-Orders à 100.000 USD im April 2024 (insgesamt über 50 Mio. USD Volumen), Durchschnitt ca. 0,001 USD, Median 0,0005 USD gegenüber dem Open der Minute. Eigene Messung der Autoren, nicht unabhängig.
- Alternative Slippage nach Kissell-I-Star-Modell (FAQ Q15): Sharpe 1,17 statt 1,33, Alpha "weit über 15 %" statt 20 %.
- Kosten in Prozent [EIGENE RECHNUNG]: (0,0035 + 0,001) USD ÷ durchschnittlichem SPY-Kurs 247 USD (Q23 im Paper) = ca. 0,18 Basispunkte je Seite, also ca. 0,36 Bp je Roundtrip. Die FAQ Q23 nennt im Schnitt 0,09 USD Gewinn je Aktie je Trade (Tabelle 4), das sind ca. 3,6 Bp je Trade (grobe Rechnung, weil der Kurs sich 2007–2024 stark änderte).

---

## 2. Ergebnisse des Papers (alle [PRIMÄR-VOLLTEXT], 2007-05 bis 2024-04, IQFeed 1-min-Daten, Matlab)

| Variante | Gesamtrendite | Rendite p. a. | Volatilität | Sharpe | Trefferquote (Tage) | Max. Drawdown | Trades |
|---|---|---|---|---|---|---|---|
| Gegenband, 100 % Größe | 178 % | 6,2 % | 10,9 % | 0,61 | 54 % | 21 % | 5.494 |
| Aktuelles Band + VWAP, 100 % | 380 % | 9,7 % | 7,7 % | 1,24 | 43 % | 12 % | 7.668 |
| Band + VWAP + Vol-Targeting (bis 4× Hebel) | 1.985 % | 19,6 % | 14,3 % | 1,33 | 43 % | 25 % | 7.668 |
| SPY Buy & Hold | 227 % | 7,2 % | 20,2 % | 0,45 | 56 % | (nicht gelesen) | – |

Weitere Zahlen:
- Trades pro Tag: 1,3 (Gegenband) bzw. 1,8 (Band+VWAP). Trefferquote je Trade: 53 % bzw. 37 % (Tabelle 4). Schlechtester Tag: −10,3 % (Gegenband), −4,8 % (Band+VWAP), −4,5 % (mit Vol-Targeting). Schlechtester Einzeltrade mit Vol-Targeting −2,9 %, bester +9,1 %. Schiefe: −1,24 → +1,29 durch den engeren Stop.
- Beta leicht negativ (−0,03 bis −0,07), Alpha 19,6 % (nur Vol-Targeting-Variante).
- **Die 19,6 % brauchen bis zu 4× Hebel.** Ohne Hebel: 9,7 % p. a., Sharpe 1,24, Drawdown 12 %.
- Aktualisierung der Autoren (FAQ Q22, bis Dez. 2024): Band+VWAP 1× Sharpe 1,23 (Rendite 9,5 %, Drawdown 12 %), mit Vol-Targeting Sharpe 1,35 (19,9 %, Drawdown 25 %); nur-VWAP-Stop mit Vol-Targeting Sharpe 1,17 (18,3 %, Drawdown 27 %). Trades Band+VWAP 7.964, nur-VWAP 6.728.
- Jahreswerte der Autoren (FAQ Q24, Tabelle, vermutlich mit Vol-Targeting, Zuordnung Jahr→Wert aus der zweiten Textextraktion geprüft): 2007 (nur Mai–Dez) +4,5 %, 2008 +63,4 %, 2009 +19,6 %, 2010 +1,3 %, 2011 +25,7 %, 2012 +21,1 %, 2013 +9,6 %, 2014 +12,6 %, 2015 +18,4 %, **2016 −12,8 %, 2017 −6,9 %**, 2018 +61,1 %, 2019 +6,9 %, 2020 +26,8 %, 2021 +34,8 %, 2022 +24,4 %, 2023 +37,2 %, 2024 +32,2 %, Jan 2025 −1,2 %. Die Gewinne sind also stark auf Volatilitätsjahre (2008, 2018) konzentriert. Die Summe der Monatswerte Mai–Dez 2024 (nach Veröffentlichung am 10. Mai 2024) beträgt ca. +16,6 % [EIGENE RECHNUNG, einfache Summe].
- Parameter-Sensitivität (FAQ Q6, Vol-Targeting-Variante): Lookback 5/10/14/20/25/30/60/90 Tage → Sharpe 1,31 / 1,23 / 1,35 / 1,33 / 1,35 / 1,31 / 1,31 / 1,50. Der Sharpe ist also über den Lookback ziemlich stabil. Der VM-Test (Abschnitt 4.4): beste Sharpe bei VM ≈ 1,5, Gesamtrendite sinkt mit steigendem VM (nur Grafik gelesen, keine Zahlen im Text).
- VIX-Regime (Abschnitt 4.1, Grafik): Sharpe ca. 1,5 wenn VIX am Open über 6, ca. 3,5 wenn VIX über 40, danach wieder fallend wegen weniger Beobachtungen. Zahlen aus dem Fließtext, die Grafik selbst habe ich nicht gesehen.
- Kosten-Sensitivität (Abschnitt 4.6): nur eine Grafik (Figur 10), im Text keine Zahlen. [NICHT VERIFIZIERT in Zahlen]
- Gamma-Hypothese (4.5): Regression der Tagesrendite auf den 5-Tage-RSI des Vortags, Beta −3,25, p = 0,001 (Tagesrendite in Basispunkten). Das ist eine Hypothese der Autoren ohne direkte Gamma-Daten, deshalb nur als schwacher Hinweis zu lesen: nach steigenden Tagen war die Strategie schwächer, nach fallenden Tagen stärker.
- Tagesmuster (Tabelle 5): NR4-Tage (engste Spanne der letzten 4 Tage) +22 Bp/Tag, t = 5,14; unbedingt +12 Bp, t = 5,34. Acht Muster wurden getestet, ohne Mehrfachtest-Korrektur im Text. Schwach.
- Wochentage (Tabelle 6): t-Werte Mo 1,84, Di 2,00, Mi 3,42, Do 2,39, Fr 2,39. Die Autoren warnen selbst vor Data-Mining bei Kalendereffekten. Nicht verwenden.
- Tageszeit (FAQ Q18, Grafik ohne Zahlen): Erträge steigen von 10:00 bis mittags, pausieren in der Mittagszeit, ab 14:00 bis Schluss wieder stark.
- Trendfilter (FAQ Q21): Ein Test mit 100/150/200-Tage-SMA nur für Shorts zeigt laut Autoren, dass Shorts nur im Bärenmarkt "einen großen Teil der Gesamtprofitabilität opfern". Nur Grafik, keine Zahlen gelesen.

### 2.1 Futures und andere Märkte (FAQ Q13, Autoren, gleiche Regeln, 33 Futures, Jan 2007 bis Sep 2024) [PRIMÄR-VOLLTEXT]
- Nur 2 von 33 Instrumenten mit negativer Gesamtrendite, durchschnittlicher Sharpe 0,60, Portfolio aller 33 Sharpe 1,65.
- Sichtbare Zeilen: S&P 500 Gesamtrendite 2.501 %, p. a. 19,8 %, Vol 14,9 %, Sharpe 1,32, Drawdown 23 %. Nasdaq 1.533 %, 16,8 %, 13,6 %, Sharpe 1,23, Drawdown 26 %. Russell Sharpe 0,45; S&P 400 MidCap 0,80.
- **Bei den anderen 29 Zeilen sind die Namen im PDF durch "***" verdeckt.** DAX, Gold oder EURUSD sind daher **nicht identifizierbar**. [NICHT VERIFIZIERT für DAX, Gold, EURUSD]
- Kosten für diese Futures-Läufe nennt die FAQ nicht. [NICHT VERIFIZIERT] Die Zahlen sind außerdem nur Autorenangaben.

---

## 3. Unabhängige Nachbauten und Out-of-Sample (alle schwächer als Peer-Review: Einzelpersonen, GitHub/Blog; nur die Seiten gelesen, keinen Code)

Ich habe **keine begutachtete Replikation** gefunden. Ein QuantConnect-Backtest (embedded) und eine Quantpedia-Beschreibung existieren, aber die Seite mit den Statistiken war nicht lesbar, daher keine Zahlen daraus. Eine Suche nach einem "MQL5-Blog, fünf Index-CFDs, brutto reproduziert, netto ~0" (so in R2 erwähnt) hat nichts ergeben; diese Behauptung bleibt **unbestätigt**.

| # | Quelle | Daten / Zeitraum | Kosten | Ergebnis | Aussage |
|---|---|---|---|---|---|
| 1 | giovannibrusco, GitHub (SPY und ES) [README + CONCLUSIONS-Seite] | SPY: Alpaca-IEX-Feed 1 min, Jul 2020–Jul 2026 (IEX ≈ 3 % des Volumens, VWAP daher approximiert). ES: Interactive Brokers 1 min, Mai 2024–Jul 2026 | ca. 0,4 Bp je Roundtrip (ES); bei 0,005 USD/Aktie auf SPY Sharpe 1,02 statt 1,11 | SPY Sharpe 1,11 (Paper 1,33), Alpha +16,7 % (t = 2,85), je Trade +2,6 Bp, Trefferquote 41 %, Payoff 1,69; Einzeljahre 2020–2024 Sharpe 1,4–2,0; **2025: −4,9 % (Sharpe −0,27), 2026 bis Juli: −12,9 % (Sharpe −1,91)**; "jüngster Sharpe ≈ 0" auf SPY und ES; Walk-Forward-Neuwahl der Parameter schlechter (0,57 vs. 0,92) | Edge "komprimiert" seit 2025, Kosten nicht der Grund (Erwartung je Trade −0,6 Bp vs. Kosten ca. 0,4 Bp). Fazit des Autors: "nicht allokierbar heute, aber nicht tot" |
| 2 | NostroBenJ, GitHub, 50 Regeln, vorab registriert (Hash-Datum 2026-10-01), White's Reality Check [README] | NQ (NinjaTrader) und ES (Databento), 5-min, 2021–2026; frühere Zeiträume 2013–2020 | auf der Seite nicht genannt | Regel "noise_vwap": **NQ bis Apr 2024 Sharpe 1,49 (t 2,67), ab Mai 2024 Sharpe 0,88 (t 1,35); ES bis Apr 2024 Sharpe 1,78 (t 3,23), ab Mai 2024 −0,19 (t −0,28)**. 71 % des Gewinns 2021–2026 stammen von den besten 14 Tagen | ES: Edge nach Veröffentlichung weg. NQ: 595 Sessions mit Sharpe 0,9 trennen "kleinen Edge" nicht von "keinem Edge". Einer von 4 Regeln, die alle Tore passierten (drei Noise-Varianten und ein "Long am Montag") |
| 3 | VigorTas, GitHub [README] | NQ 2010–2026, ES 2013–2026, Databento 1 min, nur Handelszeit | 1,75 USD je Roundtrip plus 1 Tick Slippage je Fill, 1 Mikro-Kontrakt, **ohne** Vol-Targeting | NQ gesamt netto +21.665 USD je MNQ (t = 2,74), vor Veröffentlichung +13.535 (t 2,59), danach +8.130 (t 1,37); **ES gesamt −867 USD (t −0,20)**, nach Veröffentlichung −3.254 (t −1,21). NQ verlor 2010–2017 etwas, Gewinn überwiegend nach 2018 | NQ: nach Kosten positiv, aber stark zeitabhängig. ES: kein Edge. Autor nennt nur 24 % Gewinntage und lange Drawdowns |
| 4 | EdgeLab-Blog (NQ) [BLOG] | NQ 2010–2026, 1 min; In-Sample 2010–2017, Out-of-Sample 2018–2026 | 0,01 % Roundtrip | Nur Long: Sharpe (Geschäftstage) 0,90 In-Sample, 0,68 Out-of-Sample, +88 % kumuliert, Drawdown −11 %. Nur Short: −0,21 In-Sample, 1,22 Out-of-Sample (Shorts tragen 2018 und 2022, beides Volatilitätsspitzen). Beide Seiten: 0,43 bzw. 1,39 | Long-Seite zeigt moderaten, in beiden Zeiträumen positiven Edge; Short-Seite laut Autor wahrscheinlich Zeitraum-Glück. Blog, Anbieter nicht geprüft |
| 5 | oleksandr…, GitHub (SPY) [README] | SPY Alpaca-IEX 1 min, Jul 2020–Okt 2026; Training bis 2023-12-31, Test ab 2024-01-01 (ca. 2,6 Jahre) | wie im Paper (0,0035 + 0,001 USD je Aktie) | Band+VWAP Sharpe **1,43 im Training, −0,01 im Test**; mit Vol-Targeting 1,55 → 0,00; SPY Buy & Hold im Test 1,31 | Der enge VWAP-Stop-Vorteil verschwand im Test. Autor vermutet IEX-Daten als Teilursache (unbewiesen). Sharpe-Standardfehler im Test ca. 0,6 |

Gesamtbild:
- **Alle Nachbauten sehen im Zeitraum bis ca. Frühjahr 2024 einen Edge** (SPY-Sharpe 1,1–1,5, NQ 1,2–1,5), **nach Mai 2024 aber nur noch Sharpe ≈ 0 auf SPY und ES, positiv-aber-insignifikant auf NQ**.
- Die Autoren selbst berichten für 2024 (Mai–Dez) ca. +16,6 % (einfache Summe) und 2024 gesamt +32,2 %. Das widerspricht den unabhängigen SPY-Nachbauten (2024+ ≈ 0). **Ursache unklar**: Die beiden SPY-Nachbauten nutzen den dünnen IEX-Feed (VWAP approximiert); die ES-Nachbauten (Databento, Interactive Brokers) nutzen aber keine IEX-Daten und zeigen ebenfalls nichts. Beide Lesarten bleiben offen.
- Die Gesamtstichprobe ist in den Nachbauten kurz (Sharpe-Standardfehler ca. 0,6), einzelne Hochvolatilitäts-Jahre (2020, 2022) tragen viel.
- Nach Kosten (0,4 Bp bei ES-Futures; 1 Tick + 1,75 USD bei Mikro-Kontrakten) bleibt der Edge in den Zeiträumen mit Edge positiv, d. h. die Kosten alleine zerstören ihn dort nicht. Für CFDs mit größerem Spread ist das **nicht gezeigt**.
- Nicht verwendet: Maróy 2025 (SSRN 5095349, über Forenbeitrag von Bear Bull Traders, Sharpe "über 3,0" nach Parameter-Optimierung). Sekundärquelle, mit Optimierungs-Risiko, nicht geprüft.

---

## 4. Haltedauer: passt das zu 3–4 Stunden?

Belegt:
- Das Paper nennt **keine mittlere Haltedauer** (auch die FAQ nicht; ich habe den Volltext danach durchsucht). Der Python-Code- und die Nachbau-Seiten nennen sie ebenfalls nicht. [NICHT VERIFIZIERT]
- Frühester Einstieg 10:00, spätester 15:30, Zwangsausstieg 16:00. **Längstmögliche Haltedauer 6,0 h** (10:00 bis 16:00), kürzeste 30 Minuten (ein Raster-Intervall).
- 7.668 Trades in ca. 17 Jahren bei 1,8 Trades je Tag (Tabelle 4).

Abgeleitet [EIGENE RECHNUNG, Annahme: "1,8 Trades je Tag" ist der Durchschnitt über alle ca. 4.260 Handelstage = 7.668 ÷ 1,8]:
- Selbst wenn die Strategie das ganze Fenster 10:00–16:00 (6,0 h) durchgehend investiert wäre, ergäbe das im Mittel höchstens 6,0 h ÷ 1,8 ≈ **3,3 h je Trade**. Da sie oft flach ist, liegt die mittlere Haltedauer deutlich **darunter**. Eine genaue Schätzung (z. B. 1–2 h) wäre Spekulation und wird hier nicht behauptet.
- Beim Gegenband-Stop (1,3 Trades je Tag, längere Haltedauer) war der Sharpe unlevered 0,61, beim engen Band+VWAP-Stop (1,8 Trades je Tag, kürzer) 1,24. Auch nur-VWAP (lockerer Stop, 6.728 vs. 7.964 Trades) war mit Vol-Targeting schlechter (Sharpe 1,17 vs. 1,35). **In den Daten der Autoren war ein enger Stop besser als ein lockerer.** Das ist das Gegenteil von "lange laufen lassen".

Schluss für Nicks 3–4 h: Die Strategie ist ein Tagesstrategie mit Halbstunden-Prüfung und typischerweise kürzeren Halten; 3–4 h sind eher das obere Ende. Der Zeitstopp 240 min im Indikator ist mit dem Paper vereinbar, aber der Edge im Paper stammt nicht aus langen Halten.

---

## 5. Pine-v6-Skizze (UNGETESTET, nicht in TradingView kompiliert)

Ziel: sigma je Tageszeit über die letzten N Sessions auf 1–15-min-Charts, Bänder, VWAP, Halbstunden-Zustand, virtuelle Trades inkl. Haltedauer-Messung (damit Nick die offene Frage aus Abschnitt 4 selbst beantworten kann).

Prinzip:
- Der Index "Minute seit Sessionstart" wird als **Eimer (bucket)** = Schlusszeit der Kerze in Minuten ab Open ÷ Kerzenlänge − 1 gebildet. Ein Eimer ist damit unabhängig von Kursverlauf und Lücken in den Daten.
- Ein **Ringpuffer** `hist` der Größe `Eimer × N` hält je Eimer die letzten N Tageswerte. Der heutige Wert überschreibt den ältesten **erst nach** der Berechnung von sigma, damit genau die N Vortage eingehen und der heutige Tag nie.
- sigma = Mittelwert der vorhandenen Werte des Eimers (mindestens `minObs`). Halbtage und fehlende Kerzen lassen Lücken (`na`), die übersprungen werden.
- Schreiben nur bei `barstate.isconfirmed`, damit Realtime-Ticks den Puffer nicht verfälschen (ob Pine Array-Inhalte bei Realtime-Rollback zurücksetzt, habe ich nicht geprüft; so ist es unabhängig davon sicher).
- Einstieg und Ausstieg: Entscheidung bei Kerzenschluss auf der Halbstunde, Ausführung zum Open der **nächsten** Kerze (wie in `Intraday_Guide_v3.pine`).

```pine
//@version=6
indicator("Noise Area Skizze (R5)", shorttitle = "NA R5", overlay = true, max_labels_count = 200)

// ---------- Eingaben
nDays    = input.int(14, "Lookback (Sessions)", minval = 3, maxval = 90)
vm       = input.float(1.0, "Volatility Multiplier (VM)", minval = 0.1, step = 0.1)
minObs   = input.int(10, "Mindestzahl Tage mit Wert je Eimer", minval = 1)
chkMin   = input.int(30, "Entscheidung alle X Minuten ab Open", options = [15, 30, 60])
sessStr  = input.session("0930-1600", "Session")
tzStr    = input.string("America/New_York", "Zeitzone")
sessLenM = input.int(390, "Sessionlänge in Minuten (Open bis Close)", minval = 60)
costPts  = input.float(0.0, "Kosten je Trade in Punkten", minval = 0)
useVwap  = input.bool(true, "VWAP als Zusatzbedingung und Trailing (wie Paper-Hauptmodell)")

// ---------- Zeit und Eimer
tfMin   = timeframe.in_seconds() / 60.0
inSess  = not na(time(timeframe.period, sessStr, tzStr))
newSess = inSess and not inSess[1]
nB      = int(math.ceil(sessLenM / tfMin))          // Eimer je Session

var int   sessOpenT = na
var float dayOpen   = na
var float prevClose = na
var float lastClose = na
var int   sessCnt   = 0

if newSess
    sessOpenT := time
    dayOpen   := open
    prevClose := lastClose            // Schlusskurs der letzten Kerze der Vorsession
    sessCnt   += 1

minClose = inSess ? (time_close - sessOpenT) / 60000.0 : na     // Minuten ab Open bis Kerzenschluss
bkt      = inSess ? math.min(nB - 1, math.max(0, int(math.round(minClose / tfMin)) - 1)) : na

// ---------- Ringpuffer: [Eimer * nDays + Slot]
var array<float> hist = array.new<float>(nB * nDays, na)

f_sigma(array<float> h, int b, int n, int mn) =>
    float s = 0.0
    int c = 0
    for d = 0 to n - 1
        float v = array.get(h, b * n + d)
        if not na(v)
            s += v
            c += 1
    c >= mn ? s / c : na

// sigma VOR dem Schreiben des heutigen Wertes berechnen (nur Vortage)
float sig = inSess ? f_sigma(hist, bkt, nDays, minObs) : na

// heutigen Wert nach Kerzenschluss ablegen (ersetzt den ältesten Tag)
if inSess and barstate.isconfirmed and not na(dayOpen)
    slot = (sessCnt - 1) % nDays
    array.set(hist, bkt * nDays + slot, math.abs(close / dayOpen - 1))

// ---------- Bänder mit Gap-Anpassung (Paper, Abschnitt 3)
float refHi = math.max(dayOpen, nz(prevClose, dayOpen))
float refLo = math.min(dayOpen, nz(prevClose, dayOpen))
float ub = inSess ? refHi * (1 + vm * sig) : na
float lb = inSess ? refLo * (1 - vm * sig) : na

// ---------- VWAP, Start bei Sessionbeginn (Volumen 0 -> gleich gewichtet)
var float sPV = 0.0
var float sV  = 0.0
if newSess
    sPV := 0.0
    sV  := 0.0
if inSess
    w = nz(volume, 0) > 0 ? volume : 1.0
    sPV += hlc3 * w
    sV  += w
float vwap = inSess and sV > 0 ? sPV / sV : na

if inSess
    lastClose := close                // erst NACH der newSess-Zuweisung von prevClose

plot(ub,   "Oberes Band", color.new(color.teal, 0),   2, plot.style_linebr)
plot(lb,   "Unteres Band", color.new(color.red, 0),   2, plot.style_linebr)
plot(vwap, "VWAP",         color.new(color.orange, 0), 1, plot.style_linebr)

// ---------- Zustand auf der Entscheidungskerze (Halbstunden-Raster)
bool isChk = inSess and not na(sig) and (int(math.round(minClose)) % chkMin == 0) and minClose < sessLenM
bool longSt  = close > math.max(ub, useVwap ? vwap : ub)
bool shortSt = close < math.min(lb, useVwap ? vwap : lb)
int  target  = longSt ? 1 : shortSt ? -1 : 0

// ---------- virtuelle Trades: Ausführung zum Open der nächsten Kerze
var int   pos      = 0
var int   pending  = na          // gewünschte Position, wird auf der nächsten Kerze ausgeführt
var float entryPx  = na
var int   entryT   = na
var int   nTr      = 0
var float sumNet   = 0.0
var float sumHold  = 0.0
var int   nWin     = 0

// 1) Ausführung eines auf der Vorkerze beschlossenen Wechsels
if not na(pending)
    if pos != 0 and not na(entryPx)
        net = pos * (open - entryPx) - costPts
        sumNet  += net
        sumHold += (time - entryT) / 60000.0
        nTr     += 1
        nWin    += net > 0 ? 1 : 0
    if pending != 0
        entryPx := open
        entryT  := time
    else
        entryPx := na
    pos := pending
    pending := na

// 2) Entscheidung auf dieser Kerze (wirkt erst zur nächsten)
if isChk and target != pos and barstate.isconfirmed
    pending := target

// 3) Zwangsausstieg zum Sessionende: letzte Kerze der Session
bool lastBar = inSess and minClose >= sessLenM - 0.001
if lastBar and pos != 0 and barstate.isconfirmed
    pending := 0

// ---------- Mini-Statistik
var table t = table.new(position.top_right, 2, 4, border_width = 1)
if barstate.islast
    table.cell(t, 0, 0, "Trades")
    table.cell(t, 1, 0, str.tostring(nTr))
    table.cell(t, 0, 1, "Mittel netto (Punkte)")
    table.cell(t, 1, 1, nTr > 0 ? str.tostring(sumNet / nTr, "0.00") : "-")
    table.cell(t, 0, 2, "Trefferquote")
    table.cell(t, 1, 2, nTr > 0 ? str.tostring(100.0 * nWin / nTr, "0") + " %" : "-")
    table.cell(t, 0, 3, "Mittl. Haltedauer (min)")
    table.cell(t, 1, 3, nTr > 0 ? str.tostring(sumHold / nTr, "0") : "-")
```

Bekannte Schwachstellen und offene Punkte der Skizze (bitte vor Übernahme prüfen):
1. **Kompilierung und Verhalten nicht getestet.** Insbesondere die Reihenfolge `pending` → Ausführung auf der Folgekerze, die Zuordnung der letzten Session-Kerze (`lastBar`) und die Eimer-Rundung sind zu prüfen. Bei der Zwangsschließung wird erst zur nächsten Kerze ausgeführt; die nächste Kerze der Session gibt es am letzten Balken nicht mehr, dann bleibt die Position offen bis zum nächsten Session-Open. Für eine saubere Version `pending` am Sessionende direkt mit dem Schlusskurs abrechnen.
2. **Historienlänge:** 14 Tage × 390 Balken ≈ 5.500 1-min-Kerzen für sigma. Das Bar-Limit je TradingView-Tarif ist von mir nicht geprüft; auf 1-min-Charts kann die Lookback-Phase (Warm-up) an die Grenze stoßen. Auf 5/15-min-Charts unkritisch.
3. **Referenz "Close(t−1, 16:00)":** Die Skizze nimmt den Schluss der letzten Kerze der vorherigen Session in der gewählten Session. Bei 24-h-CFDs und Futures (Nachthandel) weicht das vom Paper ab, das SPY-Handelszeiten nutzt. Wie CFD-Broker den Schluss definieren, ist nicht geprüft.
4. **Volumen:** CFD-Volumen ist meist Tickvolumen. Der VWAP-Teil im bestehenden Indikator (`vwapMode`, `volSym`) ist deshalb bereits die bessere Quelle. Dort einhängen statt neu bauen.
5. **Session-Ränder, Halbtage, Feiertage:** Halbtage liefern nur Teilwerte; die Skizze überspringt fehlende Eimer. Prüfen, ob die ersten Sessions nach Chartstart zu wenig Werte haben (`minObs`).
6. **Validierung:** Vor Nutzung die Bänder auf SPY gegen den öffentlichen Concretum-Bands-Indikator legen (TradingView, Open-Source, Link unten). Dessen Beschreibung nennt dieselbe Formel (Durchschnitt des Absolutbetrags der Bewegung vom Open bis HH:MM, Gap-Anpassung, Standard 14 und VM 1); den Quellcode selbst habe ich nicht gesehen.
7. **Handelsregeln des Papers nur nachgebildet.** Der Zustand `longSt/shortSt` folgt der Python-Seite (Kurs über Band **und** VWAP). Wenn der Paper-Text wörtlich genommen wird (Einstieg nur über dem Band, VWAP erst als Stop), kann das Ergebnis abweichen.

---

## 6. Was ungeprüft ist (Zusammenfassung)

- Mittlere Haltedauer der Strategie: nicht berichtet, nur Obergrenze abgeleitet (Abschnitt 4).
- Die Kostenwirkung im Paper in Zahlen (Figur 10 ist eine Grafik).
- Futures-Namen außer S&P 500, Nasdaq, Russell, S&P 400: im PDF verdeckt ("***"). DAX, Gold, EURUSD **nicht bewertbar**. Kosten der Futures-Läufe nicht genannt.
- Ob der Paper-Code den VWAP schon beim Einstieg verlangt oder erst als Stop (Python-Seite: ja; Paper-Text: Stop). Quellcode selbst nicht gelesen.
- Ob der Kurs "Close(HH:MM)" der Schlusskurs der um HH:MM beginnenden oder der endenden Minute ist (für unser Raster mit Ausführung zum nächsten Open spielt das kaum eine Rolle, ist aber nicht belegt).
- QuantConnect-Backtest und Quantpedia-Ergebnisse: Seite nicht lesbar.
- "MQL5-Blog, fünf Index-CFDs, netto ~0" aus R2: nicht auffindbar.
- Maróy 2025 (SSRN 5095349): nur Forenzusammenfassung, nicht verwendet.
- Autorenangaben 2024 (+32,2 %) vs. unabhängige Nachbauten (≈ 0 seit 2024): Widerspruch nicht aufgelöst.
- Alle Nachbau-Zahlen: nur READMEs/Blog gelesen, nichts nachgerechnet, keine Daten- oder Code-Prüfung.
- Tarifabhängiges Bar-Limit von TradingView für Intraday-Historie.

---

## 7. Fazit-Tabelle

| Befund | Beleg (stark/schwach/keine) | Folge für den Indikator |
|---|---|---|
| Bänder aus dem Durchschnitt des Absolutbetrags der Bewegung vom Open bis zur Tageszeit (14 Tage), mit Gap-Anpassung über den Vortagesschluss | stark als Definition (Volltext gelesen); als Handelssignal schwach (In-Sample, Autoren mit Eigeninteresse) | Als **optionaler Ereignis-Modus** neben der Opening Range einbauen, nicht als Ersatz. Zunächst nur messen (virtuelle Trades + Münzwurf-Benchmark) |
| Nur zu :00/:30 handeln und Stops nur dort prüfen | keine (Nutzen nicht per Ablation belegt) | Als Einstellung "Entscheidungsraster 15/30/60 min" anbieten und den eigenen Vergleich gegen "jede Kerze" selbst auswerten |
| Enger Stop (aktuelles Band + VWAP) schlägt Gegenband (Sharpe 0,61 → 1,24 unlevered; Trefferquote Tage 54 % → 43 %; Schiefe −1,24 → +1,29) | schwach (Autoren, In-Sample); nur-VWAP-Stop schlechter (1,17 vs. 1,35) spricht für die Richtung | Neuer **Exit-Modus "Band/VWAP-Trail zum Raster"** neben dem ATR-Stop; beide parallel in der Statistik vergleichen |
| 19,6 % p. a. / Sharpe 1,33 brauchen Vol-Targeting mit bis zu 4× Hebel; ohne Hebel 9,7 % / Sharpe 1,24 / Drawdown 12 % | stark als Aussage (Volltext), schwach als Erwartung | **Kein 4×-Hebel** übernehmen. Das bestehende Risiko-pro-Trade-Sizing (riskPct) und die Prop-Grenzen bleiben maßgeblich. Paper-Zahlen nicht als Ziel nennen |
| Kosten im Paper nur ca. 0,36 Bp Roundtrip (eigene Rechnung, SPY); Gewinn je Trade ca. 2,6 Bp (Nachbau) bis 3,6 Bp (grobe Rechnung) | schwach | `costPts` für **eigenes** CFD und Konto realistisch füllen (Spread zu Eröffnung und News höher). Erwartung je Trade nur wenige Basispunkte, also ist der Edge sehr kostenempfindlich |
| Nach Veröffentlichung (ab Mai 2024) SPY/ES-Futures Sharpe ≈ 0 in zwei bis drei unabhängigen Nachbauten; NQ positiv aber nicht signifikant | schwach (Einzelpersonen, kurze Stichprobe, Standardfehler ca. 0,6) | **Nicht als bewiesen darstellen.** Bei NAS100/NQ eher testen als bei US500/ES. Statistikfeld "ab Datum" für Vorwärts-Test nutzen |
| Gewinn konzentriert auf Volatilitätsjahre (2008, 2018 usw.) und wenige Tage (71 % des Gewinns aus 14 Tagen im Nachbau) | schwach bis mittel (Jahreswerte der Autoren, ein Nachbau) | Vol-Regime anzeigen (z. B. ATR vs. Durchschnitt). Erwartung: lange Flaute möglich, Prop-Drawdown-Limits beachten |
| Hohe Volatilität (VIX am Open) → höherer Sharpe der Strategie (Sharpe ca. 1,5 bei VIX über 6; ca. 3,5 bei über 40 mit wenigen Tagen) | schwach (Grafik, wenig Beobachtungen bei hohem VIX) | Nur als Hinweis anzeigen ("ruhiger Tag: Bänder eng, Signal häufiger, aber schwächer"); kein harter Filter |
| Mittlere Haltedauer unbekannt, höchstens ca. 3,3 h (eigene Rechnung), maximal 6 h; enger Stop gewinnt gegen lockeren | keine bis schwach | Messung der Haltedauer in der Statistik (Tabelle in der Skizze). Zeitstopp 240 min beibehalten, nicht verlängern |
| Trendfilter nur für Shorts (SMA 100/150/200) kostet laut Autoren Profit | schwach (nur Grafik gelesen) | Spricht nicht gegen den 1h-EMA-Filter im Indikator, bestätigt ihn aber auch nicht. Filter-Ablation im eigenen Test (mit/ohne) |
| Wochentag-, NR4-, Tagesmuster-Effekte (z. B. NR4 t = 5,14) | keine bis schwach (Mehrfachtests, Kalender-Data-Mining laut Autoren) | **Nicht einbauen** |
| Wirkt laut Autoren auf Nasdaq- und S&P-Futures (Sharpe 1,23 / 1,32); 33-Futures-Mittel 0,60 | schwach (Autoren, Kosten nicht genannt, 29 Namen verdeckt) | DAX, Gold, EURUSD: **keine Aussage möglich**, selbst testen |
| Nur die Long-Seite hat in einem NQ-Nachbau in beiden Zeiträumen einen Edge, Short-Seite wahrscheinlich Zeitraum-Glück | schwach (ein Blog) | Short-Signale in der Statistik getrennt ausweisen |

---

## 8. Quellen

1. Zarattini, Aziz & Barbon (2024/2025), "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)", SFI Research Paper 24-97 / SSRN 4824172, Version 3. Feb. 2025, Volltext-PDF (St. Gallen): https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content (Übersicht: https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy)
2. Concretum, Python-Backtest zum Paper (Seitenzusammenfassung, Code nicht gelesen): https://www.concretumgroup.com/python-backtesting-beat-the-market-an-effective-intraday-momentum-strategy-for-the-sp500-etf-spy/
3. TradingView, Concretum Bands (Beschreibung, Quellcode nicht gesehen): https://www.tradingview.com/script/CUpWCZhe-Concretum-Bands/
4. giovannibrusco, Replikation SPY/ES (README): https://github.com/giovannibrusco/zarattini-2024-momentum-spy (CONCLUSIONS: https://github.com/giovannibrusco/zarattini-2024-momentum-spy/blob/main/docs/CONCLUSIONS.md)
5. NostroBenJ, 50 Intraday-Regeln, vorab registriert: https://github.com/NostroBenJ/intraday-strategy-replication
6. VigorTas, Replikation NQ/ES nach Kosten: https://github.com/VigorTas/beat-the-market-replication
7. oleksandr…, SPY-Replikation mit Train/Test: https://github.com/oleksandr123456787654321/spy_intraday_momentum
8. EdgeLab, Zarattini auf Nasdaq-Futures (Blog): https://edgelabtrading.com/blog/zarattini-intraday-momentum-nasdaq/
9. Maróy (2025), SSRN 5095349, nur über Forumsbeitrag (nicht verwendet): https://forums.bearbulltraders.com/topic/4002-improvements-to-intraday-momentum-strategies-using-parameter-optimization-and-different-exit-strategies/
