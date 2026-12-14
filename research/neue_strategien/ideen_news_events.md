# Ideen News & Ereignisse — H-NS27 bis H-NS38

Stand 2026-12-02, Researcher "News & Ereignisse". Nur Ideen, noch NICHT in `docs/HYPOTHESEN.md` eingetragen und nichts getestet.
Vor jedem Backtest: Eintrag dort mit Datum, Erwartung, Abbruchkriterium; `N_VARIANTS` / Trial-Zähler hochsetzen (Mehrfachtest-Korrektur).
Allgemein: Signal Schluss t, Handel Eröffnung t+1; Kosten + Abgeltungssteuer; Vergleich gegen Buy&Hold und Zufalls-Placebo (gleiche Zahl Ereignisse, zufällige Tage); Ereignis-Bootstrap statt Tage-Bootstrap; Abnormalrendite gegen Ken-French-Faktoren (Mkt, SMB, HML, MOM; Ken French ist aus der Cloud erreichbar).
Nicht doppelt: H-AA1–8, H28, VRP, Absorptionsquote, MA12, Makro-GA, BTC-Halving.
Cloud-Hinweise (Annahme, vor Bau mit einem Probe-Download prüfen): Yahoo und Ken French gehen; sec.gov geht meist (Pflicht: User-Agent-Header, max. 10 Anfragen/s); Open-Meteo, Wikimedia und GDELT-Rohdateien sind wahrscheinlich erreichbar, aber ungeprüft; federalreserve.gov/bls.gov ungeprüft. FRED/CFTC/Shiller gesperrt, deshalb hier nicht genutzt.

### H-NS27 — Earnings-Gap-Fortsetzung (PEAD-Proxy ohne Kalender)
- Familie: News/Gewinnmeldung
- Idee/Mechanismus: Anleger reagieren auf Gewinnüberraschungen zu langsam (Anker, Aufmerksamkeitsgrenzen); der Kurs läuft nach einem großen Gap weiter. Verlierer: träge Anleger und Privatanleger, die am Gap-Tag verkaufen.
- Regel: Ereignis = Eröffnungsgap > +4 % zum Vortagesschluss UND Volumen ≥ 3x 20-Tage-Schnitt UND Schluss im oberen Drittel der Tagesspanne UND Gap-Tag fällt auf ein 8-K-Item-2.02-Datum (Gewinnmeldung). Kauf Eröffnung t+1, 20 Handelstage halten, gleichgewichtet, max. 10 Positionen. Kein Short.
- Daten: Yahoo Tagesdaten (Universum: S&P-500-Mitglieder heute, ab 2005); Gewinntermine aus SEC EDGAR 8-K Item 2.02 (Einreichdatum, `submissions`-JSON, Point-in-Time sauber). Cloud: Yahoo ja, sec.gov wahrscheinlich ja. Heutiges Universum = Überlebens-Verzerrung (Mitglieder von heute sind Gewinner von gestern).
- Erwartung & Abbruch: Brutto-Drift ca. +1–2 % über 20 Tage nach Kosten, aber PEAD ist seit 2010 in Large Caps stark geschrumpft; ehrlich eher Null. Abbruch: Abnormalrendite (FF5+MOM) nicht signifikant (Ereignis-Bootstrap p>0,05) in 2015–2026 ODER Placebo (zufällige Gap-Tage ohne 8-K) gleich gut.
- Hauptrisiko: Überlebens-Verzerrung und Look-ahead beim Gewinntermin (Meldung nach Börsenschluss: der Gap erscheint erst am Folgetag, nie dasselbe Datum mischen); Überanpassung an Schwellen (4 %, 3x), deshalb Schwellen vorab fixieren.

