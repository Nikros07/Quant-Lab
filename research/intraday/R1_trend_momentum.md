# R1: Trend- und Momentum-Indikatoren für Intraday-Trading

Stand: 2026-11-05
Zielsetup: 5- bis 15-Minuten-Charts, Märkte Index-Futures/CFDs (NAS100, US500, DAX), ggf. Gold und EURUSD, Haltedauer 3 bis 4 Stunden (bei 15-Min-Kerzen also etwa 12 bis 16 Kerzen).

## 0. Vorbemerkung zur Quellenlage (wichtig)

- Die meisten klassischen Indikatoren (Wilder-Indikatoren, Supertrend, Ichimoku, Parabolic SAR) stammen aus Praktiker-Büchern der 1970er bis 1980er Jahre. Eine seriöse, unabhängige, out-of-sample getestete Studie mit Intraday-Daten und realistischen Kosten habe ich für keinen dieser Indikatoren gefunden.
- Die akademische Evidenz zu technischen Regeln ist überwiegend auf Tages- oder Monatsdaten (Dow Jones, FTSE, Futures auf Tagesbasis) gemacht. Übertragbarkeit auf 5-Minuten-Charts ist nicht gegeben.
- Die stärksten Intraday-Befunde betreffen nicht die hier gelisteten Indikatoren, sondern tageszeitliches Momentum (Eröffnungs- und Schlussstunde). Das führe ich als Zusatzbefund auf.
- Vorgehen bei der Recherche: WebSearch, Suchergebnisse mit Abstracts und Ausschnitten. Die Volltexte der Studien habe ich in dieser Sitzung nicht gelesen. Angaben zu Formeln sind Standarddefinitionen (Lehrbuchwissen, nicht aus einer Quelle belegt). Zahlen aus Studien sind nur dort angegeben, wo ein Abstract oder ein Sekundärbericht sie nennt; das ist jeweils vermerkt.
- Kennzeichnung: [Studie] = akademische Veröffentlichung (Abstract gesehen), [Sekundär] = Bericht über eine Studie, [Vendor/Blog] = Anbieter-, Trader- oder Blogseite, nicht unabhängig, [ohne Beleg] = keine belastbare Quelle gefunden.

---

## 1. Grundlegende Warnungen zur Methodik (gilt für alle Indikatoren)

**1.1 Data-Snooping und Multiple Testing.** Wer 20 Indikatoren mit je 10 Parametern testet und den besten auswählt, findet fast immer ein "funktionierendes" System.
- Sullivan, Timmermann & White (1999) zeigen mit dem Reality-Check-Bootstrap, dass ein großer Teil der scheinbaren Überrendite von Handelsregeln durch Data-Snooping erklärbar ist. [Studie] https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691
- Bajgrowicz & Scaillet (2012) finden mit einer FDR-Korrektur auf Dow-Jones-Daten (1897 bis 2011), dass ein Anleger ex ante nie die künftig besten Regeln auswählen konnte. Nach Transaktionskosten war der In-Sample-Vorteil praktisch aufgezehrt. [Studie] https://econpapers.repec.org/RePEc:eee:jfinec:v:106:y:2012:i:3:p:473-491
- Bailey, Borwein, López de Prado & Zhu: Konzept der Probability of Backtest Overfitting (PBO), Methode CSCV. [Studie, Abstract gesehen] https://papers.ssrn.com/abstract=2326253

**1.2 Kosten.** Bei 5-Minuten-Trading sind Spread, Slippage und Finanzierung oft der entscheidende Faktor. Ein Indikator mit geringer Bruttorendite pro Trade ist im Intraday-Bereich praktisch nicht handelbar. Bajgrowicz & Scaillet sehen dies als zentralen Befund. [Studie] siehe oben.

**1.3 Look-ahead und Repainting.** Viele TradingView-Indikatoren (und einige Backtest-Engines) verwenden die laufende, noch nicht geschlossene Kerze. Das ergibt scheinbar perfekte Ergebnisse. Regel: Signal nur aus der letzten geschlossenen Kerze (Index [1]) ableiten, Einstieg zur Öffnung der nächsten Kerze. [Sekundär, Backtest-Methodik] https://backtrex.com/en/blog/multi-timeframe-backtesting-guide

