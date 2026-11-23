# R6 - Tageszeit und Intraday-Momentum: Was gilt für Trades zwischen 30 Min nach Open und 3 h vor Schluss, Haltedauer 3-4 h?

Stand: 2026-11-06. Recherche per Websuche, zwei Volltexte lokal gelesen (Gao et al., Baltussen et al.), ein weiterer (Breedon/Ranaldo, Mittnik et al.) ebenfalls. Alle Zahlen stammen aus den genannten Quellen. Eigene Rechnungen sind als "eigene Rechnung" markiert. Keine Anlageberatung.

**Kennzeichnung der Quellenlage**
- [VOLLTEXT] = Volltext (PDF) von mir gelesen. Tabellen im PDF-Text waren teils verrutscht; dann stützen sich Zahlen auf den Fließtext.
- [ABSTRACT] = nur Abstract/Katalogeintrag gesehen.
- [SEKUNDÄR] = Zusammenfassung Dritter (Blog, Datenbank, KI-Abruf einer Seite), nicht am Original geprüft.
- [PRAXIS] = Praktiker-Auswertung ohne Peer-Review.

**Beleg-Stufen:** stark = mehrere unabhängige, begutachtete Studien, Out-of-Sample; schwach = eine Studie, nur Abstract/Sekundärquelle, alt oder nur vor Kosten; keine = nichts Belastbares gefunden.

---

## 0. Kurzfazit

1. Der einzige gut belegte Tageszeit-Effekt auf Indexniveau betrifft die **letzte halbe Stunde** (Gao et al. 2018; Baltussen et al. 2021): Die Rendite vom Vortagesschluss bis kurz vor Schluss sagt die letzte halbe Stunde voraus. Er ist klein (R² 1,5 bis 2,9 %) und wurde von beiden Papieren **nicht** für die Mitte des Tages getestet.
2. Ob die erste halbe Stunde die **Mitte** des Tages vorhersagt (unser Haltefenster), wird in keiner gefundenen Studie gezeigt. Gao et al. prüfen die Halbstunden 2 bis 11 nur als Prädiktoren für die letzte halbe Stunde, nicht als Ziel. **Die "Tagesrichtung" hat für 3-4-h-Trades keinen direkten Beleg.**
3. Heston/Korajczyk/Sadka (gleiche Halbstunde an Vortagen) gilt für Einzelaktien im Querschnitt, ist nach Spreads negativ und überträgt sich laut Baltussen et al. **nicht** auf Index-Futures (Koeffizient auf Vortag negativ). Nicht verwenden.
4. Für Gold und EURUSD ist der Intraday-Momentum-Effekt in Gao et al. praktisch null. Ein Tageszeit-Muster bei EURUSD (Euro-Sitzung schwächer, US-Sitzung stärker) existiert in Daten 1997-2007 und war dort nach Kosten profitabel (Sharpe 0,9 bis 1,3), ist aber alt und seither nicht von mir geprüft.
5. Für Lückenschluss (Gap Fill), Wochentage und FOMC/CPI gibt es keine belastbare Evidenz für unseren Horizont. Der Pre-FOMC-Drift ist laut Kurov et al. nach 2015 praktisch verschwunden.
6. **Code-Befund:** Mit den Standardwerten (Mittagsflaute AN plus "3 h bis Schluss") erlaubt der Indikator im US-Preset neue Trades nur ca. 10:00 bis 11:30 New York. Er hält also nie in die letzte halbe Stunde, den einzigen belegten Effekt (siehe Abschnitt 1).

---

## 1. Was der Indikator mit den Standardwerten wirklich zulässt (Code-Befund)

Quelle: `deploy/tradingview/Intraday_Guide_v3.pine`, Zeilen 52-61, 168-177, 343-380, 392-393. Gerechnet aus den Standardwerten, nicht im Chart getestet.

| Preset | Session | OR | Mittagsflaute (Min nach Open) | "Mind. 180 Min bis Schluss" | Erlaubte Signal-Fenster (Ortszeit) |
|---|---|---|---|---|---|
| US-Indizes | 09:30-16:00 NY | 30 | 120-240 = 11:30-13:30 | Signal-Balken bis ca. 13:00 | **ca. 10:00-11:30** (kein Nachmittag) |
| DAX | 09:00-17:30 Berlin | 30 | 180-300 = 12:00-14:00 | bis ca. 14:30 | 09:30-12:00 und 14:00-14:30 |
| London (Gold, EURUSD) | 08:00-16:30 London | 30 | 210-300 = 11:30-13:00 | bis ca. 13:30 | 08:30-11:30 und 13:00-13:30 |

Folgen:
- US: Die Mittagsflaute (bis 13:30) endet nach dem Zeitlimit (13:00). Zusammen blockieren beide Regeln den ganzen Nachmittag. Mit Zeitstopp 240 Min enden Trades spätestens 15:30 NY. Die letzte halbe Stunde (15:30-16:00) wird nie gehalten.
- DAX: Die Trades von 14:00-14:30 laufen über die US-Eröffnung (15:30 Berlin) und werden vor Schluss glattgestellt.
- London: Die Trades von 13:00-13:30 London starten kurz vor 08:30 NY (US-Datenzeit).
- Die Tagesrichtung ist als Rendite von Vortagesschluss bis Ende der Opening Range definiert (Zeile 343-345). Das entspricht bei OR = 30 Min exakt der "ersten halben Stunde" von Gao et al.

