# R2 – Oszillatoren, Mean-Reversion- und Volatilitäts-Indikatoren für Intraday-Trading (Haltedauer 3–4 h)

Stand: 2026-11-05. Recherche mit WebSearch. Zielmärkte: NAS100, US500, DAX, Gold, EURUSD (CFD/Futures), Charts 5–15 min.

---

## 0. Kurzfassung

- Für die Indikatoren RSI, Stochastik, CCI, Williams %R, Bollinger, Keltner, Squeeze, Chandelier Exit und Volatilitäts-Regime gibt es **keine peer-reviewten Studien, die genau diese Parameter auf 5–15-Minuten-Charts mit 3–4 h Haltedauer, Out-of-Sample und realistischen CFD-Kosten testen**. Die gefundenen Zahlen stammen überwiegend aus Praktiker-Backtests, In-Sample-Optimierungen oder Indikator-Dokumentationen.
- Die seriöseste Literatur (Park & Irwin 2007; Marshall, Cahan & Cahan 2008; Lento et al. 2007; Fang, Jacobsen & Qin 2017) spricht eher **gegen** einfache Oszillator-Signale nach Kosten und Datenschnooping-Korrektur. Der stärkste Befund für Intraday-Strukturen ist eine **Tages-/Stundenstruktur** (Gao et al. 2018: Intraday-Momentum), nicht ein Oszillator-Signal.
- Für Stop und Positionsgröße gibt es **keine belegten Multiplikatoren**. Die Werte unten sind Praxiskonventionen (ATR(14), Stop 1,5–2,5 × ATR, Risiko 0,5–1 % pro Trade). Sie müssen mit eigenem Walk-Forward-Test kalibriert werden.
- Empfehlung für den Prüfstand: Die Hypothesen vor dem Test in `docs/HYPOTHESEN.md` festhalten (Regel 3 des Projekts). Die Oszillatoren sind zunächst nur **Filter oder Regime-Schalter**, nicht selbst Einstiegssignal.

---

## 1. Methodik und Beleg-Skala

Beleg-Skala, die in der Tabelle in Abschnitt 6 verwendet wird:

- **stark**: peer-reviewte Studie mit Out-of-Sample-Test, Kostenberücksichtigung und Mehrfachtest-Korrektur, und das Ergebnis trägt auf Intraday-Daten oder einem vergleichbaren Markt.
- **schwach**: Studie oder Backtest vorhanden, aber nur Daily/Monat, nur In-Sample, ohne Kosten, oder nur Praktiker-Quelle.
- **keine**: keine belastbare Quelle gefunden, die den Indikator direkt testet.

Grundlage für die Bewertung ist der Befund, dass Datenschnooping den Großteil scheinbar profitabler Regeln erklären kann:

- Harvey, Liu & Zhu (2016), "...and the Cross-Section of Expected Returns", Review of Financial Studies 29(1), S. 5–68. Sie argumentieren, ein neuer Faktor sollte einen t-Wert von mindestens 3,0 erreichen, nicht 2,0. Quelle: [NBER WP 20592](https://nber.org/papers/w20592), [RePEc-Eintrag](https://econpapers.repec.org/RePEc:oup:rfinst:v:29:y:2016:i:1:p:5-68.)
- Bailey & López de Prado, "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality", Journal of Portfolio Management 40(5), 2014, S. 94–107, DOI 10.3905/jpm.2014.40.5.094. Quelle: [SSRN 2460551](https://papers.ssrn.com/abstract=2460551). Für jeden Test dieses Projekts ist die DSR (bzw. PBO) Pflicht, wenn viele Varianten getestet werden.

---

## 2. Übergeordnete Literatur zur technischen Analyse

- **Park & Irwin (2007)**, "What do we know about the profitability of technical analysis?", Journal of Economic Surveys 21(4), S. 786–826. Übersichtsarbeit: Von 95 "modernen" Studien (bis ca. 1990er) fanden 56 positive, 20 negative und 19 gemischte Ergebnisse. Die Autoren bemängeln fast alle Studien wegen Data Snooping, ex-post-Auswahl der Regeln und zu schwacher Kostenschätzung. Quelle: [EconPapers](https://econpapers.repec.org/RePEc:bla:jecsur:v:21:y:2007:i:4:p:786-826). Die Zahlen 56/95 stammen aus einer Zusammenfassung der Arbeit; die Originalseiten wurden nicht geprüft.
- **Marshall, Cahan & Cahan (2008)**, "Does intraday technical analysis in the U.S. equity market have value?", Journal of Empirical Finance 15(2), S. 199–210. Getestet wurden 7.846 Intraday-Regeln auf 5-Minuten-SPDR-Daten (Jan 2002 bis Dez 2003), mit Bootstrap. Ergebnis laut Zusammenfassung: **keine** der Regeln ist nach Berücksichtigung von Datenschnooping profitabel; Transaktionskosten wurden nicht eingerechnet. Quelle: [IDEAS/RePEc](https://ideas.repec.org/a/eee/empfin/v15y2008i2p199-210.html). Das ist die wichtigste Einzelstudie für unser Thema, weil sie genau 5-Minuten-Charts auf einem Index betrifft.
- **Lo, Mamaysky & Wang (2000)**, "Foundations of Technical Analysis", Journal of Finance 55(4), S. 1705–1765. US-Aktien 1962–1996, Kernel-Regression auf Chartmuster. Befund: einige Muster liefern inkrementelle Information, ohne Kostenberechnung als Handelsrendite. Quelle: [MIT-Seite](https://web.mit.edu/~alo/www/Papers/techanal.html), [NBER WP 7613](https://www.nber.org/papers/w7613).
- **Brock, Lakonishok & LeBaron (1992)**, "Simple Technical Trading Rules and the Stochastic Properties of Stock Returns", Journal of Finance 47(5), S. 1731–1764. Dow Jones 1897–1986, gleitende Durchschnitte und Trading-Range-Break. Die Signalrenditen unterscheiden sich von Null-Modellen (Random Walk, AR(1), GARCH-M). Keine Oszillatoren, Tagesdaten. Quelle: [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:47:y:1992:i:5:p:1731-64).

---

## 3. Intraday-Struktur und Kosten (Kontext für alle Indikatoren)

- **Gao, Han, Li & Zhou (2018)**, "Market intraday momentum", Journal of Financial Economics 129(2), S. 394–414. Mit S&P-500-ETF-Daten 1993–2013: Die Rendite der **ersten halben Handelsstunde** sagt die Rendite der **letzten halben Stunde** voraus. Der Effekt ist stärker an volatilen Tagen, bei hohem Volumen, an Rezessionstagen und an Makro-Nachrichtentagen. Außerdem bei zehn weiteren ETFs. Quelle: [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414).
  - Relevanz: Oszillator-Fade-Strategien (kaufen bei überverkauft, verkaufen bei überkauft) können an volatilen Tagen gegen diesen Momentum-Effekt laufen. Das ist eine Hypothese, kein belegter Befund für Oszillatoren.
- **Baltussen, Da, Lammers & Martens (2021)**, "Hedging demand and market intraday momentum", Journal of Financial Economics 142, S. 377–403. Erweitert den Befund auf Futures über Aktienindizes, Anleihen, Rohstoffe und Währungen (1974–2020). Quelle: nur Bibliographie-Angabe, Volltext nicht geprüft.
- **Lehmann (1990)**, "Fads, Martingales, and Market Efficiency", Quarterly Journal of Economics 105(1), S. 1–28. Wöchentliche Umkehr: Gewinner der Vorwoche drehen in der Folgewoche um, Verlierer ebenfalls. Die Arbitrage-Gewinne überleben laut Autor grobe Kostenkorrekturen. Frei verfügbar als [NBER WP 2533](https://www.nber.org/papers/w2533). Auf Wochenbasis, nicht Intraday.
- **Kosten**: Die Ergebnisse von Marshall et al. (ohne Kosten) und die Replikation von Zarattini et al. auf fünf Index-CFDs (laut MQL5-Blogpost "gross reproduziert, net nahe null", Quelle nicht geprüft) zeigen, dass Intraday-Edges sehr dünn sind. Für CFDs müssen Spread (inkl. Ausweitung zur Eröffnung und Nachrichtenzeiten), Finanzierung und Slippage gesondert modelliert werden. Die Spreads sind in dieser Recherche nicht mit Zahlen belegt.

---

## 4. Die Indikatoren

Für jeden Indikator: (1) Funktion und Formel mit Standardparametern, (2) Eignung intraday, (3) Belege, (4) typische Fehler.

### 4.1 RSI (Relative Strength Index, Wilder 1978)

**(1) Funktion.** Verhältnis der geglätteten Gewinne zu Verlusten:
- Änderung `d_t = C_t − C_(t−1)`; `U = max(d,0)`, `D = max(−d,0)`
- Start: `AvgU = Mittel(U, n)`, `AvgD = Mittel(D, n)`; danach `AvgU_t = (AvgU_(t−1)·(n−1) + U_t)/n` (Wilder-Glättung), analog für D
- `RS = AvgU / AvgD`; `RSI = 100 − 100/(1 + RS)`
- Standard: n = 14, Überkauft 70, Überverkauft 30.
- RSI(2) (Connors): n = 2, Schwellen typisch 10 / 90. Die Connors-Regel (nach Zusammenfassungen von Connors & Alvarez 2008, Buch "Short-Term Trading Strategies That Work"): Kurs über SMA(200), RSI(2) unter 10 → Long; Ausstieg bei Schlusskurs über SMA(5). Die Regeln sind für Tagesbars formuliert.
- Divergenz: Preis macht neues Hoch, RSI nicht. Keine feste Formel, meist Pivot-Erkennung mit Lookback (Parameter frei wählbar, also Freiheitsgrad für Data Snooping).

**(2) Intraday-Eignung.**
- Seitwärtsmarkt: am ehesten geeignet als Mean-Reversion-Filter (Einstieg gegen Extrem).
- Trend: schlecht. RSI(2) bleibt in starken Trends lange im Extrem; ohne Trendfilter gehen Gegentrades systematisch verloren. Gao et al. (Abschnitt 3) legen nahe, dass dies an volatilen Trendtagen gefährlich ist.
- Stop: RSI eignet sich nicht als Stop-Signal.
- Positionsgröße: nicht geeignet.

**(3) Belege.**
- Connors-RSI(2): Die verfügbaren Tests sind Praktiker-Backtests auf Tagesbars (Nasdaq-100, SPY, ETFs). Eine Quelle beschreibt 17 Jahre "out-of-sample" mit eigenem VIX-Filter; das testet nicht die Originalregel. Quellen: [backtest.substack](https://backtest.substack.com/p/the-2-period-rsi-a-simple-system), [Quantified Strategies, RSI auf QQQ](https://quantifiedstrategies.substack.com/p/rsi-mean-reversion-trading-strategy). **Beleglage: schwach** (Praktiker, Tagesdaten, teils Trendfilter, teils nicht unabhängig).
- Intraday-RSI auf 5-Min-S&P-Futures: Keine peer-reviewte Studie gefunden. Ein Praktiker-Blog berichtet von einer 15-Minuten-Mean-Reversion-Strategie (nicht RSI) mit 6–7 Jahren OOS, ~750 Trades; Werbecharakter, nicht geprüft. **Beleglage: keine** für intraday RSI.
- RSI-Divergenz: keine peer-reviewte Studie gefunden. Ein informeller GitHub-Test (toobrien/rsi) fand bessere-als-Zufall-Signale für extreme RSI-Werte, aber ungünstiges Reward/Risk für Short-Trades außer bei extremen Niveaus; Divergenz wurde dort nicht getestet. [GitHub](https://github.com/toobrien/rsi). **Beleglage: keine**.
- Ein Tecnológico-de-Monterrey-Papier (9 RSI-Schwellen, Kryptos und S&P 500, Wochen-RSI(14)) stellt die Standardschwellen 30/70 in Frage. Nur über ein TradingView-Skript zitiert, Volltext nicht geprüft. **Beleglage: schwach**.

**(4) Typische Fehler.**
- Schwellen nach Chart-Optik wählen → Data Snooping.
- RSI(2) ohne Trendfilter in Trendtagen (NAS100 z. B.) traden.
- Divergenz als "Umkehrgarantie" behandeln. Die Quellen selbst sagen, Divergenz bestätigt nur veränderten Momentum, nicht eine Umkehr.
- Kosten ignorieren: bei Mean-Reversion mit kleinen Gewinnen pro Trade frisst der Spread die Strategie.

---

### 4.2 Stochastik (Lane, Fast/Slow)

**(1) Funktion.**
- Fast: `%K = (C − LL_n) / (HH_n − LL_n) · 100` (LL/HH = tiefstes Tief / höchstes Hoch über n Perioden)
- `%D = SMA_3(%K)` (Signalline). Slow Stochastik glättet %K zusätzlich mit SMA_3.
- Standard: 14, 3, 3. Überkauft 80, überverkauft 20.

**(2) Intraday-Eignung.** Wie RSI: Mean-Reversion-Filter im Seitwärtsmarkt, schlecht im Trend. Die %K/%D-Kreuzung erzeugt mehr Signale als der Schwellenwert allein; für 3–4 h Haltedauer zu viele Fehlsignale ohne Filter.

**(3) Belege.**
- Ich habe keine peer-reviewte Studie zu Stochastik-Regeln auf Intraday-Daten gefunden. Die Suche nach Lukac, Brorsen & Irwin (1988) fand nur Zusammenfassungen; ob Stochastik-Regeln darin waren, ist nicht bestätigt. Park & Irwin (2007) (Abschnitt 2) decken Oszillatoren allgemein ab, ohne Einzelbefund zur Stochastik, den ich hier zitieren könnte.
- **Beleglage: keine** (für den Intraday-Einsatz). Allgemein ist die Technik Teil der Park/Irwin-Übersicht, mit den dortigen Vorbehalten.

**(4) Typische Fehler.**
- Kreuzungssignale in Trends ohne Trendfilter.
- Schwellen optimieren, bis die Rückrechnung gut aussieht.
- Verwechslung von Fast- und Slow-Variante, dadurch unterschiedliche Ergebnisse.

---

### 4.3 CCI (Commodity Channel Index, Lambert)

**(1) Funktion.**
- Typischer Preis `TP = (H + L + C)/3`
- `CCI = (TP − SMA_n(TP)) / (0,015 · MeanDev_n)`, mit MeanDev = Mittel der absoluten Abweichungen vom SMA
- Standard: n = 20; Schwellen ±100 (oder ±200 in Varianten). Der Faktor 0,015 skaliert so, dass rund 70–80 % der Werte zwischen ±100 liegen.

**(2) Intraday-Eignung.** Trendindikator wie Mean-Reversion-Filter in einem; bei Extremen zeigt er oft Trendbeginn an. Für Mean-Reversion-Einstiege nach Extrem oft zu spät. Als Trend-Stärke-Filter eher geeignet als als Einstiegs-Oszillator.

**(3) Belege.**
- Ein Nationalchengchi-Universitäts-Masterarbeit (Taiwan, NTD/USD, Tagesdaten 1993–2012) findet WMS (Williams %R) den CCI überlegen; die Arbeit ist eine Abschlussarbeit, nicht peer-reviewt. [NCCU-Thesis](https://thesis.lib.nccu.edu.tw/detail/662a2e459d56a669bbb1bbc2bdefe608/). Die Arbeit zitiert Hsu & Kuan (2005) und Taylor & Hsu (2014) zum Datenschnooping, die ich nicht geprüft habe.
- Maitah: CCI auf Agrarrohstoffen, nach Zusammenfassung positiv; Methodik nicht geprüft.
- **Beleglage: schwach** (Abschlussarbeit, Tagesdaten, Fremdwährung/Agrarrohstoffe, keine Intraday-Studie).

**(4) Typische Fehler.**
- Konstanten (0,015 und ±100) als Naturgesetze behandeln.
- Ein Oszillator, der auf Tagesbasis einen Trend anzeigt, wird intraday zum Gegentrend-Einstieg zu früh.

---

### 4.4 Williams %R (Larry Williams, 1979)

**(1) Funktion.**
- `%R = (HH_n − C) / (HH_n − LL_n) · (−100)`, Wertebereich −100 bis 0
- Standard n = 14; Überkauft bei > −20, überverkauft bei < −80 (Umkehrung des Stochastik-Schemas, mathematisch eng verwandt: %R = Stochastik − 100).

**(2) Intraday-Eignung.** Wie Stochastik. Der Vorteil ist die Einfachheit; der Nachteil ist, dass er mit der Stochastik nahezu redundant ist. Redundanz ist wichtig, weil zwei gleiche Filter nicht zwei Bestätigungen sind.

**(3) Belege.**
- Quantified Strategies (SPY, Tagesdaten): Im Test war ein sehr kurzer Lookback (2 Tage) am besten; Autor schließt "works pretty well". In-Sample-Optimierung, keine OOS-Prüfung, keine Kosten. [Quantified Strategies](https://quantifiedstrategies.substack.com/p/williams-r-trading-strategy-williams-203). **Beleglage: schwach** (Praktiker, In-Sample, Tagesdaten).
- Die NCCU-Arbeit (siehe CCI) findet WMS auf NTD/USD besser als CCI. Abschlussarbeit, Tagesdaten. **schwach**.
- Intraday: keine Studie gefunden. **keine**.

**(4) Typische Fehler.**
- Lookback 2 als "optimal" übernehmen, ohne Stabilität über Parameter zu prüfen.
- Dieselben Signale wie Stochastik doppelt zählen.

---

### 4.5 Bollinger Bands (John Bollinger)

**(1) Funktion.**
- Mitte: `SMA_20(C)`
- Oben/unten: `Mitte ± 2 · σ_20(C)` (Standardabweichung über 20 Perioden)
- Squeeze (TTM-Variante, John Carter): Bollinger innerhalb der Keltner Channels (siehe 4.6). Kompression = geringe Volatilität vor Ausbruch. Die Verbreitung dieser Variante ist groß; eine Studie mit Belegen habe ich nicht gefunden.

**(2) Intraday-Eignung.**
- Mean Reversion: Preis am Band im Seitwärtsmarkt → Rückkehr zur Mitte. Die Trefferquote hängt stark von der Regimeeinordnung ab.
- Trend: Preis "läuft am Band". Gegen das Band zu handeln ist hier das klassische Fehlerbild.
- Squeeze: als Regime-Schalter für Ausbruchs-Strategien, nicht als direkter Mean-Reversion-Filter.

**(3) Belege.**
- Lento, Gradojevic & Wright (2007), "Investment information content in Bollinger Bands?", Applied Financial Economics Letters 3(4), S. 263–267. Nach Transaktionskosten keine Mehrrendite über Buy-and-Hold; kontraristische Nutzung sei besser. Quelle: [RePEc](https://econpapers.repec.org/RePEc:taf:raflxx:v:3:y:2007:i:4:p:263-267). Nur das Abstract gelesen. **Beleglage: schwach bis mittel** (peer-reviewt, Tagesdaten, Kosten berücksichtigt, Ergebnis negativ für Trendfolge).
- Fang, Jacobsen & Qin (2017), "Popularity versus Profitability: Evidence from Bollinger Bands". Laut Zusammenfassung (TIAS, ETF.com): Profitabilität nach 1983 um rund 50 % gefallen, in den USA nach 2001 nicht mehr vorhanden; Bruttospreads sinken von 0,45 % auf 0,00 % (14 Indizes). Die Zahl "156 %" in einer Zusammenfassung ist unklar; nicht übernehmen. [TIAS-Zusammenfassung](https://www.tias.edu/en/artikelen/popularity-versus-profitability). **Beleglage: mittel** (Hinweis auf Verfall durch Publikation; nur Zusammenfassung gelesen).
- Intraday-Bollinger auf Futures: keine Studie gefunden. Die Bollinger-Originalbücher enthalten keine Zahlen.
- **Gesamt: schwach bis mittel, eher negativ für naive Band-Strategien.**

**(4) Typische Fehler.**
- Gegen das Band in Trendtagen (NAS100 bei Nachrichten).
- Die Standardabweichung in Gap-Phasen (Eröffnung) ist verzerrt.
- Ohne Kosten rechnen, obwohl Bandtreffer oft nahe am Spread liegen.

---

### 4.6 Keltner Channels (Chester Keltner, Linda Raschke/Varianten)

**(1) Funktion.**
- Mitte: `EMA_20(C)` (Varianten: SMA, andere Längen)
- Oben/unten: `Mitte ± m · ATR_n`, gängig m = 1,5 bis 2 und ATR-Länge 10 oder 20. Die Varianten sind nicht einheitlich; Dokumentation von Indikator-Anbietern, kein Standard mit Quelle.

**(2) Intraday-Eignung.** ATR-basierte Bänder reagieren auf Gaps und große Ranges, was für Futures/CFD mit Overnight- und Nachrichten-Gaps wichtig ist. Als Trendband (Ausbruch über Kanal) oft robuster als Bollinger; als Mean-Reversion-Band ähnlich unscharf.

**(3) Belege.**
- Keine peer-reviewte Studie gefunden. Eine Studie zu Keltner vs. Bollinger Squeeze auf Intraday-Futures existiert in meiner Suche nicht. Die Quellen sind Indikator-Anbieter. **Beleglage: keine**.

**(4) Typische Fehler.**
- Multiplikator und Länge an Charts anpassen, bis es passt.
- Keltner-Kanal als Stop-Ersatz verwenden, ohne den Abstand auf Haltedauer abzustimmen (siehe Abschnitt 5).

---

### 4.7 Squeeze (Bollinger innerhalb Keltner)

**(1) Funktion.** Squeeze an = Bollinger(20, 2) liegt vollständig innerhalb Keltner(20, 1,5 ATR). Squeeze-Ende = Bollinger verlässt Keltner. Richtung oft über Momentum (Linienregression) bestimmt. Die Parameter (20/2, 20/1,5) sind Praxiskonvention.

**(2) Intraday-Eignung.** Kompression gefolgt von Ausbruch = Trend-Signal, nicht Mean-Reversion. Für 3–4 h Haltedauer plausibel als Ausbruchsfilter, aber gegen die Mean-Reversion-Idee entgegengesetzt. Im Projekt getrennt testen.

**(3) Belege.**
- Keine peer-reviewte Studie gefunden. Eine Quelle beschreibt eine Squeeze-Strategie auf 5-Min-Charts als Vendor-Behauptung ("erfasst Intraday-Konsolidierungen"), ohne Test. **Beleglage: keine**.

**(4) Typische Fehler.**
- Ausbruchsrichtung über Momentum-Oszillator bestimmen, der seinerseits parameterabhängig ist.
- Squeeze-Dauer ignorieren: lange Kompression auf 5 Min ist nicht gleich lange auf Tagesbasis.

---

### 4.8 ATR (Average True Range, Wilder 1978)

**(1) Funktion.**
- `TR = max(H − L, |H − C_(t−1)|, |L − C_(t−1)|)`
- `ATR_n` = Wilder-Glättung von TR; Standard n = 14.
- Misst absolute Schwankung, nicht Richtung.

**(2) Intraday-Eignung.** Am wichtigsten Indikator für Stop-Distanz und Positionsgröße (siehe Abschnitt 5). Für Regime-Filter nutzbar (ATR-Perzentil über Lookback).

**(3) Belege.**
- Zarattini, Barbon & Aziz (SSRN 4729284, 2024), "A Profitable Day Trading Strategy For The U.S. Equity Market": Opening-Range-Breakout auf 5-Minuten-Daten. Stop-Distanz ATR-basiert (laut Zusammenfassung 14-Tage-ATR, eine Quelle nennt "10 % ATR", was ungewöhnlich ist und nicht bestätigt ist). Positionsgröße: Stop-Verlust = 1 % des eingesetzten Kapitals, max. 4× Hebel. Die Aufstellung ist nicht als Mean-Reversion, sondern als Ausbruch. Quelle: [SSRN 4729284](https://papers.ssrn.com/abstract=4729284) (Volltext nicht geprüft), [Zusammenfassung der Vorgängerstudie](https://papers.ssrn.com/abstract=4416622). Eine unabhängige Replikation auf fünf Index-CFDs fand laut MQL5-Post die Bruttoerwartung, aber netto etwa null (Quelle: [MQL5](https://www.mql5.com/en/blogs/post/776235), nicht geprüft). **Beleglage für Sizing-Regel: mittel** (peer-reviewte? nein, SSRN-Working-Paper, aber Methode dokumentiert; Netto-Ergebnis unsicher).
- Die Optimierung von ATR-Multiplikatoren für Stops in Intraday-Strategien finde ich nicht als belegte Studie. **keine** für konkrete Multiplikatoren.

**(4) Typische Fehler.**
- ATR(14) auf 1-Min-Chart für 3–4 h Haltedauer: Stop sitzt im Rauschen des letzten Stundenteils.
- ATR auf Tageschart, aber Einstieg auf 5 Min: Stop passt nicht zum Chart.
- Positionsgröße ohne Hebel-Limit: bei engem Stop wird Hebel unbegrenzt.

---

### 4.9 Chandelier Exit (Chuck LeBeau; Elder 2002)

**(1) Funktion.**
- Long-Stop = `HH_n − m · ATR_n`; Short-Stop = `LL_n + m · ATR_n`.
- Standard: n = 22, m = 3 (laut LuxAlgo/WallStreetMojo; LeBeau-Original nutzt Hoch seit Einstieg statt rollendem n-Bar-Hoch).
- Der Stop kann sich nur in Trendrichtung bewegen (in der Standardversion mit Hoch seit Einstieg). Im Rolling-Modus kann er sinken, was Sicherheit verletzen kann.

**(2) Intraday-Eignung.** Geeignet als Trailing-Exit für Trendfolge (Ausstieg in Haltedauer-Strategie). Für Mean-Reversion-Trades mit fixem Ziel eher ungeeignet, weil die Mean-Reversion-Idee ein Ziel auf der Mitte vorgibt.

**(3) Belege.**
- Keine formale Studie gefunden. Die Quellen sind Bücher (LeBeau/Lucas 1992, Elder 2002) und Indikator-Dokumentation; keine Zahlen. **Beleglage: keine**.
- Hinweis: Der Stop bewegt sich nicht mit ATR-Ausdehnung ohne neues Extrem. In Stress-Phasen (Gaps, Nachrichten) kann er zu weit sein.

**(4) Typische Fehler.**
- Rolling-Variante mit Hoch-seit-Einstieg verwechseln.
- 22/3 auf 5-Min-Charts übernehmen, ohne Haltedauer-Abgleich.

---

### 4.10 Volatilitäts-Regime-Filter

**(1) Funktion.** Typische Umsetzungen:
- ATR-Perzentil: aktuelles ATR_n im Verhältnis zum letzten N Balken (z. B. 100 Balken), Einteilung in niedrig/mittel/hoch (z. B. <30 %, 30–70 %, >70 %).
- Fast/Slow-ATR-Verhältnis (z. B. ATR(5)/ATR(50)), normiert per Z-Score (in TradingView-Skripten als "VoVix" verbreitet, ohne Studie).
- Realisierte Varianz über Tagesfenster (akademischer Ansatz, s. u.).

**(2) Intraday-Eignung.** Sinnvoll als Schalter: Mean-Reversion nur in mittlerer oder niedriger Volatilität, Ausbruch nur bei hoher. Die Perzentil-Länge muss für Intraday kürzer sein als auf Tagesbasis (eine Praxisquelle empfiehlt dies, ohne Test).

**(3) Belege.**
- Moreira & Muir (2017), "Volatility-Managed Portfolios", Journal of Finance 72(4), S. 1611–1644, DOI 10.1111/jofi.12513. Gewichtung monatlicher Renditen mit dem Kehrwert der Vormonatsvarianz; höhere Sharpe-Ratios und Alphas über Faktoren hinweg. **Nur Monatsdaten, keine Intraday-Prüfung.** Quelle: [NBER WP 22208](https://www.nber.org/papers/w22208). **Beleglage: mittel** für das Prinzip auf Monatsbasis, **keine** für Intraday.
- Gao et al. (2018): Intraday-Momentum stärker an volatilen Tagen (Abschnitt 3). Impliziert, dass Mean-Reversion-Einstiege an hohen Vola-Tagen riskanter sind. Das ist ein Hinweis, kein direkter Test.
- TradingView-Skripte (ATR-Perzentil, VoVix): unbelegt.

**(4) Typische Fehler.**
- Perzentil-Schwellen aus Tagesdaten übernehmen.
- Regime auf Basis desselben Daten-Sets wählen wie die Strategie-Auswertung (Overfitting).
- Volatilität als Richtung deuten; ATR ist nicht richtungsabhängig.

---

## 5. ATR für Stop-Loss und Positionsgröße bei 3–4 h Haltedauer

**Grundsatz.** Keine Studie liefert gesicherte Multiplikatoren. Die folgenden Werte sind Praxiskonventionen. Sie werden im Projekt per Walk-Forward kalibriert.

**Schritt 1: ATR-Basis.** ATR(14) auf dem Handelschart (5 oder 15 min). Ergänzend ATR(14) auf 1-h-Chart prüfen, weil dieser etwa die Haltedauer abdeckt. Bei 3–4 h Haltedauer ist der 15-min-ATR(14) (≈ 3,5 h Lookback) eine sinnvolle Länge, der 5-min-ATR(14) (≈ 70 min) eher zu kurz.

**Schritt 2: Stop-Distanz.**
- Stop = Einstieg ± k · ATR
- Praxiskonventionen: k = 1,5 (eng, mehr Stopps), k = 2,0 (häufig genutzt), k = 2,5–3,0 (weit, weniger Stopps, aber größerer Verlust pro Trade). Chandelier-Standard ist 3 ATR (22 Balken), siehe 4.9.
- Ohne Test: k = 2,0 als Startwert. Prüfung über Stop-Trefferquote und Erwartungswert pro Trade in R-Einheiten.

**Schritt 3: Positionsgröße (Risikobasiert).**
- `Größe = (Kapital · r) / (k · ATR · Punktwert)`, r = Risiko pro Trade
- Praxiskonvention: r = 0,5 % bis 1 %. Zarattini et al. nutzen 1 % (laut Zusammenfassung) plus ein Hebel-Limit von 4× (Hebel-Limit im Projekt ebenfalls setzen).
- Die CFD-Schnittstelle muss Mindestgröße und Kontraktgröße berücksichtigen; bei kleinen Konten verschiebt sich das Risiko.

**Schritt 4: Haltedauer-Abgleich.**
- Zeitstopp: nach 3–4 h schließen, egal ob Stop oder Ziel. Das folgt aus der Haltedauer-Vorgabe und ist nicht durch Studien belegt.
- Kosten: Stop-Distanz muss mindestens ein Vielfaches des Spreads sein, sonst frisst der Spread das Ergebnis. Die Spreads sind in dieser Recherche nicht quantifiziert.

**Typische Fehler (ATR-Bereich):** siehe 4.8.

---

## 6. Übersicht (Tabelle)

| Indikator | Zweck | Beste Einstellung intraday (Praxis, nicht belegt) | Beleglage |
|---|---|---|---|
| RSI(2) (Connors) | Mean-Reversion-Einstieg in Seitwärts | n = 2; 10/90; nur mit Trendfilter (SMA(200)/Regime). Auf Tagesbars getestet, intraday ungetestet | schwach (Praktiker, Tagesdaten) |
| RSI(14) Divergenz | Momentum-Wechsel bestätigen | n = 14, Pivot-Lookback frei; nicht als eigener Signalgeber | keine |
| Stochastik | Mean-Reversion-Filter | 14/3/3; nur mit Regime-Filter | keine (intraday) |
| CCI | Trend-Stärke, Extrem | n = 20; ±100; eher als Trendfilter | schwach (Abschlussarbeit, Tagesdaten) |
| Williams %R | Überkauft/überverkauft | n = 14 (Lookback 2 nur In-Sample); -20/-80 | schwach (In-Sample, Tagesdaten) |
| Bollinger Bands | Mean-Reversion am Band, Trend-Schutz | 20/2; nur im Seitwärtsregime; gegen Trendbänder nicht traden | schwach bis mittel (Lento 2007 negativ nach Kosten; Fang et al. Verfall) |
| Keltner Channels | Trendband, ATR-basierte Breite | EMA20 ± 1,5–2 ATR(10/20) (Varianten) | keine |
| Squeeze (BB in KC) | Kompression → Ausbruch | 20/2 vs. 20/1,5; als Ausbruchsfilter getrennt testen | keine |
| ATR(14) | Stop-Distanz, Positionsgröße | 14 auf 15-min-Chart; Stop 1,5–2,5 ATR; Risiko 0,5–1 % | mittel für Sizing-Prinzip (SSRN, Zarattini), keine für Multiplikatoren |
| Chandelier Exit | Trailing-Exit Trend | 22 / 3 ATR; eher für Trendfolge | keine |
| Volatilitäts-Regime | Strategie an/aus je Vola-Phase | ATR-Perzentil, Lookback 100 Balken (Start, kürzer als Daily) | mittel auf Monatsbasis (Moreira & Muir), keine intraday |

---

## 7. Offene Punkte und nächste Schritte

1. Volltexte prüfen, die bisher nur über Zusammenfassungen belegt sind: Lento et al. (2007), Fang/Jacobsen/Qin (2017), Zarattini et al. (SSRN 4729284) mit Kostenmodell, Marshall/Cahan/Cahan (2008) Tabellen, Baltussen et al. (2021).
2. Suche nach peer-reviewten Intraday-Studien zu RSI/Stochastik auf Index-Futures (SSRN, Google Scholar), da der Such-Index keine wissenschaftlichen Datenbanken abdeckt.
3. Hypothesen vor dem Test festlegen (Projekt-Regel 3): z. B. "RSI(2)-Extrem mit Trendfilter bringt nach Kosten (Spread + Slippage, Eröffnungskurs-Ausführung) einen Erwartungswert > 0 OOS auf NAS100 15-min". Abbruchkriterium: DSR < 0,95 oder negativer Netto-Erwartungswert.
4. Zufalls-Benchmark und Buy-and-Hold-Konkurrent als Pflichtvergleich (Projekt-Regel 4).
5. Gao et al. (2018) als Referenz nutzen: Nicht-Oszillator-Signale (erste Stunde → letzte Stunde) testen, da sie der einzige Befund mit JFE-Qualität sind, der Intraday-Struktur beschreibt.

---

## 8. Quellen (Auswahl, mit Link)

1. Marshall, Cahan & Cahan (2008), Journal of Empirical Finance 15(2): https://ideas.repec.org/a/eee/empfin/v15y2008i2p199-210.html
2. Gao, Han, Li & Zhou (2018), Journal of Financial Economics 129(2): https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
3. Park & Irwin (2007), Journal of Economic Surveys 21(4): https://econpapers.repec.org/RePEc:bla:jecsur:v:21:y:2007:i:4:p:786-826
4. Harvey, Liu & Zhu (2016), Review of Financial Studies 29(1): https://nber.org/papers/w20592
5. Bailey & López de Prado (2014), Journal of Portfolio Management 40(5): https://papers.ssrn.com/abstract=2460551
6. Lento, Gradojevic & Wright (2007), Applied Financial Economics Letters 3(4): https://econpapers.repec.org/RePEc:taf:raflxx:v:3:y:2007:i:4:p:263-267
7. Fang, Jacobsen & Qin (2017), "Popularity versus Profitability": https://www.tias.edu/en/artikelen/popularity-versus-profitability (Zusammenfassung)
8. Lo, Mamaysky & Wang (2000), Journal of Finance 55(4): https://www.nber.org/papers/w7613
9. Brock, Lakonishok & LeBaron (1992), Journal of Finance 47(5): https://econpapers.repec.org/RePEc:bla:jfinan:v:47:y:1992:i:5:p:1731-64
10. Moreira & Muir (2017), Journal of Finance 72(4): https://www.nber.org/papers/w22208
11. Lehmann (1990), Quarterly Journal of Economics 105(1): https://www.nber.org/papers/w2533
12. Zarattini, Barbon & Aziz, SSRN 4729284 (2024/2025): https://papers.ssrn.com/abstract=4729284
13. Connors-RSI(2)-Praxisbacktests: https://quantifiedstrategies.substack.com/p/rsi-mean-reversion-trading-strategy , https://backtest.substack.com/p/the-2-period-rsi-a-simple-system
14. Williams %R Praxisbacktest: https://quantifiedstrategies.substack.com/p/williams-r-trading-strategy-williams-203
15. NCCU-Abschlussarbeit (CCI vs. WMS): https://thesis.lib.nccu.edu.tw/detail/662a2e459d56a669bbb1bbc2bdefe608/
16. Chandelier-Exit-Dokumentation: https://www.luxalgo.com/library/concept/chandelier-stop/

Hinweis zur Quellenlage: Viele Links sind Zusammenfassungen oder Indikator-Anbieter-Seiten; Volltexte wurden nicht überall geöffnet. Angaben, die nur aus Zusammenfassungen stammen, sind im Text entsprechend markiert.