**1.4 Parameter-Stabilität.** Ein Indikator ist nur brauchbar, wenn Nachbarparameter (z. B. EMA 8/20 statt 9/21) ähnliche Ergebnisse liefern. Ein schmales Optimum ist ein Warnzeichen.

---

## 2. Die Indikatoren

### 2.1 EMA/SMA-Kreuzungen und EMA-Bänder (9/21/50)

**(1) Funktionsweise**
- SMA(n) = (1/n) · Σ Schlusskurs_i über n Kerzen.
- EMA(n) = α · Schluss_t + (1 − α) · EMA_{t−1}, mit α = 2/(n+1).
- Standardparameter in der Praxis: 9/21/50 (Konvention, nicht aus einer Studie abgeleitet). Klassische Tagesdaten-Konvention ist 50/200 (SMA).
- Signal: Kreuzung schnell über langsam = Long, unter = Short. EMA-Bänder: Preis über/unter einem Band aus zwei EMAs (z. B. Hüllkurve).

**(2) Eignung**
- Trendphase: brauchbar, solange die Trendlänge deutlich länger ist als die Glättung. Bei 9/21 auf 5-Minuten-Charts sind Trends von 30 bis 90 Minuten erfassbar, was zum Haltedauer-Ziel passt.
- Seitwärtsphase: schlecht. Kreuzungen erzeugen wiederholte Fehlsignale (Whipsaws). Das ist der bekannteste Schwachpunkt.
- Relevant: Die Brock/Lakonishok/LeBaron-Regeln (1992) sind genau MA-Kreuzungen auf Tagesdaten des Dow Jones (1897 bis 1986). Die Autoren berichten Überrenditen der Kaufsignale gegenüber Verkaufssignalen. Sullivan/Timmermann/White (1999) zeigen, dass diese Ergebnisse nach Data-Snooping-Korrektur deutlich schwächer werden. [Studie] https://ideas.repec.org/a/bla/jfinan/v47y1992i5p1731-64.html

**(3) Belege**
- Stärkste Evidenz (akademisch, aber Tagesdaten, 1897 bis 1986 DJIA): Brock et al. (1992) [Studie]. Nach Sullivan et al. (1999) mit Data-Snooping-Korrektur: stark eingeschränkt [Studie].
- Lo, Mamaysky & Wang (2000) finden, dass einige technische Muster bedingt auf Tagesdaten (US-Aktien 1962 bis 1996) Zusatzinformation liefern, mit kleinem Effekt. [Studie] https://econpapers.repec.org/RePEc:bla:jfinan:v:55:y:2000:i:4:p:1705-1765
- Intraday-spezifische, unabhängige Studie zu 9/21/50 auf 5-Min-Futures: [ohne Beleg] gefunden.
- Vendor-Backtests mit "optimalen" EMA-Kombinationen: [Vendor/Blog], nicht bewertbar.

**(4) Typische Fehler**
- Verzögerung: EMA ist ein nachlaufender Filter. Beim Einstieg nach Kreuzung ist ein Großteil der Bewegung oft schon passiert. Bei 9/21 ist die Verzögerung wenige Kerzen, aber bei 15-Min-Kerzen schon eine Stunde.
- Fehlsignale in Range-Phasen (siehe oben). Filter nötig, z. B. ADX oder Mehrzeitrahmen.
- Overfitting bei Parametersuche (9/21 vs. 8/34 vs. ...). Ergebnisse brechen oft bei kleinen Änderungen zusammen.
- Gap-Effekt: Eröffnungs-Gaps bei Indizes verzerren EMAs am Sessionsbeginn. Session-Start ausschließen oder Sitzungs-VWAP mitführen.

---

### 2.2 MACD (12/26/9)

**(1) Funktionsweise**
- MACD-Linie = EMA(12) − EMA(26) des Schlusskurses.
- Signallinie = EMA(9) der MACD-Linie.
- Histogramm = MACD − Signal.
- Parameter 12/26/9 stammen aus der Praxis von Gerald Appel (Konvention, nicht aus einer Studie). Es ist im Kern eine Differenz zweier EMAs, also eng verwandt mit 2.1.