---

## 2. Befunde je Thema

### (1) Gao, Han, Li, Zhou: Erste halbe Stunde sagt letzte halbe Stunde voraus

- **Quelle:** Gao, Han, Li, Zhou (2018), "Market intraday momentum", Journal of Financial Economics 129(2), 394-414. https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414 [ABSTRACT]
- **Gelesen:** Arbeitspapier-Version (Dezember 2015, "Intraday Momentum: The First Half-Hour Return Predicts the Last Half-Hour Return") als [VOLLTEXT]: https://c.mql5.com/forextsd/forum/173/intraday_momentum_-_the_first_half-hour_return_predicts_the_last_half-hour_return.pdf (Kopie auf Forex-Forum). Die Zahlen der Zeitschriftenfassung können leicht abweichen.
- **Daten:** SPY, TAQ, 01.02.1993-31.12.2013. 13 Halbstunden pro Tag. Die erste Halbstunde misst vom Vortagesschluss bis 10:00 ET. Außerdem zehn weitere ETFs und die Futures FTSE 100 und Euro Stoxx 50 (ab Juli 2003).
- **Kernzahlen (alle aus dem Arbeitspapier):**
  - Erste Halbstunde sagt letzte vorher: Steigung 6,94 (Faktor 100), R² 1,6 % (in-sample). Zwölfte Halbstunde allein R² 1,1 %, beide zusammen 2,6 %.
  - Out-of-sample R²: 1,2 % (erste), 0,7 % (zwölfte), 1,8 % (beide).
  - Ohne Krisenzeit (Dez 2007-Jun 2009) nur noch R² 0,8 % für die erste Halbstunde. In der Krise 4,1 %.
  - Abhängig von Volatilität der ersten Halbstunde (Terzile, beide Prädiktoren): R² 0,6 % (niedrig, Koeffizient nicht signifikant), 1,0 % (mittel), 3,3 % (hoch).
  - Out-of-sample Timing-Strategie (Long/Short in der letzten halben Stunde nach Vorzeichen der ersten): Jahresrendite 0,54 % (t 0,43) im niedrigen, 4,75 % (t 2,27) im mittleren, 14,73 % (t 3,80) im hohen Volatilitäts-Terzil.
  - Gesamtstichprobe: 6,67 % p.a., Std 6,19 %, Sharpe 1,08, gegenüber 0,29 bei Buy-and-Hold.
  - **Nach Kosten (Geld-Brief-Spanne um 15:30, Kommission ignoriert):** Nach 2001 sinkt die Rendite um 2,47 Punkte auf 4,46 % p.a. (Sharpe 0,73). Ab 2005: 6,52 % netto gegenüber 7,96 % brutto.
  - Nachrichtentage (R² für r1 + r12): Michigan-Sentiment 5,5 % gegenüber 2,6 % ohne Termin; FOMC-Protokoll 11,0 % gegenüber 2,5 %. Der Text nennt 20,04 % p.a. für die FOMC-Tage (die Tabelle im PDF-Text ist dazu nicht eindeutig lesbar). Es handelt sich um das Protokoll (14:15 ET), nicht die Zinsentscheidung, also wenige Tage mit niedriger Signifikanz (t 2,35 für r1).
- **Zur Frage "sagt die erste Halbstunde auch die Mitte des Tages voraus?":** Das Papier berichtet **nur**, dass die Halbstunden 2 bis 11 die letzte Halbstunde nicht konsistent vorhersagen (Internet-Anhang, Tabellen IA.1/IA.2, Anhang nicht gelesen; Aussage steht im Haupttext). Ob die erste Halbstunde die Halbstunden 2-12 vorhersagt, wird nicht berichtet. **Kein Beleg.**
- **Wochentage:** nicht getestet.
- **Replikation [SEKUNDÄR]:** CXO Advisory (Aug 2012-Mai 2014, 441 Tage): Korrelation 0,12, R² 1,4 %. Der Effekt hängt an den extremen Dezilen der ersten Halbstunde. Deren Folgerenditen sind für die meisten Anleger nach Reibung zu klein; Data-Snooping-Gefahr bei vielen getesteten Segmenten. https://www.cxoadvisory.com/?p=25481
- **Nach Kosten?** Teilweise (nur Spread, nur SPY, Kommission ignoriert). Sharpe 0,73 bis 1,00.
- **Folge:** Die Existenz ist belegt, aber für die letzte halbe Stunde, und die Stärke steckt in Tagen mit hoher Volatilität der Eröffnung. Ein reines Vorzeichen-Filter ohne Größenschwelle nutzt den Effekt schlecht.

### (2) Baltussen, Da, Lammers, Martens: Hedging-Nachfrage und Intraday-Momentum