### H-NS28 — Pre-FOMC-Drift und Tag nach der Sitzung
- Familie: News/Zentralbank
- Idee/Mechanismus: Lucca/Moench (2015): Aktien steigen in den ~24 h vor FOMC-Entscheidungen überdurchschnittlich (Risikoprämie für Unsicherheit, ggf. Informationslecks). Verlierer: Verkäufer, die vor der Unsicherheit raus gehen.
- Regel: SPY (auch ^GSPC-Backup) long von Eröffnung Tag t-1 bis Schluss FOMC-Tag t (konservativ: Tagesdaten fangen nur einen Teil des Intraday-Drifts). Variante B vorab fixiert: Tag nach Sitzung t+1 (Open t+1 bis Close t+1), um Vol-Rückgang nach dem Termin zu testen. Entscheidungs-Überraschung grob: Änderung ^FVX am FOMC-Tag; nur beschreibend, kein Handelsfilter.
- Daten: Yahoo SPY ab 1993, ^GSPC ab 1950; FOMC-Termine: federalreserve.gov Kalender-Archiv (ab 1994, ca. 8/Jahr, vorab bekannt, daher kein PIT-Problem; Termine einmal von Hand in CSV legen, falls Seite gesperrt). Außerplanmäßige Sitzungen (2001, 2008, 2020) ausschließen oder gesondert, weil nicht vorab bekannt.
- Erwartung & Abbruch: Effekt in der Literatur nach 2015 stark abgeschwächt; ehrlich erwartet: in Tagesdaten kleiner als Kosten + Steuer, nur ca. 8 Tage im Jahr investiert. Abbruch: mittlere Rendite der Fenster minus Normalrendite nicht >0 mit Bootstrap-Konfidenz in 2015–2026, oder Nettorendite je Fenster < 2x Kosten.
- Hauptrisiko: Entdeckt und seitdem weggearbitriert; nur ca. 200 Ereignisse, Daten-Dredging bei Fensterwahl (Fenster vorab fix, keine Alternativen auf denselben Daten bestätigen).

### H-NS29 — FOMC-Zykluswoche (gerade Wochen seit Sitzung)
- Familie: News/Zentralbank
- Idee/Mechanismus: Cieslak/Morse/Vissing-Jorgensen (2019): Aktienrenditen fallen überwiegend in Wochen 0, 2, 4, 6 nach einer FOMC-Sitzung (informelle Fed-Kommunikation, Rede-Rhythmus); ungerade Wochen liefern kaum Überrendite. Verlierer: Verkäufer in geraden Wochen, ohne dass sie den Takt kennen.
- Regel: SPY nur halten in Handelswochen, deren Index (Wochen seit letzter planmäßiger Sitzung) gerade ist; sonst Cash (Zins Gratis-ETF/Tagesgeld). Wechsel Montag-Eröffnung. Signal Freitag-Schluss davor.
- Daten: Yahoo SPY/^GSPC; FOMC-Termine wie H-NS28. Vorab bekannt (kein PIT-Problem für Termine selbst; Wochenindex nur mit bekannten Sitzungen, nicht mit späteren Zusatzsitzungen rückwärts rechnen).
- Erwartung & Abbruch: Hälfte der Zeit investiert; wenn echt, ähnliche Rendite wie Buy&Hold bei halber Marktzeit. Abbruch: Rendite pro investierter Woche nicht höher als in ungeraden (Bootstrap über Sitzungszyklen, n ca. 250 Zyklen) im Zeitraum nach 2015 oder Sharpe unter Buy&Hold nach Steuern.
- Hauptrisiko: Effekt in Originalarbeit bis 2016 gefunden; Out-of-sample 2016–2026 ist der eigentliche Test. Mit Wochentakt viele Wechsel, Steuer/Kosten aber ETF-günstig.

### H-NS30 — Makro-Ankündigungstage (Arbeitsmarktbericht, CPI) als Risikoprämien-Tage
- Familie: News/Makrodaten
- Idee/Mechanismus: Savor/Wilson (2013): an Tagen mit Terminnachrichten (CPI, Arbeitsmarkt, FOMC) verdienen Aktien mehr pro Risiko, weil Anleger Ankündigungsrisiko prämienpflichtig tragen. Verlierer: Anleger, die das Ereignisrisiko meiden.
- Regel: Long SPY von Eröffnung Ankündigungstag bis Schluss (Intraday-Rendite) nur an Tagen mit NFP, CPI oder FOMC; Vergleich: gleiche Zahl zufälliger Tage. Variante vorab: nur Tage nach vorab bekannten, nicht-überraschenden Terminen, kein Surprise-Filter (Konsens nicht frei).
- Daten: Yahoo SPY ab 1993; NFP = erster Freitag (Regel mit Ausnahmen), CPI-Termine aus BLS-Veröffentlichungsarchiv (bls.gov, Cloud ungeprüft; sonst Termine von Hand erfassen). Termine sind vorab bekannt: PIT ok. Nicht FRED nutzen (gesperrt).
- Erwartung & Abbruch: Ca. 20–30 Handelstage/Jahr, Effekt in Studien ca. 0,3–0,5 %/Tag Überrendite, nach 2010 stark kleiner. Abbruch: Ereignis-Bootstrap der Intraday-Überrendite nicht >0 nach Kosten in 2012–2026 ODER nicht besser als Placebo-Tage.
- Hauptrisiko: Kostenhürde pro Handelstag bei Rundlauf; Gefahr, mehrere Ereignisarten einzeln auszuwerten (3 Arten = 3 Trials, im Zähler mitzählen).