**(2) Eignung**
- Trendphase: Histogramm-Nulldurchgänge und Signalkreuzungen erfassen Trendbeginn; Divergenzen können Trendende anzeigen (letzteres unbelegt).
- Seitwärts: schlecht, wie bei allen Momentum-Kreuzungen.
- Intraday: gut für Momentum-Zustände, weil das Histogramm Beschleunigung misst.

**(3) Belege**
- Chong & Ng (2008) testen MACD- und RSI-Regeln auf dem FT30 (60 Jahre Monatsdaten, 1935 bis 1994). Die Autoren berichten Renditen, die in den meisten Fällen über Buy-and-hold liegen. [Studie, Abstract gesehen] https://econpapers.repec.org/RePEc:taf:apeclt:v:15:y:2008:i:14:p:1111-1114
- Die Gruppe selbst berichtet in einer Folgestudie (Chong, Ng & Liew, 2014), dass die Ergebnisse nicht über alle Teilperioden robust sind. [Sekundär, nicht im Volltext geprüft]
- Intraday-Evidenz für 12/26/9 auf 5-Min- oder 15-Min-Futures: [ohne Beleg].

**(4) Typische Fehler**
- Signal-Kreuzungen auf Rohdaten in Seitwärtsphasen (Whipsaws).
- Histogramm-Divergenz als Umkehrsignal verwenden, ohne Test. Unbelegt.
- Mehrfache Einstellungen im Backtest, bis eine gut aussieht (Overfitting).

---

### 2.3 ADX und DMI (+DI/−DI, Wilder)

**(1) Funktionsweise**
- True Range TR = max(H−L, |H−C_prev|, |L−C_prev|).
- +DM = H_t − H_{t−1}, wenn dies größer ist als L_{t−1} − L_t und positiv; sonst 0. −DM analog.
- +DI = 100 · Wilder-Glättung(+DM) / Wilder-Glättung(TR); analog −DI.
- DX = 100 · |+DI − −DI| / (+DI + −DI).
- ADX = Wilder-Glättung von DX über n Perioden.
- Standard: n = 14 (Wilder 1978, Originalbuch "New Concepts in Technical Trading Systems"; Buchangabe aus Lehrbuchwissen, nicht im Volltext geprüft).
- Interpretation: ADX > 25 gilt als Trendstärke (Konvention, keine Studie). ADX misst Stärke, nicht Richtung.

**(2) Eignung**
- Gut als Filter: "nur handeln, wenn ADX steigt und über Schwelle liegt" verhindert viele Range-Fehlsignale.
- Schlecht als alleiniges Einstiegssignal: +DI/−DI-Kreuzungen sind wieder Kreuzungen mit Verzögerung und Whipsaws.
- Intraday: ADX(14) auf 5-Min-Charts ist sehr nervös; Länge und Schwelle ändern das Verhalten stark.

**(3) Belege**
- Akademisch: keine unabhängige Studie zu ADX-Filtern auf Intraday-Daten gefunden. [ohne Beleg]
- Mechanical Trading Systems (Wiley, Kapitel 3): berichtet, dass ein ADX-Filter auf einem DMI-System die Performance verschlechterte. Kein Volltext gelesen, Systemdetails unbekannt. [Sekundär] https://www.oreilly.com/library/view/mechanical-trading-systems/9780471730972/chapter03-sec012.html
- Kryptobacktest mit strengeren Schwellen: weniger Gewinn, weniger Drawdown, höherer Durchschnittstrade. [Vendor/Blog, nicht unabhängig]
- Liberated Stock Trader (S&P 500, ADX-Strategie): CAGR ca. 11,9 % vs. 10,4 % SPY, Max-Drawdown ca. −62 %. [Vendor/Blog] https://www.liberatedstocktrader.com/adx-indicator/
- Fazit: Es gibt keine belastbare Evidenz, dass ADX die Rendite verbessert. Der Nutzen ist plausibel als Filter, aber unbelegt.

**(4) Typische Fehler**
- Schwelle 25 als "magische Zahl" übernehmen, ohne Test.
- Glättungsart verwechseln (Wilder-Smoothing vs. einfacher Mittelwert): ändert die Werte deutlich.
- Lag: ADX reagiert verzögert, Trendbeginn wird oft spät erkannt.
- Overfitting über Länge (14 vs. 7 vs. 21) und Schwelle.