- **Quelle:** Baltussen, Da, Lammers, Martens (2021), "Hedging demand and market intraday momentum", Journal of Financial Economics 142(1), 377-403. https://econpapers.repec.org/RePEc:eee:jfinec:v:142:y:2021:i:1:p:377-403 ; gelesen: https://www3.nd.edu/~zda/intramom.pdf (Fassung im JFE-Layout) [VOLLTEXT, Tabellen teilweise verrutscht]
- **Daten:** über 60 Futures (17 Aktienindizes, 16 Anleihen, 21 Rohstoffe inkl. Gold, 8 Währungen), Dezember 1974 bis Mai 2020. Eigene Aufteilung des Tages: Nacht (ON), erste halbe Stunde (FH), Mitte (M: Ende FH bis 1 h vor Schluss), zweitletzte halbe Stunde (SLH), letzte halbe Stunde (LH). rROD = Rendite von Vortagesschluss bis 30 Min vor Schluss.
- **Welches Fenster ist vorhersagbar?** Nur die **letzte halbe Stunde** (rLH). Alle anderen Fenster (ON+FH, M, SLH) sind Prädiktoren, keine Ziele. Es gibt keinen Test, ob FH die Mitte vorhersagt.
- **Kernzahlen (Aktienindex-Futures, gepoolt):**
  - R² in-sample: 1,49 % (rONFH), 2,45 % (rROD). Out-of-sample R²: 2,88 % für rROD. t-Werte: rONFH 6,46, rSLH 4,82, rM 4,43, rROD 7,29 (Text; Zuordnung der Tabelle aus Beschriftung abgeleitet).
  - rROD schlägt rONFH, besonders wenn beide verschiedene Vorzeichen haben; bei Aktien-, Anleihe-, Rohstoff-Futures bleibt rONFH insignifikant, sobald rROD im Modell steht (Tabelle 3, Text).
  - Timing-Strategie nur in der letzten halben Stunde, Aktienindex-Futures, brutto: rONFH 4,21 % p.a. (Sharpe 1,07), rROD 6,86 % p.a. (Sharpe 1,73). Sharpe nach Anlageklasse (rROD): Aktien 1,73, Anleihen 1,62, Rohstoffe 1,42, Währungen 0,87 (Spanne 0,87-1,73 deckt sich mit dem Abstract).
  - Der Effekt kehrt sich in den folgenden Tagen um (Abstract).
  - Hedging-Test: Bei negativer Netto-Gamma-Position der Optionsmarktmacher ist der Effekt vorhanden und wird bei stärker negativer Position stärker (Text, Daten von SqueezeMetrics).
  - Heston et al. (siehe unten): Der Vortags-Koeffizient der letzten Halbstunde ist bei Aktienindex-Futures **negativ und signifikant**; der Effekt ist also nicht die Heston-Saisonalität (Tabelle 4, Text).
- **Nach Kosten?** **Nein.** Die Autoren rechnen ohne Kosten. Sie nennen nur: Bei einem Tick Kosten in S&P-500-Futures bleibt der Sharpe positiv (keine Zahl).
- **Eigene Rechnung:** 6,86 % p.a. / 252 Tage = ca. 2,7 Basispunkte pro Tag brutto im 1/N-Portfolio. Das ist die Größenordnung dessen, was die letzte halbe Stunde hergibt. Gegen 3-4 h Rauschen und Spread ist das ein Randeffekt, kein Einstiegssignal.
- **Folge für uns:** (a) rROD, also "Rendite von Vortagesschluss bis jetzt", ist besser belegt als die feste erste Halbstunde. (b) Ein 3-4-h-Trade, der vor ca. 12:30 NY beginnt, erreicht die letzte halbe Stunde nicht. (c) Nach dem Schluss kehrt sich der Effekt um; kein Grund, über Nacht zu halten.

### (3) Heston, Korajczyk, Sadka: Gleiche Halbstunde an Vortagen

- **Quelle:** Heston, Korajczyk, Sadka (2010), "Intraday Patterns in the Cross-Section of Stock Returns", Journal of Finance 65(4), 1369-1407. https://econpapers.repec.org/RePEc:bla:jfinan:v:65:y:2010:i:4:p:1369-1407 ; Arbeitspapier: https://ar5iv.arxiv.org/html/1005.3535 [SEKUNDÄR: Zahlen aus KI-Abruf der Arbeitspapier-Seite, nicht am Text geprüft]
- **Daten:** 1.715 NYSE-Aktien, Januar 2001 bis Dezember 2005, 13 Halbstunden pro Tag, Fama-MacBeth-Querschnitt (Marktrendite herausgerechnet).
- **Befund:** Die Rendite einer Aktie in einer Halbstunde sagt ihre Rendite in der gleichen Halbstunde an Folgetagen voraus (Lags 13, 26, ... Halbstunden, bis ca. 40 Handelstage, kleinster t-Wert in der ersten Woche 9,62). Der Effekt ist am stärksten in der ersten (über 11 Basispunkte Dezil-Spanne am Tag 1) und letzten Halbstunde (über 8), in der Mitte des Tages 1,75 Basispunkte (10:00-15:30). Für 3-4-h-Trades relevant: Die Mitte des Tages ist dort der schwächste Teil.
- **Nach Kosten?** **Nein, negativ.** Vor Kosten 5,16 Basispunkte pro Halbstunde (kleine Aktien), nach Geld-Brief-Spanne minus 23,78 Basispunkte. Die Autoren schließen: keine Gewinnchance nach Spreads.
- **Querschnitt, nicht Index:** Marktbewegungen sind herausgerechnet. Baltussen et al. finden auf Index-Ebene keinen Vortages-Effekt (negativer Koeffizient).
- **Folge:** Der Filter "gleiche Tageszeit an Vortagen" ist für Index-Trades nicht belegt. **Streichen / nicht einführen.**