### H-NS31 — Insider-Cluster-Käufe (SEC Form 4)
- Familie: News/Insider
- Idee/Mechanismus: Mehrere Insider kaufen am offenen Markt eigene Aktien; sie kennen Aussichten besser (Lakonishok/Lee 2001, Jeng/Metrick/Zeckhauser). Verlierer: Gegenseite im Markt, die ohne diese Information verkauft.
- Regel: Ereignis = ≥3 verschiedene Insider mit Transaktionscode P (Kauf am offenen Markt, >20.000 USD je Kauf) innerhalb von 30 Tagen, Einreichung bei SEC. Signal an Schluss des Einreichtags (Filing-Datum, nicht Handelsdatum). Kauf Eröffnung t+1, 60 Handelstage halten, gleichgewichtet, Kurs >5 USD, Marktkapitalisierung ≥ 300 Mio. USD.
- Daten: SEC "Insider Transactions Data Sets" (quartalsweise ZIP, ab 2006, enthält Filing-Datum) oder EDGAR-Form-4-XML; Kurse Yahoo (nur noch notierte Titel = Überlebens-Verzerrung). Cloud: sec.gov wahrscheinlich ja (User-Agent). PIT-Falle: Handelsdatum liegt bis zu 2 Handelstage vor dem Filing; Filing-Zeitstempel nutzen, nicht Handelsdatum. Nachträgliche Korrekturen (Form 4/A) ignorieren.
- Erwartung & Abbruch: Studien ca. +3–6 % Überrendite über 6 Monate, aber Small-Cap-lastig und mit Spread schwer; ehrlich erwartet: kleiner, aber evtl. positiv. Abbruch: FF5+MOM-Alpha pro Ereignis nicht >0 (Bootstrap) in der zweiten Datenhälfte ODER Nettorendite je Ereignis nach Spread-Annahme 0,5 % < 1 %.
- Hauptrisiko: Überlebens-Verzerrung (pleite gegangene Titel fehlen bei Yahoo), Illiquidität der Small Caps (Slippage unterschätzt); viele freie Parameter (3 Insider, 20k, 30/60 Tage) vorab fixieren.

### H-NS32 — Aktienrückkauf-Ankündigung (8-K Textsuche)
- Familie: News/Kapitalmaßnahmen
- Idee/Mechanismus: Ankündigung eines Rückkaufprogramms signalisiert Unterbewertung (Ikenberry/Lakonishok/Vermaelen 1995, Drift Monate danach); Rückkaufkäufe stützen Kurs. Verlierer: Verkäufer ohne Insider-Wissen.
- Regel: Ereignis = 8-K (Item 7.01/8.01) mit Text "repurchase" + "authorized/authorization" und Programm ≥ 3 % der Marktkapitalisierung (aus Text oder Yahoo-Marktkapitalisierung). Signal Schluss Einreichtag, Kauf Eröffnung t+1, halten 60 Tage; kein Kauf, wenn Kurs am Tag schon > +8 % (Ankündigung eingepreist).
- Daten: EDGAR Volltextsuche (efts.sec.gov, ab 2001, Cloud ungeprüft) bzw. tägliche Index-Dateien + 8-K-Dokumente; Yahoo für Kurse. PIT: Einreichzeit (acceptance datetime) nutzen, nach Börsenschluss = Handel am Folgetag. Textparsing fehleranfällig, nur deterministische Regex (Code rechnet, kein LLM für Zahlen).
- Erwartung & Abbruch: Drift in neueren Studien klein; ehrlich Null bis +1 %. Abbruch: Ereignis-Alpha nach 2010 nicht >0 oder Aufwand für Textparsing übersteigt das, was ein Pilot mit 200 Ereignissen zeigt (Pilot zuerst, bei Unklarheit Abbruch).
- Hauptrisiko: Überlebens-Verzerrung, Parsing-Fehler, Programme werden oft nicht ausgeführt; Mischung mit Gewinn-Meldungen (8-K am selben Tag wie Earnings) verwässert.