---

### 2.4 Supertrend (ATR-Band)

**(1) Funktionsweise**
- Basisband: Mitte = (H+L)/2. Obere Bandgrenze = Mitte + m · ATR(n), untere = Mitte − m · ATR(n).
- Das Band wird nur in Trendrichtung nachgezogen (obere Grenze fällt nur, untere steigt nur), bis ein Schluss das Band durchbricht und die Richtung wechselt.
- Standard: ATR-Periode n = 10, Multiplikator m = 3. Herkunft: Olivier Seban (Quantified Strategies, Sekundär). Forextester nennt 10/3 als Baseline für 15-Minuten- bis 1-Stunden-Daytrading, aber ausdrücklich nicht als "beste" Einstellung. [Sekundär] https://forextester.com/blog/supertrend-indicator/
- Quantified Strategies berichtet, dass der Indikator bei langen Historien als Trendfolger Wert haben kann. Die Zahlen habe ich nicht im Volltext gesehen. [Sekundär] https://quantifiedstrategies.substack.com/p/the-supertrend-indicator-backtested

**(2) Eignung**
- Gut als Trailing-Stop und Trendrichtungsfilter in Trendphasen.
- Schlecht in Seitwärtsmärkten: Richtungswechsel häufen sich, jeder Wechsel kostet.
- Intraday: 10/3 auf 5-Min-Charts reagiert schnell; auf 15-Min-Charts eher für den 3-4h-Horizont geeignet.

**(3) Belege**
- Keine unabhängige akademische Studie gefunden. [ohne Beleg]
- Quantified Strategies: positives Urteil über lange Historien, Details nicht geprüft. [Sekundär]
- Strategie-Skripte mit 10/3 und 8,5 auf TradingView: nur Setups ohne Ergebnisse gesehen. [Vendor/Blog]

**(4) Typische Fehler**
- Repainting: Manche Supertrend-Skripte ändern vergangene Signale. Skript-Logik prüfen.
- Multiplikator und Periode gleichzeitig optimieren, bis ein Backtest gut aussieht.
- Ohne Trailing-Test: Ausstiege werden auf Rohdaten gemessen, nicht auf Ausführungspreisen.

---

### 2.5 Parabolic SAR (Wilder)

**(1) Funktionsweise**
- SAR_{t+1} = SAR_t + AF · (EP − SAR_t), mit EP = Extrempunkt der laufenden Trendrichtung (höchstes Hoch im Aufwärtstrend).
- Start-AF = 0,02, Schritt 0,02, Maximum 0,20 (Standard, Wilder 1978; Lehrbuchwissen).
- Der Punkt liegt bei Aufwärtstrend unterhalb des Kurses und springt bei Durchbruch auf die andere Seite.

**(2) Eignung**
- Stark in klaren Trends (Trailing-Stop), weil der Stop sich mit der Zeit beschleunigt.
- Schlecht in Seitwärtsmärkten: ständige Umkehrungen, meist mit Verlusten.
- Intraday: Der beschleunigte Stop kann bei 5-Minuten-Charts sehr früh greifen.

**(3) Belege**
- Zwei thailändische Universitätsarbeiten (Mahidol University, 2014 und 2022, master/bachelor-Niveau) testen PSAR gegen Buy-and-hold. Ergebnis laut Abstract: PSAR kann positive Renditen erzeugen, schlägt aber Buy-and-hold nicht zuverlässig; abhängig von Market-Cap-Gruppen. Volltext in Thai, nur Abstract gesehen. [Studie niedriger Qualität] https://archive.cm.mahidol.ac.th/bitstream/123456789/4705/1/TP%20FM.023%202565.pdf
- Wikipedia nennt eine Studie mit 19 % Trefferquote auf DJ30 über 12 Jahre. Nicht verifiziert, deshalb nicht als Beleg gewertet. [ohne Beleg]
- Intraday-Studien zu PSAR: [ohne Beleg].

**(4) Typische Fehler**
- Als Einstiegssignal benutzen: PSAR ist primär ein Stop-System; Einstiege daraus sind meist Zufall.
- Trefferquote überbewerten (niedrig bei Trendfolge normal, Gewinne sind größer).
- AF-Parameter ohne Test verändern.

---