### (4) Zeitreihen-Momentum Open bis Mittag, Lückenschluss, Wochentage, FOMC/CPI

- **Open bis Mittag (Zeitreihen-Momentum):** Keine begutachtete Studie gefunden, die die Rendite Open-bis-Mittag gegen Mittag-bis-Nachmittag in Index-Futures testet. Heston et al. zeigen für Aktien nur Lag-1-Umkehr (Spread-Effekt, 30 bis 60 Minuten), kein Index-Momentum. [Beleg: keine]
- **Lückenschluss / Gap-Fortsetzung:**
  - Nur Praktiker-Auswertung: S&P 500 E-mini, 15.01.2002-20.02.2004, 528 Lücken, Tageskerzen (OHLC). "Gefüllt" = Vortagesschlusskurs wird am Folgetag irgendwann berührt. 76 % gefüllt (402 von 528), Montag 65 %, Donnerstag 82 %. Lücken von 1 Punkt 93 %, von 10 Punkten 40 %. Ohne Kosten, Rollfehler nicht bereinigt, kleine Gruppen. https://mypivots.com/gapfill [PRAXIS]
  - Eine Master-Arbeit (Nova SBE, E-mini) wurde in der Suche gefunden, aber nicht geöffnet. Zahlen daraus werden nicht verwendet.
  - Gap-Fortsetzung: nichts gefunden. Die "76 %" sind wegen der Definition (Berührung irgendwann am Tag) kein Beleg für einen handelbaren Rückläufer innerhalb von 3-4 h. [Beleg: keine]
- **Wochentage:** Nur die Praktiker-Auswertung oben (Montag 65 % gegenüber 77 bis 82 % an anderen Tagen, nur für Lückenschluss). Keine begutachtete Studie für Intraday-Richtung nach Wochentag gefunden. [Beleg: keine]
- **FOMC / CPI:**
  - Gao et al.: Momentum-Stärke steigt an Tagen mit CPI-, GDP-, Michigan- und FOMC-Protokoll-Terminen (siehe oben). Wenige Tage, Zeitraum bis 2013. [Beleg: schwach]
  - Pre-FOMC-Drift: Lucca & Moench (2015), Journal of Finance 70(1), 329-371, https://econpapers.repec.org/RePEc:bla:jfinan:v:70:y:2015:i:1:p:329-371 : Der S&P 500 steigt in den 24 Stunden vor FOMC-Terminen. Zahlen sind widersprüchlich: eine Sekundärquelle (VoxEU) nennt 49 Basispunkte, ein NBER-Entwurf 20 Basispunkte. [ABSTRACT/SEKUNDÄR]
  - Kurov, Wolfe, Gilbert (2021), Finance Research Letters 40, 101781: Der Drift ist nach 2015 praktisch verschwunden, mit und ohne Pressekonferenz (Stichprobe bis Dezember 2019). https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html [ABSTRACT]
  - Der Drift endet zur Ankündigung. Er stützt keinen Einstieg im Fenster 30 Min nach Open bis 3 h vor Schluss. [Beleg: keine]
- **Folge:** Keine Lücken-, Wochentags- oder FOMC-Regel einführen. Die Sperre um Termine bleibt eine reine Risiko-Regel.

### (5) DAX / Euro Stoxx um die US-Eröffnung 15:30 MEZ