### H-NS33 — Dividendenerhöhung/-einführung (konservativ am Ex-Tag)
- Familie: News/Kapitalmaßnahmen
- Idee/Mechanismus: Dividendenerhöhungen/Neueinführungen signalisieren dauerhafte Ertragskraft (Michaely/Thaler/Womack 1995); Drift nach der Ankündigung. Verlierer: Anleger, die Signalwirkung unterschätzen.
- Regel: Ereignis = Ex-Dividenden-Tag mit Dividende je Aktie ≥ +10 % gegenüber der Vorquartalsdividende (oder erste Dividende nach ≥ 4 Quartalen Pause). Signal Schluss Ex-Tag, Kauf Eröffnung t+1, 60 Tage halten, gleichgewichtet. Gegenprobe: Kürzungen/Streichungen meiden (Ausschlussliste, kein Short).
- Daten: Yahoo/yfinance `dividends` ab ca. 1990 (nur Ex-Datum, KEIN Ankündigungsdatum). Ex-Tag liegt meist 2–4 Wochen NACH der Ankündigung: Signal ist verspätet, aber ohne Look-ahead. Ehrliche Schwäche. Ankündigungsdaten wären nur über 8-K Item 8.01 (EDGAR) point-in-time. Cloud: Yahoo ja.
- Erwartung & Abbruch: Mit Ex-Tag-Signal ist ein Großteil der Reaktion schon gelaufen; ehrlich Null. Abbruch: FF5+MOM-Alpha ab Ex-Tag nicht >0; dann nur noch Variante mit 8-K-Datum ausprobieren (zählt als neuer Trial).
- Hauptrisiko: Überlebens-Verzerrung; yfinance-Dividenden sind teils split-/währungsverfälscht, Datenqualität pro Titel prüfen; Verwechslung mit bekannter Dividenden-Qualitätsprämie (Quality-Faktor) statt Ereigniseffekt, dagegen FF5-Kontrolle.

### H-NS34 — Panik-Kauf nach Crash-Tagen (mehrere Märkte)
- Familie: News/Schock-Erholung
- Idee/Mechanismus: Nach extremen Ein-Tages-Verlusten mit hoher Angst liefern Liquiditätsgeber hohe Prämie (Nagel 2012, Überreaktion bei Zwangsverkäufen, Margin Calls). Verlierer: Zwangsverkäufer.
- Regel: Ereignis = Tagesrendite ≤ −3 % im SPY UND ^VIX-Schluss > 30 (Variante gleichwertig für ^GDAXI/^N225/^FTSE mit lokalem Vol-Index oder realisierter 20-Tage-Vol im 95. Perzentil). Kauf Eröffnung t+1, halten 5 bzw. 20 Handelstage (beides vorab fix, zählt als 2 Trials). Folgeereignisse innerhalb 10 Tagen nur als ein Ereignis zählen (Cluster).
- Daten: Yahoo ^GSPC, ^VIX (ab 1990), ^GDAXI (ab 1990), ^N225, ^FTSE; Cloud ja. Schluss-Look-ahead: Signal erst nach Schluss t bekannt; Kauf wirklich Eröffnung t+1 (Gap-Risiko im Crash!).
- Erwartung & Abbruch: Ehrlich wenige Ereignisse (ca. 30 unabhängige Cluster in 35 Jahren, dominiert von 1987/2008/2020/2022); hohe Streuung. Abbruch: Cluster-Bootstrap-Konfidenzband enthält Null, oder Ergebnis hängt an nur 2 Clustern (Leave-one-cluster-out), oder schlechter als Buy&Hold ohne Timing im gleichen Zeitraum.
- Hauptrisiko: Kleine Stichprobe, 2008-Phase (Kauf viel zu früh: weitere −30 %); Überanpassung an −3 %/VIX 30; deshalb nur als Add-on zum bestehenden Trendfilter statt Alleinstrategie prüfen (Ausstiegslogik des Trendfilters unverändert).