### 2.6 Ichimoku Kinko Hyo (9/26/52, 26)

**(1) Funktionsweise**
- Tenkan-sen = (Hoch₉ + Tief₉)/2; Kijun-sen = (Hoch₂₆ + Tief₂₆)/2.
- Senkou A = (Tenkan + Kijun)/2, um 26 nach vorn verschoben; Senkou B = (Hoch₅₂ + Tief₅₂)/2, um 26 nach vorn verschoben.
- Chikou = Schluss, um 26 zurück verschoben.
- Standard: 9/26/52 (Goichi Hosoda, Japan, Ende 1930er Jahre; Herkunft laut Sekundärquellen).
- Signale: Kurs über der Wolke + Tenkan über Kijun = Long; Chikou über Kurs u. a.

**(2) Eignung**
- Trendphase: Die Wolke wirkt als Trendfilter und Unterstützung/Widerstand.
- Seitwärts: Kurs innerhalb der Wolke, Signale unbrauchbar.
- Intraday: Die Parameter (9/26/52) stammen aus Handelstagen mit 6-Tage-Wochen, nicht aus Intraday-Daten. Die Zeitbasis verschiebt sich, das Modell ist bei 5-Min-Charts nicht sinnvoll kalibriert. [Begründung, nicht empirisch belegt]

**(3) Belege**
- Deng et al. (2021), International Journal of Finance & Economics: testet Ichimoku-Regeln auf Aktien- und Devisenmärkten mit Standardparametern. Laut Ausschnitt waren mehrere Strategien in einer Teilperiode auf Aktienindizes profitabel, die andere Periode ist im Ausschnitt nicht berichtet. Für Devisen fand die Parameter-Suche keine profitablen Strategien. Signifikanztests sind im Ausschnitt nicht erkennbar. [Studie] https://econpapers.repec.org/RePEc:wly:ijfiec:v:26:y:2021:i:4:p:5321-5336
- Wooster-Bachelorarbeit (2021): Ichimoku auf Wochendaten schneidet schlechter ab als Buy-and-hold. [Studie niedrigster Qualität, nur Wochendaten] https://openworks.wooster.edu/independentstudy/9433
- Intraday-Evidenz: [ohne Beleg].
- Die meisten Ichimoku-Backtests sind Vendor-Seiten: [Vendor/Blog].

**(4) Typische Fehler**
- Die Verschiebungen werden im Backtest leicht falsch umgesetzt. Senkou A/B wird um 26 Kerzen nach vorn gezeichnet, aber aus Daten bis t berechnet; ein Backtest darf nur den Wert nutzen, der zum Zeitpunkt t bekannt war. Chikou (Schluss um 26 zurück) enthält bei Bar t den Kurs von t, der erst gilt, wenn er als Signal bei t+26 ausgewertet wird. Wer Chikou oder die vorverschobene Wolke über Rohdaten-Indizes ohne Zeitversatz abfragt, hat Look-ahead. Implementierung gegen Referenzwerte prüfen.
- Vollständige Regelwerke mit vielen Bedingungen sind extrem overfitting-gefährdet.

---

### 2.7 Donchian-Kanal und Breakout (z. B. 20 Perioden)

**(1) Funktionsweise**
- Oberes Band = höchstes Hoch der letzten n Kerzen; unteres = niedrigstes Tief.
- Long bei Schlusskurs über oberem Band (ggf. mit Puffer), Short bei Unterschreitung des unteren Bandes.
- Standard-Varianten: 20 Perioden für Einstieg, 10 für Ausstieg (Turtle-Tradition, Richard Donchian als Ursprung genannt). Quellen dazu: nur Blogs gefunden, keine Clenow- oder Covel-Quelle im Ergebnis. [Sekundär/Blog]

**(2) Eignung**
- Gut in Ausbruchsphasen, z. B. Eröffnungsrange-Breakouts an Index-Futures.
- Schlecht in Seitwärtsmärkten: falsche Ausbrüche, viele kleine Verluste.
- Intraday: Donchian(20) auf 15-Min-Charts entspricht 5 Stunden; Eröffnungs-Range (ORB) ist eine speziellere Variante mit Intraday-Evidenz (siehe 3.1).