- **Gao et al. (2018), Futures:** FTSE-100- und Euro-Stoxx-50-Futures, Juli 2003 bis Oktober 2015, "erste Halbstunde" nach Volumenspitze definiert (FT 08:30 und XX 09:20 Ortszeit), nicht der DAX. FT: in-sample R² 1,90 %, out-of-sample 1,87 %, Timing 1,84 % p.a., Sharpe 0,43. XX: Timing mit r1 2,47 % p.a., Sharpe 0,49 (r1 + r17: 3,03 %, Sharpe 0,61). Schwächer als in den USA; die Autoren verweisen auf wechselnde Handelszeiten. [VOLLTEXT, Arbeitspapier]
- **Baltussen et al. (2021):** DAX-Futures (Handelszeit laut Tabelle 1 im PDF-Text verrutscht, nicht eindeutig) und Euro-Stoxx-50-Futures sind in den 17 Aktienindex-Futures enthalten. Einzelzahlen je Markt nicht gelesen. [VOLLTEXT, nur Pool]
- **Li, Sakkas, Urquhart (2022), "Intraday time series momentum: Global evidence and links to market characteristics", Journal of Financial Markets 57, 100619:** 16 entwickelte Märkte; Effekt wirtschaftlich relevant und signifikant "in den meisten Ländern", stärker bei geringer Liquidität, hoher Volatilität und diskreten Nachrichten. Eine Suchzusammenfassung nennt 12 von 16 Märkten (Märkteliste und DAX nicht verifiziert). https://ideas.repec.org/a/eee/finmar/v57y2022ics138641812100001x.html [ABSTRACT/SEKUNDÄR]
- **US-Daten um 14:30 MEZ (08:30 ET):** Mittnik, Robinzonov, Wohlrabe (2013), "Was bewegt den DAX?", ifo Schnelldienst 23, https://www.ifo.de/DocDL/ifosd_2013_23_4.pdf [VOLLTEXT des Aufsatzes]. DAX-Minutendaten 02.01.1997-28.12.2006, 64 Meldungen (53 US, 6 Deutschland, 5 Euroraum), die meisten US-Meldungen um 14:30 deutscher Zeit. 42 von 64 haben in der ersten Minute einen signifikanten Niveau-Effekt (37 von 53 US). In den Minuten 2, 3, 4 sind es nur noch 11, 8 und 5. 20 von 64 haben nach 10 Minuten einen kumulierten, 26 einen dauerhaften Effekt. Die Volatilität springt nach der Meldung und klingt schnell ab. Ein Beispiel: eine Standardabweichung Überraschung beim ifo-Index hebt den DAX in der ersten Minute um 0,06 Prozentpunkte. Nach Kosten: nicht anwendbar (Ereignisstudie).
- **15:30 MEZ (US-Cash-Open) selbst:** Keine Studie gefunden, die ein Richtungsmuster am DAX um 15:30 MEZ belegt. R4 erwähnt eine Volatilitätsstudie mit zwei Höckern um 14:30 und 15:30 MEZ, Quelle dort nicht vollständig gelesen; hier übernommen und **nicht verifiziert**.
- **Praxis-Hinweis (Allgemeinwissen, nicht aus einer Quelle):** US und Europa stellen die Sommerzeit an verschiedenen Tagen um. An wenigen Wochen im Jahr fällt die US-Eröffnung deshalb nicht auf 15:30 Berlin, sondern auf 14:30. Das Preset DAX sollte die US-Zeit in New York-Zeit führen, nicht in Berliner Zeit. Aktuell (Stand 06.11.2026) sind beide Regionen wieder in Winterzeit.
- **Folge:** Der DAX-Effekt ist ein Volatilitäts- und Ereignisthema, kein belegtes Richtungsmuster. Die Sperre ±15 Min um Termine ist großzügig gegenüber der gemessenen Reaktionsdauer von 1 bis 4 Minuten, aber als Ausführungsschutz in Ordnung.

### (6) Gold und EURUSD: London/NY-Überlappung und Saisonalität

- **Gao et al. (Arbeitspapier, Abschnitt 5.7):** Neun Währungspaare (Nov 2004-Dez 2014) und Gold- und Rohöl-Futures (Sep 2005-Dez 2014). In-sample R² um null, out-of-sample negativ, besonders mit r1 als einzigem Prädiktor. Gold-Futures: R² "essentially zero". "Intraday momentum does not appear to exist in currency markets or commodity futures." Die Autoren erklären das mit dem 24-Stunden-Handel ohne echten Open/Close. [VOLLTEXT, Arbeitspapier]
- **Baltussen et al. (2021):** Währungs-Futures sind der Ausnahmefall. Dort schlägt rONFH das rROD-Signal nicht (rROD Sharpe 0,87, rONFH 0,96). Rohstoffe (21 Futures, davon 5 Metalle, überwiegend Agrarprodukte) zeigen Momentum, Gold nicht einzeln ausgewiesen. Die beiden Papiere widersprechen sich also teilweise; beide arbeiten mit künstlich gesetztem "Open/Close" für 24-h-Märkte. [VOLLTEXT]
- **EURUSD Tageszeit:** Breedon & Ranaldo (2013), "Intraday Patterns in FX Returns and Order Flow", Journal of Money, Credit and Banking 45(5), 953-965. https://econpapers.repec.org/RePEc:wly:jmoncb:v:45:y:2013:i:5:p:953-965 ; gelesen: SNB-Arbeitspapier 2011-04 https://www.snb.ch/en/publications/research/working-papers/2011/working_paper_2011_04 [VOLLTEXT der Arbeitspapier-Fassung]. Daten: EBS-Transaktionen, sechs Paare, Januar 1997-Juni 2007, stündlich. Befund: Währungen werten in ihrer eigenen Handelszeit ab. EURUSD: Euro-Sitzung Mittelkurs-Rendite -0,084 (signifikant 1 %, Anteil positiver Sitzungen 0,44), US-Sitzung +0,100 (Anteil 0,53); Einheit im PDF "annualised log returns", Skalierung nicht geklärt. Einfache Strategie (Euro-Sitzung short, US-Sitzung long) **nach Spreads**: Sharpe 1,3 (Morgen short) und 0,9 (Nachmittag long) **nur bei EURUSD**; bei den anderen Paaren nicht profitabel. Die Differenz der Sitzungen bleibt 1999-2007 stabil. Zeiträume nach 2007 nicht geprüft. Sitzungszeiten (Tabelle 1 im PDF) nicht gelesen.
- **Fixing-Zeiten:** Krohn, Mueller, Whelan (2024), "Foreign Exchange Fixings and Returns around the Clock", Journal of Finance 79(1), 541-578. Der Dollar steigt vor den Fixings und fällt danach (W-Muster über den Tag), neun Währungen, 21 Jahre; Erklärung: Lagerrisiko der Händler. https://econpapers.repec.org/RePEc:bla:jfinan:v:79:y:2024:i:1:p:541-578 [ABSTRACT]. Uhrzeiten der Fixings stehen im Abstract nicht (Allgemeinwissen: WM/Reuters 16:00 London).
- **Volatilität EURUSD:** Ito & Hashimoto, NBER Working Paper 12413 (EBS, EURUSD/USDJPY): U-Form der Aktivität bei Tokio und London, nicht bei New York; Überlappungen wirken stark. https://www.nber.org/papers/w12413.pdf [ABSTRACT/SEKUNDÄR]. Eine kleine Fachzeitschrift-Notiz (Pathberiya et al., ohne vollständige Quellenangabe in der Suche) nennt die höchste EURUSD-Volatilität in der London/NY-Überlappung. Beide betreffen Volatilität, nicht Richtung. Retail-Umfragen (Traders Union) sind keine Evidenz und werden nicht verwendet.
- **Gold:** Hauptfleisch, Putniņš, Lucey (2016), Journal of Futures Markets: Preisfindung London gegenüber New York wechselt im Tagesverlauf; New Yorker Futures spielen im Durchschnitt die größere Rolle (17 Jahre Daten). [ABSTRACT]. Iwatsubo, Watkins, Xu (2018), Journal of Commodity Markets: informierter Handel überwiegt in der New Yorker Tagessitzung für Gold und Platin. [ABSTRACT/SEKUNDÄR]. Caminschi & Heaney (2014), Journal of Futures Markets 34(11), 1003-1039: erhöhtes Volumen und erhöhte Volatilität rund um das London-PM-Fixing, Information fließt vor der Veröffentlichung ab; das Fixing wurde im März 2015 durch den LBMA Gold Price ersetzt. [ABSTRACT/SEKUNDÄR]. Kein Richtungsmuster für Gold mit Nach-Kosten-Zahlen gefunden.
- **Folge:** Für Gold und EURUSD gibt es **keinen belegten Richtungs-Grund** für einen Tagesrichtungs-Filter auf Basis der ersten Halbstunde. Das London-Preset sollte ihn nicht als harte Sperre führen.