### H-NS35 — Geopolitik-Schock objektiv über GDELT (Kauf nach X Tagen)
- Familie: News/Geopolitik
- Idee/Mechanismus: Politische Schocks verursachen kurzfristige Überreaktion, die danach zurückkehrt (Kollmann/Brune-Studien, Ereignisstudien zu Anschlägen/Kriegsbeginn). Verlierer: Panikverkäufer in den ersten Tagen.
- Regel: Ereignis NICHT per Hand wählen (Auswahlbias), sondern objektiv: GDELT-Tageszähler gewaltsamer Konflikt-Ereignisse (CAMEO-Wurzeln 18–20) oder Tone-Mittelwert der Wirtschafts-Themen (GKG V2Tone) >3 Standardabweichungen über dem rollenden 250-Tage-Mittel UND SPY ≥ −2 % am selben Tag. Kauf Eröffnung t+6 (nach 5 Tagen Wartezeit), 20 Tage halten.
- Daten: GDELT 1.0 Events (ab 1979, tägliche CSV) bzw. GDELT 2.0 / GKG (ab 2015-02; 15-Minuten-Dateien, Rohdateien data.gdeltproject.org, Cloud ungeprüft; BigQuery nicht nutzbar). PIT-Falle: GDELT verändert Parser und Quellenzahl über die Jahre, Zähler nicht über Zeit vergleichbar; nur normiert (z-Score auf rollendem Fenster) und nur Daten ab 2015 für GKG. Kein Rückwirkungs-Neuberechnen.
- Erwartung & Abbruch: Wenige Ereignisse (ca. 20–40), Effekt vermutlich im Rauschen. Abbruch: Cluster-Bootstrap-Konfidenzband enthält Null oder Placebo (zufällige Tage mit gleichem SPY-Rückgang) gleich gut; Datenbeschaffung scheitert in der Cloud, dann Idee streichen.
- Hauptrisiko: Datenqualität (GDELT-Rauschen), Aufwand hoch für kleine Stichprobe; Verwechslung mit H-NS34 (Crash-Erholung) — Inkrementalitätstest: gleicher Effekt auch ohne GDELT-Filter, dann streichen.

### H-NS36 — Aufmerksamkeits-Spitze (Wikipedia-Seitenaufrufe / Google Trends) als Gegen-Signal
- Familie: News/Sentiment
- Idee/Mechanismus: Suchanfragen/Seitenaufrufe zu "Stock market crash"/"Recession" steigen nach Kurseinbrüchen; Anleger-Angst-Spitzen sind Kontra-Signale für die Folgewochen (Da/Engelberg/Gao 2011, Preis-Reversal nach Aufmerksamkeitsschüben). Verlierer: spät Verkaufende.
- Regel: Wöchentlich: z-Score (52 Wochen) der Wikipedia-Aufrufe der Artikel "Stock market crash" + "Recession" + "Bear market" >2 UND SPY-Wochenrendite <0 → Kauf Montag-Eröffnung, 4 Wochen halten. Gegenprobe: z < −1 (Euphorie-Seiten "Bull market", "Stock market bubble") → Nicht-Investieren-Signal (Cash).
- Daten: Wikimedia Pageviews REST-API (`wikimedia.org/api/rest_v1/metrics/pageviews`, tägliche Zahlen ab 2015-07, nur Mensch-Zugriffe wählbar); Google Trends (pytrends) ist ungeeignet: relative Skala je Abfrage, Rate-Limits, Cloud-IPs oft geblockt, Werte werden rückwirkend neu normiert (PIT-Problem). Cloud: Wikimedia wahrscheinlich ja. Seitentitel ändern sich (Weiterleitungen), Zeitreihe nur ab 2015 = ca. 11 Jahre.
- Erwartung & Abbruch: Kurze Historie, wenige unabhängige Signale (ca. 15–25 Spitzen); eher Zufallsfund-Falle. Abbruch: Gleiche Regel mit Placebo-Artikeln (z. B. "Football", "Music") zeigt ähnlich gute Zufallsergebnisse, oder Konfidenzband enthält Null.
- Hauptrisiko: Zu wenig Daten für Walk-forward (kein echter Out-of-sample), hohe Überanpassungsgefahr bei Artikelwahl; Artikelliste vor dem Test fixieren.