**(3) Belege**
- Zarattini & Aziz (2023), "Can Day Trading Really Be Profitable?" (SSRN 4416622): untersucht eine 5-Minuten-Opening-Range-Breakout-Strategie auf QQQ im Zeitraum 2016 bis 2023. Ich habe nur Titel und Kurzbeschreibung gesehen, keine Zahlen. [Studie, Zahlen nicht verifiziert] https://papers.ssrn.com/abstract=4416622
- Zarattini, Barbon & Aziz (2024), SFI Research Paper 24-98, "A Profitable Day Trading Strategy For The U.S. Equity Market": ORB auf Aktien mit hohem Tagesvolumen. Eine Zusammenfassung nennt hohe Gesamtrenditen, Details (Kosten, Out-of-sample, Zeitraum) nicht geprüft. [Studie, Sekundär-Zahlen mit Vorsicht]
- Unabhängiger Replikationsversuch (Blog, mql5, fünf Indizes): Brutto reproduziert, netto null. [Vendor/Blog, aber als Gegenbeleg relevant] https://www.mql5.com/en/blogs/post/776235
- Lehrbuch-Donchian-Tests auf Futures: keine akademische Studie mit Statistik in den Suchergebnissen gefunden. Eine UCT-Masterarbeit (Swart, 2016, SAFEX) testet Turtle-artige Regeln; Ergebnisse nicht gesehen. [Studie niedriger Qualität] https://open.uct.ac.za/handle/11427/21754
- Die Vendor-Beispiele (20/10-Donchian, 32 Trades über 10 Jahre, 37,5 % Trefferquote) sind nicht unabhängig. [Vendor/Blog]

**(4) Typische Fehler**
- Look-ahead: Das Band muss die Kerze t nicht enthalten, sonst ist der Ausbruch per Definition unmöglich oder fälschlich vorweg.
- Survivorship-Bias bei Aktien-Backtests.
- Ausbruchs-Signal mit Ausführung am Schluss der Ausbruchskerze simuliert: in der Realität Ausführung nur zum nächsten Kurs, inklusive Slippage.
- Lange Verlustserien (z. B. neun Verlust-Trades in Folge, wie im Amazon-Beispiel) werden unterschätzt.

---

### 2.8 Multi-Timeframe-Trendfilter (z. B. 1h-Trend für 5m-Einstiege)

**(1) Funktionsweise**
- Übergeordneter Zeitrahmen (z. B. 1h) liefert einen Filter, z. B. Kurs über EMA(50) auf 1h = nur Longs.
- Einstieg auf dem niedrigeren Zeitrahmen (5m) nach einem Rücksetzer oder Signal in Richtung des Filters.
- Wichtig: Nur die letzte abgeschlossene 1h-Kerze verwenden, sonst Look-ahead.

**(2) Eignung**
- Gut, um Gegentrend-Trades zu vermeiden. Reduziert Signalzahl, verbessert typischerweise das Verhältnis Trefferquote zu Trade-Qualität (praktische Erfahrung, nicht belegt).
- Schlecht in schnellen Umkehrphasen: Filter reagiert verzögert.

**(3) Belege**
- Keine peer-reviewed Studie zu MTF-Filtern auf Intraday-Futures gefunden. Mehrere Seiten zitieren angebliche Journal-Studien (Kaminski 2015, Lee 2018, Cao 2019); ich konnte keine davon verifizieren. [ohne Beleg, Quellen unzuverlässig]
- Heston, Korajczyk & Sadka (2010, Journal of Finance) zeigen Intraday-Muster nach Tageszeit über Aktien, testen aber keinen MTF-Filter. Der Titel wird in Trading-Skripten oft als Beleg zitiert; das ist es nicht. [Studie, nur Titelebene gesehen]
- Praxisbacktest XLP (Tagesdaten, 250-Tage- und 22-Tage-Filter, 3-Tage-Rücksetzer): 316 Trades, 73 % Trefferquote, Profitfaktor 2. Ohne Out-of-sample und Kosten. [Vendor/Blog] https://quantifiedstrategies.substack.com/p/multi-timeframe-analysis-and-strategy