---

## 3. Mittagsflaute: Was ist belegt?

- Belegt (beschreibend): Volumen und Volatilität sind U-förmig, mittags am niedrigsten (Gao et al.: Volumen in den ersten und letzten Halbstunden ca. 15 Mio. Aktien, mittags deutlich weniger; R4: arXiv:1009.4785). Heston et al.: Vortags-Fortsetzung mittags 1,75 Basispunkte, gegenüber über 11 am Open.
- **Nicht belegt:** dass Breakout-/Rücksetzer-Trades mittags schlechter laufen. Weder Gao noch Baltussen noch Heston testen das. Die Mittagsflaute ist ein Volatilitäts-, kein Richtungsbefund.
- Mein Gedanke (Hypothese, keine Evidenz): Bei geringer Volatilität ist die ATR kleiner, ein fester Spread kostet mehr R. Das spräche für eine kostenbasierte Sperre, nicht für eine Uhrzeit.
- **Folge:** Der Sperrblock hat keinen Beleg, schadet aber in Kombination mit "3 h bis Schluss" (Abschnitt 1) durch seine Wirkung auf das Zeitfenster.

---

## 4. Rangliste: 3 konkrete, evidenzbasierte Änderungen

**1. Tagesrichtung umbauen (Evidenz: Existenz stark, Übertragbarkeit schwach)**
- Statt "Vortagesschluss bis Ende OR" die laufende Rendite "Vortagesschluss bis aktuelle Kerze" verwenden (Baltussen: rROD schlägt rONFH, besonders bei Vorzeichenkonflikt).
- Nur als Weicher-Punkt im Zählwert (cntL/cntS), nicht als harte Sperre, solange die eigene Statistik (Münzwurf-Vergleich) keinen Vorsprung für 3-4 h zeigt. Begründung: für die Mitte des Tages existiert kein Beleg.
- Größen-/Volatilitätsschwelle ergänzen: Der Effekt steckt in Tagen mit hoher Volatilität der Eröffnung (Gao: Rendite 0,54 % bei niedriger, 14,73 % bei hoher Volatilität der ersten Halbstunde, jeweils out-of-sample). Also Filter nur wirksam, wenn die OR-Spanne über dem Median der letzten 20 Sessions liegt (die Historie existiert im Code bereits).
- London-Preset (Gold, EURUSD): Standardwert "Aus", weil Gao et al. dort keinen Effekt finden und Baltussen et al. gemischte Ergebnisse liefern.