### H-NS37 — Wetter-Schock als Vorlauf für Agrarpreise (Open-Meteo)
- Familie: News/Wetter-Naturereignis
- Idee/Mechanismus: Hitze-/Trockenheits-Anomalien in den US-Corn-Belt-Monaten (Juni–August) senken Ernten, bevor offizielle Erntereporte (USDA) kommen; Preise reagieren verzögert/übertrieben (Roll/Schwarz-Wetterprämie in Mais). Verlierer: Händler, die Wetterdaten nicht systematisch auswerten.
- Regel: Tägliche Gebiets-Anomalie (Mittel aus 6–8 Rasterpunkten Iowa/Illinois/Nebraska): Tage mit Tmax >32 °C plus Niederschlag-Defizit (30-Tage-Summe unter 50 % Klimamittel) im Juni–August. Signal Schluss t, Long ZC=F (Mais) bzw. ETF CORN, Eröffnung t+1, 20 Tage halten; Ausstieg bei Anomalie-Ende. Ausschluss von Dürre-Jahren-Schwerpunkt-Überanpassung durch Walk-forward ab 2010.
- Daten: Open-Meteo Historical Archive API (ERA5-Reanalyse ab 1940, frei, Cloud wahrscheinlich ja; Reanalyse ≠ echte Vorhersage: PIT-Falle! Vorhersagen vor dem Tag waren damals ungenauer, und Reanalyse nutzt später verfügbare Daten). Nur "beobachtete" Anomalie bis Tag t verwenden, nie Vorhersagewerte aus Zukunft. Preise: Yahoo ZC=F/CORN/WEAT (Futures-Roll-Artefakte bei ZC=F, ETF-Roll-Kosten).
- Erwartung & Abbruch: Markt preist Wetterdaten schnell ein (öffentlich, GFS-Modelle); ehrlich Null. Abbruch: Rendite im Signal-Fenster nicht über Placebo (zufällige Juni–August-Tage) in Walk-forward, oder Edge nur in 2012 (Dürrejahr).
- Hauptrisiko: Ein einziges Dürrejahr (2012) treibt das Ergebnis; ETF-Kosten (Contango) fressen den Vorteil; ERA5-Reanalyse enthält Information, die zum Handelszeitpunkt nicht existierte.

### H-NS38 — Feiertags- und Brückentag-Effekt (Pre-Holiday)
- Familie: News/Kalenderereignis
- Idee/Mechanismus: Vor Feiertagen und Brückentagen sind Aktien historisch überdurchschnittlich (Ariel 1990, Stimmung/geringer Verkaufsdruck, Leerverkäufer decken ein); Handel am Brückentag ist dünn. Verlierer: Verkäufer, die vor Feiertagen ausdünnende Liquidität erzwingen.
- Regel: Long ^GDAXI/EXS1 (DAX-ETF) bzw. SPY von Eröffnung des letzten Handelstags vor einem Börsenfeiertag bis Schluss des Handelstags danach (Tage vor/nach Feiertag; für DE zusätzlich Brückentage nach Himmelfahrt/Fronleichnam, falls Börse offen). Für USA: Pre-Holiday-Tage NYSE (8–9 pro Jahr). Placebo: gleich viele zufällige Tage mit demselben Wochentag.
- Daten: Yahoo ^GDAXI, SPY; Feiertage aus dem Python-Paket `holidays` bzw. `pandas_market_calendars` (offline, frei, PIT: Kalender sind Jahre im Voraus bekannt; kein Look-ahead). Cloud: Yahoo ja.
- Erwartung & Abbruch: Effekt in der Literatur nach 1990er stark geschwunden; ehrlich Null nach Kosten. Abbruch: Placebo-Test (gleicher Wochentag, zufällige Tage) gleich gut oder Rendite pro Ereignis <0,1 % nach Kosten; Wahlzyklus/Präsidentenjahr nur als Negativkontrolle, nicht als Handelsidee (n<8 Zyklen).
- Hauptrisiko: Kalender-Dredging (viele Feiertage = viele mögliche Teilmengen, nur die vorab festgelegte Gesamtmenge testen); Wochentags-Effekt vermischt (Freitag vs. Dienstag).

## Fazit
12 Ideen, davon 5 mit sauberem Zeitstempel (H-NS28–30 Termine, H-NS31–32 SEC-Filing); Punkte mit Look-ahead-Gefahr durch Reanalyse (H-NS37), rückwirkende Normierung (H-NS36 Google Trends, H-NS35 GDELT) bzw. Überlebens-Verzerrung (H-NS27, 31–33) sind jeweils markiert.
Ehrlich erwartet: Die meisten Effekte sind seit 2010 schwach oder weggearbitriert; am ehesten testwürdig sind H-NS31 (Insider-Cluster), H-NS34 (als Add-on zum Trendfilter) und H-NS29 (schnell, billig, Out-of-sample 2016–2026); "kein Edge" ist ein gültiges Ergebnis.