**(4) Typische Fehler**
- Look-ahead: Die laufende 1h-Kerze wird genutzt; die Plattform verschiebt den Filter falsch und löst den Einstieg ein Bar zu früh aus.
- Filterdefinition nach Ergebnis wählen (1h oder 4h, EMA 20 oder 50).
- Doppelte Abhängigkeit: Filter und Einstieg aus demselben Indikator führen zu scheinbarer Bestätigung.

---

## 3. Zusatzbefunde: tageszeitliches Momentum (nicht in der Liste, aber intraday am besten belegt)

**3.1 Gao, Han, Li & Zhou (2018), "Market intraday momentum", Journal of Financial Economics 129(2), 394-414.** Die Rendite der ersten halben Stunde (ab Vortagesschluss) sagt die Rendite der letzten halben Stunde vorher. Daten: S&P-500-ETF 1993 bis 2013. Vorhersagekraft R² rund 1,6 %. Stärker an volatilen Tagen, bei hohem Volumen, an Rezessions- und Makro-Nachrichtentagen. Ein CXO-Advisory-Review stellt fest, dass die Durchschnittsrenditen nach großen Eröffnungsbewegungen nach Kosten für die meisten Anleger kaum ausnutzbar sind und dass viele Segmentkombinationen Data-Snooping-Gefahr bergen. [Studie + Sekundär] https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414

**3.2 Baltussen, Da, Lammers & Martens (2021), "Hedging Demand and Market Intraday Momentum", Journal of Financial Economics 142(1), 377-403.** Über 60 Futures (Aktien, Anleihen, Rohstoffe, Währungen), 1974 bis 2020. Die Rendite des Tages bis zur letzten halben Stunde sagt die Schlussrendite vorher; der Effekt ist bei negativem Net-Gamma stärker. Sharpe-Angaben (0,87 bis 1,73) stammen aus einer Sekundärquelle und sind nicht verifiziert. [Studie] https://econpapers.repec.org/RePEc:eee:jfinec:v:142:y:2021:i:1:p:377-403 ; Arbeitspapier: https://www3.nd.edu/~zda/intramom.pdf

**3.3 Weitere Studien (nur Abstracts/Sekundär gesehen):** Li, Sakkas & Urquhart (2022, Journal of Financial Markets; 16 Märkte, stärker bei geringer Liquidität); Rosa (2022, Journal of Futures Markets; Schwellenregel mit höherer Out-of-sample-Rendite als Dauerhandel auf US-Aktien). Diese Quellen habe ich nicht im Volltext geprüft.

**Relevanz für das Setup:** Der 3-4h-Horizont passt schlecht zum Ende-des-Tages-Effekt (dort ist der Horizont die letzte halbe Stunde). Die Befunde sind also eher Filter- oder Richtungsidee für Eröffnungs-Setups als direkt übertragbare Indikatorregeln.

---

## 4. Zusatzbefund: Trendfolge auf Tagesdaten

- Moskowitz, Ooi & Pedersen (2012), "Time Series Momentum", Journal of Financial Economics 104(2), 228-250: Renditen zeigen Persistenz über 1 bis 12 Monate und kehren sich teilweise über längere Horizonte um. Basis: 58 liquide Futures (Aktienindizes, Währungen, Rohstoffe, Anleihen). [Studie, Abstract gesehen] https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:228-250
- Hurst, Ooi & Pedersen (2017), "A Century of Evidence on Trend Following Investing", Journal of Portfolio Management: 67 Märkte, Monatsdaten, Erweiterung auf 1880 (Arbeitspapier 2012 ab 1903). Renditen nach Gebühren-Annahme (2/20). [Studie, AQR-Veröffentlichung; Zahlen nicht geprüft] https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing?aqrPDF=1
- Relevanz: Die Trendfolge-Evidenz ist für Monate bis Jahre, nicht für 3-4 Stunden. Sie stützt nur die allgemeine Idee, dass Trend-Persistenz existiert.

---

## 5. Typische Fehler im Gesamtprozess (Überblick)

1. Indikatoren auf denselben Daten optimieren und auf denselben Daten bewerten.
2. Keine Out-of-sample-Periode, keine Walk-forward-Analyse.
3. Kosten nicht oder zu niedrig angesetzt (Spread bei NAS100/US500 in Stoßzeiten, Gold, EURUSD).
4. Look-ahead und Repainting in Plattform-Skripten.
5. Zu wenige Trades für belastbare Statistik (Faustregel in der Praxis: mehrere hundert Trades, nicht belegt).
6. Parameterlandschaft nicht geprüft: nur das beste Ergebnis gezeigt.
7. Vendor-Backtests als Beleg behandelt.
8. Regime-Abhängigkeit ignoriert: Trend-Indikatoren verdienen in Trendjahren, verlieren in Range-Jahren.