**2. Mittagsflaute-Block entschärfen und Einstiegszeit messen (Evidenz für den Block: keine)**
- `useLunch` standardmäßig AUS, oder Mittagsflaute nur noch als Warnung anzeigen, solange keine eigenen Zahlen vorliegen.
- Die Statistik um Einstiegszeit-Gruppen (z. B. 30-Min-Eimer) mit Netto-R und Anzahl ergänzen, damit die Sperre aus eigenen Daten entschieden wird.
- Dokumentieren, dass Mittagsflaute und "3 h bis Schluss" im US-Preset zusammen den Nachmittag sperren. Das ist derzeit nirgends sichtbar.
- Optional: ein Modus "Schlussfenster", der Trades mit Richtung gleich rROD bis ca. 15:50 NY halten darf. Der Effekt dort ist klein (eigene Rechnung: ca. 2,7 Basispunkte pro Tag brutto); nur als Option, nie als Standard.

**3. Kosten realistisch ansetzen (Evidenz: stark)**
- `costPts` steht auf 0,0. Alle gelesenen Quellen zeigen, dass Kosten den Befund fressen: Gao (Sharpe 1,08 brutto, 0,73 nach Spread), Heston et al. (plus 5,16, minus 23,78 Basispunkte), Baltussen (nur bei einem Tick positiv), Breedon/Ranaldo (nur EURUSD überlebt Spreads).
- Standardwert je Preset ungleich null setzen (Nick trägt die echten Zahlen seiner Prop-Firma ein) und Netto-R in der Statistik zur Überschrift machen. So wird kein Setup besser dargestellt als der Beleg es trägt.

---

## 5. Was ich NICHT finden oder prüfen konnte

- Direkter Test "erste Halbstunde sagt Halbstunden 2-12 voraus" (nur Prädiktoren für die letzte Halbstunde berichtet).
- Zeitreihen-Momentum Open bis Mittag in Index-Futures; Lücken-Fortsetzung; Wochentagseffekte für Index-Futures (begutachtet).
- Richtungsmuster des DAX um 15:30 MEZ; einzelne DAX-Zahlen in Baltussen et al.; Märkteliste und Zahlen von Li/Sakkas/Urquhart.
- Tests nach 2020, insbesondere Einfluss von 0DTE-Optionen. Gefundene Hinweise (Quantpedia-Zusammenfassung, Princeton-Abschlussarbeit 2026) widersprechen sich und wurden nicht an den Originalen geprüft.
- Gold: Tageszeit-Richtungsmuster mit Kosten; EURUSD nach 2007.
- Zeitschriftenfassung von Gao et al. (gelesen: Arbeitspapier 12/2015); Internet-Anhang Tabellen IA.1/IA.2.
- Nova-SBE-Masterarbeit zum Gap-Fill (Zugriff scheiterte durch Bot-Schutz).

---

## 6. Abschlusstabelle

| Befund | Beleg (stark/schwach/keine) | Folge für den Indikator |
|---|---|---|
| Erste Halbstunde (Vortagesschluss bis 10:00) sagt letzte Halbstunde voraus, R² 1,6 %, out-of-sample 1,2 % (SPY 1993-2013) | stark für Existenz (JFE, Replikation in 12 von 16 Märkten laut Sekundärquelle); schwach für Nutzbarkeit nach Kosten (Sharpe 1,08 brutto, 0,73 nach Spread) | Tagesrichtung beibehalten, aber nicht als harte Sperre; Weicher-Punkt |
| rROD (Vortagesschluss bis 30 Min vor Schluss) sagt letzte Halbstunde besser voraus als nur erste Halbstunde (60+ Futures, 1974-2020, R² 2,45 % gegen 1,49 %) | stark (JFE), nur brutto | Tagesrichtung als laufende Rendite bis jetzt definieren |
| Die erste Halbstunde sagt die Mitte des Tages (3-4-h-Haltefenster) voraus | keine (nicht getestet) | Tagesrichtung nicht als bewiesener Filter für 3-4 h darstellen; eigene Statistik entscheidet |
| Effekt stärker bei hoher Volatilität der Eröffnung (Rendite 0,54 % gegen 14,73 % p.a.) | schwach bis mittel (eine Studie, out-of-sample nach Terzilen, SPY) | Tagesrichtung nur bei OR-Spanne über Median der letzten 20 Sessions wirksam |
| Effekt nur in der letzten halben Stunde, ca. 2,7 Basispunkte pro Tag brutto (eigene Rechnung) | stark (Existenz), schwach (Nutzbarkeit) | Optionaler Schlussfenster-Modus; Standard-Haltedauer unverändert |
| Kombination Mittagsflaute + "3 h bis Schluss" lässt im US-Preset nur ca. 10:00-11:30 zu | Code-Befund (Standardwerte) | Mittagsflaute standardmäßig aus oder Warnung; Wirkung dokumentieren |
| Mittagsflaute senkt Volumen und Volatilität; Richtungswirkung auf Breakout-Trades | schwach (nur beschreibend); keine für Richtung | Block nicht auf Evidenz stützen; Einstiegszeit-Statistik einbauen |
| Gleiche Halbstunde an Vortagen (Heston et al.) | schwach (nur Aktien, 2001-2005, nach Spread negativ); auf Index-Ebene negativ (Baltussen) | Nicht verwenden |
| Lückenschluss: 76 % der Lücken schließen sich am Folgetag (ES 2002-2004) | keine (Praktiker, nur Tageskerzen, Definition "berühren") | Keine Gap-Regel; Lücke nur anzeigen |
| Wochentagseffekte (Montag-Lücken weniger gefüllt) | keine | Keine Wochentagsregel |
| Stärkerer Intraday-Effekt an Tagen mit CPI, GDP, FOMC-Protokoll | schwach (Gao, wenige Tage, bis 2013) | Kein Sonderfall; Terminsperre als Risiko-Regel beibehalten |
| Pre-FOMC-Drift im S&P 500 | schwach (nach 2015 praktisch weg laut Kurov et al.) | Nicht verwenden |
| DAX reagiert auf US-Daten um 14:30 MEZ binnen 1-4 Minuten (42 von 64 Meldungen, 1997-2006) | schwach (alte Daten, Ereignisstudie) | Terminsperre ±15 Min ist ausreichend; Fenster nicht verlängern |
| FTSE-100- und Euro-Stoxx-50-Futures: erste Halbstunde sagt letzte voraus (R² ca. 1,9 %; Sharpe 0,43 bis 0,49) | schwach (Arbeitspapier, DAX selbst nicht getestet) | DAX-Preset nutzt Tagesrichtung nur als Weicher-Punkt |
| US-Eröffnung 15:30 MEZ als Richtungsmuster im DAX | keine | Keine Sonderregel; Zeitzone der US-Termine in New York-Zeit führen |
| Gold und Rohöl: kein Intraday-Momentum (R² ca. 0) | schwach bis mittel (eine Studie, 2005-2014; Baltussen gemischt) | London-Preset: Tagesrichtung Standard "Aus" |
| EURUSD: Euro-Sitzung schwächer, US-Sitzung stärker, Sharpe 0,9-1,3 nach Spread (1997-2007) | schwach (ein Datensatz, alt, nur Arbeitspapier gelesen) | Nur als Hinweis; keine Regel ohne eigene aktuelle Daten |
| London/NY-Überlappung: höchste EURUSD-Volatilität | schwach (Abstract/Sekundär, Volatilität, nicht Richtung) | Keine Richtungsregel; höchstens ATR-/Größen-Hinweis |
| Kosten entscheiden: Gao 6,9 auf 4,5 % p.a., Heston minus 23,8 Basispunkte, Baltussen nur bei 1 Tick positiv | stark | `costPts` nicht auf 0 lassen; Netto-R als Hauptzahl |

---

## 7. Quellenliste

1. Gao, Han, Li, Zhou (2018), JFE 129(2), 394-414. https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414 ; Arbeitspapier 12/2015: https://c.mql5.com/forextsd/forum/173/intraday_momentum_-_the_first_half-hour_return_predicts_the_last_half-hour_return.pdf
2. Baltussen, Da, Lammers, Martens (2021), JFE 142(1), 377-403. https://econpapers.repec.org/RePEc:eee:jfinec:v:142:y:2021:i:1:p:377-403 ; Text: https://www3.nd.edu/~zda/intramom.pdf
3. Heston, Korajczyk, Sadka (2010), JF 65(4), 1369-1407. https://econpapers.repec.org/RePEc:bla:jfinan:v:65:y:2010:i:4:p:1369-1407 ; https://ar5iv.arxiv.org/html/1005.3535
4. Breedon, Ranaldo (2013), JMCB 45(5), 953-965; Arbeitspapier https://www.snb.ch/en/publications/research/working-papers/2011/working_paper_2011_04
5. Li, Sakkas, Urquhart (2022), JFM 57, 100619. https://ideas.repec.org/a/eee/finmar/v57y2022ics138641812100001x.html
6. Mittnik, Robinzonov, Wohlrabe (2013), ifo Schnelldienst 23. https://www.ifo.de/DocDL/ifosd_2013_23_4.pdf
7. Lucca, Moench (2015), JF 70(1), 329-371. https://econpapers.repec.org/RePEc:bla:jfinan:v:70:y:2015:i:1:p:329-371 ; Kurov, Wolfe, Gilbert (2021), FRL 40. https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html
8. Krohn, Mueller, Whelan (2024), JF 79(1), 541-578. https://econpapers.repec.org/RePEc:bla:jfinan:v:79:y:2024:i:1:p:541-578
9. Elaut, Frömmel, Lampaert (2018), JFM 37, 35-51 (RUB/USD, Liquiditätsanbieter scheuen Übernachtpositionen; Abstract, nicht verwendet für Regeln). https://econpapers.repec.org/RePEc:eee:finmar:v:37:y:2018:i:c:p:35-51
10. CXO Advisory zu Gao et al. https://www.cxoadvisory.com/?p=25481 ; MyPivots Gap Fill https://mypivots.com/gapfill
11. Ito, Hashimoto, NBER WP 12413. https://www.nber.org/papers/w12413.pdf ; Caminschi, Heaney (2014), JFM 34(11). https://econpapers.repec.org/RePEc:wly:jfutmk:v:34:y:2014:i:11:p:1003-1039
12. Frühere Arbeiten: R1 (Abschnitt 3), R4 (Abschnitte 2, 3).