---

## 6. Ergebnistabelle

| Indikator | Zweck | beste Einstellung intraday | Beleglage |
|---|---|---|---|
| EMA/SMA-Kreuzung (9/21/50) | Trendrichtung, Einstieg | Ausgangswert 9/21 auf 5-Min, nur mit Filter; keine belegte Optimierung | schwach (Tagesdaten, Data-Snooping-Korrektur reduziert Ergebnis) |
| EMA-Bänder | Trendrichtung, Rücksetzer | Keine belegte Einstellung | keine |
| MACD (12/26/9) | Momentum-Wechsel | Konvention 12/26/9; keine Intraday-Kalibrierung | schwach (Monatsdaten FT30, Robustheit eingeschränkt) |
| ADX/DMI (14, Schwelle 25) | Trendstärkefilter | ADX(14) als Filter, Schwelle nur testbar, nicht vorgegeben | keine bis schwach (Vendor- und Buchbelege widersprechen sich) |
| Supertrend (10/3) | Trendrichtung, Trailing-Stop | Ausgangswert 10/3 auf 15-Min, Nachbarparameter testen | keine (nur Sekundär-Hinweise) |
| Parabolic SAR (0,02/0,20) | Trailing-Stop | Standardwerte; primär als Ausstieg, nicht als Einstieg | schwach (Thesen mit Thai-Volltext, nicht vergleichbar) |
| Ichimoku (9/26/52) | Trend, Unterstützung | Parameter aus Tageshandel, nicht für Intraday kalibriert | schwach (Deng et al. 2021, Signifikanz unklar) |
| Donchian/Breakout (20/10) | Ausbruch, Opening-Range | 20 Perioden (Turtle-Standard); ORB auf 5-Min separat | schwach bis mittel (ORB-Studien mit Kostenfrage, Zahlen nicht verifiziert) |
| MTF-Trendfilter (1h für 5m) | Filter gegen Gegentrend | Filter nur mit letzter geschlossener Kerze, Zeitrahmen nicht optimieren | keine (peer-reviewed); nur Praxisbacktests |
| Zusatz: Tageszeit-Momentum (erste/letzte halbe Stunde) | Richtung Schlussphase | Eröffnungsbewegung als Richtungsfilter | stark für Index-Futures (Studien, Kosten nach Gao et al. kritisch) |

---

## 7. Offene Punkte und Unklarheiten

- Die Volltexte der Studien (Brock, Sullivan, Bajgrowicz, Zarattini, Deng, Baltussen) wurden nicht gelesen. Zahlen in dieser Ausarbeitung stammen aus Abstracts oder Sekundärquellen und sind entsprechend markiert.
- Keine unabhängige Studie zu Intraday-Trendindikatoren auf NAS100, US500, DAX, Gold oder EURUSD mit Kosten und Out-of-sample gefunden. Diese Lücke ist der wichtigste Befund und sollte im eigenen Backtest geschlossen werden.
- Zarattini & Aziz (2023) und Zarattini et al. (2024) brauchen eine Volltext-Prüfung auf Kosten, Zeitraum und Out-of-sample, bevor Zahlen übernommen werden.
- Die Quellenzahlen für Zarattini-Folgepapiere und Langevin-Dynamik-Papier (Korean-Blog, Sharpe > 1, 75 Futures) sind nicht verifiziert und nicht verwendet.
- Die Angaben zu Wilder (1978), Appel (MACD) und Hosoda (Ichimoku) sind Standardwissen ohne geprüften Originalverweis.

---

## 8. Die drei wichtigsten Quellen

1. Bajgrowicz & Scaillet (2012), JFE: https://econpapers.repec.org/RePEc:eee:jfinec:v:106:y:2012:i:3:p:473-491
2. Gao, Han, Li & Zhou (2018), JFE: https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
3. Sullivan, Timmermann & White (1999), JF: https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691
