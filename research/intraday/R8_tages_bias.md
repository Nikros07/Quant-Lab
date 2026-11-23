# R8 - Tages-Bias: Wie bestimmt man die Richtung des Tages, und was ist belegt?

Stand: 2026-11-07. Websuche plus Volltext-Lektüre (NY-Fed-Report, Moskowitz et al., Mesfin 2026) plus **eigene Rechnung auf Tagesdaten** (Abschnitt 9). Keine Anlageberatung. Alle Zahlen stammen aus den genannten Quellen oder aus meiner eigenen, ausdrücklich gekennzeichneten Rechnung.

**Quellen-Kennzeichen:** [VOLLTEXT] Volltext von mir gelesen. [ABSTRACT] nur Abstract/Katalog. [SEKUNDÄR] Zusammenfassung Dritter oder Suchausschnitt, nicht am Original geprüft. [PRAXIS] Praktiker-/Blog-/Forenquelle ohne Peer-Review. [EIGEN] eigene Rechnung.
**Beleg-Stufen:** stark = mehrere unabhängige, begutachtete Studien, Out-of-Sample. schwach = eine Studie, nur Abstract/Sekundär, alt, nur vor Kosten oder instabil. keine = nichts Belastbares gefunden oder nicht getestet.

---

## 0. Kurzfazit

1. **Für "Tagesrichtung" im Sinne der Handelsfrage (Richtung von Open bis Schluss, oder gar für das 3-4-h-Fenster) gibt es keinen stark belegten Einzelprädiktor.** Alles, was Händler dafür benutzen (Daily-Trend, Vortagesschluss-Lage, Inside Day, Gap, Dalton-Eröffnungstypen, ICT-Bias), ist entweder unbelegt oder nur schwach und instabil belegt.
2. **Stark belegt sind drei andere Dinge:** (a) Trend-Persistenz auf Monatsebene (Moskowitz et al.), (b) die Vorhersage der **letzten halben Stunde** aus dem Rest des Tages (Gao 2018, Baltussen 2021), (c) Volatilitäts-Clustering (Corsi 2009: Spanne von gestern sagt Spanne von heute). Nur (b) betrifft Richtung am selben Tag, und nur für die letzte halbe Stunde (R6).
3. **Eigene Tagesdaten-Rechnung (SPY, QQQ, DAX, GLD, 1999-2026, Open bis Close):** Ein Vorab-Score aus Gap und Daily-Trend trennt bullische von bärischen Tagen **nicht** (t = +0,1 SPY, -1,2 QQQ, +0,6 DAX, +1,6 GLD). Die Gap-Füllquote ist zum größten Teil Mechanik der Tagesspanne und nicht Mean-Reversion. Das ist ein Ergebnis, kein Beweis, aber es spricht dafür, den Bias **nicht als harte Sperre** zu benutzen.
4. **Empfohlen:** Bias-Score -3..+3 aus nur drei Komponenten (Gap, Daily-Trend, Eröffnungsrichtung nach 30 Min mit Volatilitäts-Tor), Bias nur bei Betrag >= 2, sonst NEUTRAL. In der Anzeige als "Kontext, unbelegt für 3-4 h" kennzeichnen und per eigenem Test (Abschnitt 8) prüfen, bevor er Signale filtert.

---

## 1. Methode und Abgrenzung

- Gefragt war die **Richtung des Tages**. Die Literatur trennt das nicht sauber von (i) Rendite Close-zu-Close, (ii) Rendite Open-zu-Close, (iii) Rendite des Zeitfensters, in dem wir handeln (ca. 30-60 Min nach Open bis ca. 3 h vor Schluss). Für (iii) habe ich **keine einzige Studie** gefunden.
- Die Haltedauer 3-4 h passt zu keinem der gut belegten Effekte (Monatsmomentum zu lang, Schlusshalbstunde zu kurz, Overnight-Drift liegt außerhalb der US-Handelszeit).
- Frühere Ergebnisse (R1-R7) werden nicht wiederholt, nur verwiesen.

---

## 2. Komponente 1: Übergeordneter Trend (Daily/4h)

**Definition (rechenbar, Pine v6, UNGETESTET):**
- `D_close1 = request.security(syminfo.tickerid, "D", close[1], lookahead=barmerge.lookahead_on)` (Vortagesschluss; Standardmuster ohne Look-ahead).
- `sma20 = request.security(syminfo.tickerid, "D", ta.sma(close,20)[1], lookahead=barmerge.lookahead_on)`, analog `sma50`, optional EMA.
- Trend-Flag T = +1 wenn `D_close1 > sma20 and sma20 > sma50`; -1 wenn beides umgekehrt; sonst 0.
- Variante "Vortag-Richtung": `sign(close[1] - close[2])` auf Tagesbasis.
- 4h-Struktur: letzte zwei bestätigte Swing-Hochs/Tiefs (`ta.pivothigh/low` mit `lookahead_off`, Bestätigung erst nach `rightbars` Kerzen, also verzögert). **Keine Studie gefunden**, nur Praktikerregel.
- Daten/Zeitrahmen: Tageskerzen via `request.security`. Bei Futures zählen "D"-Kerzen standardmäßig die gesamte Session (ETH+RTH). Für RTH-genaue Werte die Session angeben oder auf dem Chart selbst mitführen.

**Beleg:**
- Moskowitz, Ooi, Pedersen (2012), J. Financial Economics 104(2), 228-250. 58 liquide Futures (davon 9 Aktienindizes), Jan 1985 bis Dez 2009 (Preise ab 1965 für die Datenbeschreibung). Signal: Vorzeichen der Rendite der letzten 12 Monate, Haltedauer 1 Monat, Positionsgröße 40 % / ex-ante Volatilität. Persistenz über 1 bis 12 Monate, teilweise Umkehr danach. https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:228-250 ; Text: https://fairmodel.econ.yale.edu/ec439/jpde.pdf [VOLLTEXT, per pdftotext]. **Korrektur zu früheren Notizen:** Die im Text genannten "positiven Autokorrelationen auf Tages-, Wochen- und Monatsebene" sind eine Zusammenfassung **früherer Literatur** (Abschnitt 1 des Papers), kein eigener Befund. Die Autoren betonen sogar, dass ihr Ergebnis mit Look-back = Holding-Periode übersehen würde. Eigene Tests auf Tagesebene: keine.
- Hurst, Ooi, Pedersen (2017), JPM: 67 Märkte, Monatsdaten, Erweiterung bis 1880. https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing?aqrPDF=1 [ABSTRACT/SEKUNDÄR].
- Kim, Tse, Wald (2016): MOP-Ergebnis stark durch Volatilitäts-Skalierung geprägt (Suchzusammenfassung, nicht geprüft) [SEKUNDÄR].
- Tägliche Autokorrelation: Eine Suchzusammenfassung zu einer MDPI-Studie (S&P 500, S&P/ASX 200, 1996-2019) nennt Autokorrelation erster Ordnung von 0 bis 0,15 und warnt, überlappende Renditen blähen gemessenes Momentum auf. https://www.mdpi.com/1911-8074/19/1/46 [SEKUNDÄR, Seite nicht geöffnet].
- **[EIGEN], Tagesdaten Open-zu-Close:** "Vortagesschluss > SMA20" gegen "< SMA20" liefert SPY +0,2 gegen +1,3 Basispunkte (t -0,4), QQQ -0,3 gegen +0,3 (t -0,2), DAX +1,3 gegen -0,9 (t +0,7), GLD +0,5 gegen -0,4 (t +0,5). "SMA20 > SMA50": ebenfalls |t| <= 1,1 im Gesamtzeitraum.
- Multi-Timeframe-Filter intraday: keine begutachtete Studie (R1, Abschnitt 2.8).

**Fehlermodi:** Verzögerung (SMA20 braucht Wochen für Wendepunkte), Seitwärtsphasen (Flag oft 0), Look-ahead bei falschem `lookahead`-Parameter, Rollsprünge bei Futures-Dauerkontrakten, unterschiedliche Tagesdefinition (ETH-Tag gegen RTH-Tag).

**Beleg-Stufe:** stark für Monatshorizont, **keine** für Tagesrichtung. **Verfügbar:** vor der Eröffnung.

---

## 3. Komponente 2: Vortages-Niveaus (Schlusslage, Inside/Outside Day)

**Definition:**
- Schlusslage (Close Location Value, CLV) = `(Close - Low) / (High - Low)` des Vortags, RTH oder ETH konsistent wählen. "Nahe Hoch" z. B. CLV > 0,67, "nahe Tief" CLV < 0,33.
- Inside Day = `high <= high[1] and low >= low[1]` (Vortag gegenüber Vorvortag). Outside Day = `high > high[1] and low < low[1]`.
- Vortagshoch/-tief (PDH/PDL), Vortagsschluss (PDC): `request.security(..., "D", high[1] / low[1] / close[1], lookahead_on)`.

**Beleg:**
- CXO Advisory (LeCompte, März 2020), S&P 500 Tagesdaten 2.1.1962 bis 17.3.2020: Korrelation relativer Schluss gegen Folgetagsrendite 0,02, R² 0,0005. Seit 2000: nach schwachen Schlüssen (nahe Tief) relativ hohe Folgerenditen (Umkehr), "nicht vollständig systematisch". Je Dezil 1.461 (Gesamt), 508 (ab 2000) Tage. In-sample, ohne Kosten, Autor warnt vor Data-Snooping. https://www.cxoadvisory.com/technical-trading/are-strong-or-weak-daily-closes-predictive/ [SEKUNDÄR, Analyse des Betreibers, Seite gelesen]. Betrifft Close-zu-Close, nicht Open-zu-Close.
- Inside Day: Crabel (Traders' Press / Technical Analysis of Stocks & Commodities) berichtet 68 % Gewinntrades im S&P 1982-1987 (Computertest, Einstieg zur Eröffnung, Ausstieg zum Schluss, ohne Stop). https://store.traders.com/-v07-c11-insided-pdf.html [Suchausschnitt, nicht geöffnet; alt, klein, Kosten unklar].
- **[EIGEN], Open-zu-Close, Tagesdaten:** CLV > 0,67 gegen < 0,33 liefert eine **umgekehrte** Tendenz bei US-ETFs: SPY -0,0 gegen +6,1 bp (t -2,1), QQQ -6,5 gegen +12,3 bp (t -4,3, davon 1999-2011 t -3,5, 2020-2026 t -2,5, **2012-2019 t -1,2**); DAX +1,4 gegen -2,3 bp (t +1,0, nicht signifikant); GLD t -0,2. Inside Day: SPY P(Open<Close) = 0,50 (n 761), durchschnittliche absolute Tagesrendite 66 bp gegen 66 bp insgesamt, also **keine** Vergrößerung der Spanne an Inside-Day-Folgetagen im SPY. QQQ 98 gegen 96 bp, DAX 85 gegen 83 bp, GLD 55 gegen 52 bp.
- Baltussen et al. (2021): Der Effekt auf die letzte halbe Stunde "kehrt sich in den folgenden Tagen um" (Abstract). Das stützt eher eine gegenläufige Lesart von gestern. [ABSTRACT, R6]

**Fehlermodi:** CLV sagt mehr über die Schlussauktion als über morgen; Inside-Day-Definition abhängig von RTH/ETH; Mehrfachtests (Schwellen 0,33/0,67 sind gewählt, nicht optimiert, aber im Gesamtpaket 80 Vergleiche, siehe Abschnitt 9).

**Beleg-Stufe:** schwach (Gegenrichtung "Reversion nach schwachem Close" in US-Daten nach 2000, instabil; Inside Day keine). **Verfügbar:** vor der Eröffnung.

---

## 4. Komponente 3: Overnight/Globex und Gap

**Definition:**
- Gap = `Open_RTH - PriorRTHClose` (Preis in Punkten); normiert `g = Gap / ATR14_daily` (ATR14 bis Vortag).
- Overnight-Hoch/-Tief = Hoch/Tief aller Kerzen zwischen Vortags-RTH-Ende (16:00 NY; DAX 17:30 Berlin) und RTH-Beginn (09:30 NY). In Pine: `var float onHi` zurücksetzen bei `session.isfirstbar_regular`, sammeln während `not session.ismarket`/außerhalb der RTH-Zeitfenster-Variable `time(timeframe.period, "0930-1600", "America/New_York")` ist na. Chart muss ETH-Daten enthalten (Futures: "Extended" ein; CFDs laufen meist fast 24 h).
- Overnight-Richtung = Vorzeichen von (letzter Kurs vor 09:30 - PriorRTHClose).
- "Gap-Füllung" (zwei Definitionen, getrennt halten): (a) Kurs berührt PriorRTHClose irgendwann bis Schluss, (b) Kurs berührt PriorRTHClose innerhalb von 3-4 h nach Open. Die Literatur nutzt fast nur (a).

**Beleg (Overnight-Drift, solide, aber nicht handelbar im Fenster):**
- Boyarchenko, Larsen, Whelan, "The Overnight Drift", NY Fed Staff Report 917 (Feb 2020, rev. Aug 2022). S&P-500-E-mini-Futures, Jan 1998 bis Dez 2020. Größte positive Renditen 02:00-03:00 ET (Öffnung Europas), im Mittel 3,7 % p.a. (1,48 bp pro Tag), t = 7,1; positiv in 20 von 23 Jahren, signifikant in 17. Öffnungsstunde 09:00-10:00 ET im Mittel -1,2 bp (t = 2,6), laut Anhang nur an Donnerstagen (-2,10 bp, t -2,02) und Freitagen (-3,03 bp, t -2,76) signifikant. Close-to-Close im Mittel 5,9 % log p.a., davon 16:15-09:30 ET 3,6 % p.a. Der OD-Handel hat Sharpe 1,1 vor, **-0,5 nach Geld-Brief-Spanne**. https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf [VOLLTEXT]. Der Report zeigt **keinen** Test "Overnight-Richtung sagt den US-Tag voraus"; er zeigt eine Umkehr überhängender Schlussungleichgewichte in der Nacht.
- Lou, Polk, Skouras (2019), JFE 134(1), 192-213 (Aktien-Querschnitt, nicht Index): Overnight-Renditen sagen spätere Intraday-Renditen negativ voraus (so zitiert im NY-Fed-Report, Abschnitt Literatur). https://researchonline.lse.ac.uk/id/eprint/87481 [ABSTRACT/SEKUNDÄR]. Übertragung auf Index-Futures: nicht gezeigt. Eine Suchzusammenfassung zum NY-Fed-Report nennt für S&P-Futures nur einen schwach positiven Zusammenhang zwischen "Eröffnungsumkehr" und Overnight-Drift, also keine klare Overnight-zu-Intraday-Umkehr [SEKUNDÄR, im Report nicht nachgeprüft].

**Beleg (Gap-Füllung vs. Fortsetzung):**
- Praktiker, ES: 15.01.2002-20.02.2004, 528 Lücken, Tageskerzen, "gefüllt" = Vortagesschluss irgendwann berührt: 76 % (402/528), Montag 65 %, Donnerstag 82 %, Lücke 1 Punkt 93 %, 10 Punkte 40 %. https://mypivots.com/gapfill [PRAXIS, aus R6].
- Praktiker, 5-Min-Kerzen, Januar 2020 bis Dezember 2025, Lücken 0,25 % bis 1 % des Vortagesschlusses, Einstieg 09:30 NY: Gap zu Schluss gefüllt (bis 16:00) MNQ 58,0 %, MES 51,6 %, RTY 71,8 %. Fade-Strategie mit Ziel Vortagesschluss und Stop gleich weit: Gewinnfaktor MNQ 1,07, MES 1,01, RTY 0,91; Kosten 1 Tick Spread plus 0,62 USD je Seite je Kontrakt; Daten aus CFD-Preisen auf Futures umgerechnet, nicht Börsendaten; **in keinem Markt in beiden Teilperioden (2020-2023, 2024-2025) positiv** (MNQ +24,4 % dann -1,7 %; MES +9,1 % dann -4,1 %). https://www.backtestingmax.com/backtests/overnight-gap-fill [PRAXIS, Seite gelesen].
- Mesfin (2026), "Structural Limits of OHLCV-Based Intraday Momentum Signals in MNQ Futures", arXiv 2605.04004, Mai 2026: 947 Tage 5-Min-Daten MNQ (Dez 2021 bis Aug 2025), Walk-Forward 2023/2024/2025, Reibung 2,0 Punkte je Roundtrip, Einstieg nächste Kerze. Gap-Fill-Fade netto -1,92 Punkte (t -0,44, n 766, Einstieg 09:30); Einstieg 09:45 -1,05 (t -0,26); 10:00 -1,43 (t -0,38). "Gap Continuation Short" (Kalman-Geschwindigkeit in den ersten 30 Min, Schwelle obere 0,62 %): netto +14,52 Punkte (t 1,46), aber nur 35 OOS-Trades, 2024 negativ (-11,87), durchfällt. https://arxiv.org/pdf/2605.04004 [VOLLTEXT, Einzelautor, nicht begutachtet; Autor weist selbst auf frühere Fehler in Entwürfen hin].
- Ältere Arbeit "Intraday price reversals in the US stock index futures market: A 15-year study" (Suchausschnitt: an Gap-Tagen bewegen sich Preise tendenziell in Gap-Richtung, nach großen Eröffnungsbewegungen gibt es Umkehr). https://www.researchgate.net/publication/222520781 [nur Suchausschnitt, Zugriff 403, Zahlen und Zeitraum nicht geprüft].
- **[EIGEN], Gap-Füllung auf Tagesdaten mit Placebo:** Für jede Lücke wurde zusätzlich geprüft, ob der Kurs im Tagesverlauf um dieselbe Distanz **in die Gegenrichtung** (weg vom Vortagesschluss, "Fortsetzung") läuft. Wäre Füllung echte Mean-Reversion, müsste "Füllung" deutlich häufiger sein als "Fortsetzung um dieselbe Strecke". Ergebnis (alle Jahre), Füllung / Fortsetzung:
  - SPY: 0,1-0,25 ATR: 0,80 / 0,71; 0,25-0,5: 0,56 / 0,50; 0,5-1: 0,34 / 0,27; >1: 0,23 / 0,12 (n 2070 / 2022 / 1124 / 200).
  - QQQ: 0,77 / 0,72; 0,56 / 0,50; 0,34 / 0,26; 0,17 / 0,11.
  - DAX: 0,70 / 0,76; 0,47 / 0,55; 0,25 / 0,30; 0,11 / 0,15 (Füllung **seltener** als Fortsetzung; Daten vor 2012 verdächtig, siehe Abschnitt 9).
  - GLD: 0,69 / 0,68; 0,43 / 0,43; 0,17 / 0,20; 0,05 / 0,07.
  Lesart: Die Füllquote hängt fast ganz von der Lückengröße relativ zur Tagesspanne ab (Mechanik). Ein echter Überschuss über die Placebo-Quote besteht nur bei SPY/QQQ (5 bis 10 Prozentpunkte), nicht bei DAX und Gold. Berührung irgendwann am Tag ist ohnehin kein handelbares Signal.
- **[EIGEN], Gap-Richtung gegen Open-zu-Close:** `g >= +0,25 ATR` gegen `g <= -0,25 ATR`: SPY +3,3 gegen -3,0 bp (t +1,7; 2012-2019 t -0,1, 2020-2026 t -0,2); QQQ t -0,4; DAX +6,8 gegen -3,5 bp (t +2,4; 2020-2026 t +0,3); GLD +3,1 gegen -3,0 bp (t +2,3; 2020-2026 t +2,9). Also leichte Fortsetzung, aber nach 2012 bei Indizes praktisch weg.

**Fehlermodi:** "Füllung" nach Definition (a) ist kein Handelssignal; Rollsprünge bei Dauerkontrakten erzeugen Scheinlücken; Dividenden-Ex-Tage bei ETFs (SPY zahlt vierteljährlich; Größenordnung der Ex-Tag-Lücke Allgemeinwissen, nicht aus einer Quelle) verfälschen einzelne Lücken; Lücken an Montagen enthalten das Wochenende; bei CFDs/Forex gibt es oft keine echte Lücke.

**Beleg-Stufe:** Overnight-Drift stark (aber außerhalb unseres Fensters und nach Kosten negativ). Gap-Füllung/-Fortsetzung für 3-4 h: **keine**. **Verfügbar:** vor der Eröffnung (Gap bei Eröffnung bekannt, Vorschau in der Pre-Market-Phase).

---

## 5. Komponente 4: Eröffnungsverhalten (Open Types, Initial Balance, Wert-Bereich)

**Definition (rechenbar):**
- Initial Balance (IB) = Hoch/Tief der ersten 60 Min der RTH (`ibHi`, `ibLo`). IB-Breite relativ: `ibW = (ibHi - ibLo) / SMA(ibW der letzten 20 Sessions)`. IB-Erweiterung = Kurs verlässt die IB nach oben/unten. Opening Range (OR) analog mit 30 oder 5 Min.
- Dalton-Eröffnungstypen (nur beschreibend; Pine-Kodierung ist Interpretation, nicht standardisiert):
  - Open-Drive: erste 5 bis 15 Min ohne Rücklauf in die Eröffnungsspanne, Schluss der ersten Kerzen nahe Extrem, z. B. Rücklauf < 25 % der bisherigen Strecke.
  - Open-Test-Drive: erst Test in eine Richtung (nahes Referenzniveau), danach klare Fahrt in Gegenrichtung.
  - Open-Rejection-Reverse: erste Bewegung (z. B. > 0,25 ATR) wird wieder durch den Eröffnungskurs zurückgenommen.
  - Open-Auction: Bewegung innerhalb der Vortagesspanne ohne Richtung.
  Schwellen sind eigene Wahl und müssten vor einem Test festgelegt werden.
- Open relativ zum Vortags-Wertebereich (Value Area, 70 % Volumen, braucht Volumenprofil; in Pine nur approximierbar mit `ta.vwap` und Preis-Bins). 80-%-Regel (Dalton): öffnet der Kurs außerhalb der Value Area und handelt zwei aufeinanderfolgende 30-Min-Blöcke darin, wird mit 80 % Wahrscheinlichkeit die ganze Value Area durchlaufen.

**Beleg:**
- Open Types: nur Lehrbuch/Beschreibung (Dalton, "Markets in Profile"; LuxAlgo-Bibliothek ohne Stichprobe, ohne Trefferquoten; Hinweis dort: Rahmen stammt aus Pit-Eröffnungen). https://www.luxalgo.com/library/concept/open-types/ [PRAXIS-Beschreibung]. **Keine statistische Studie gefunden.**
- 80-%-Regel: Forum/Praktiker: strenge Filter ergeben wenige Signale pro Jahr; eine Rückrechnung in TradeStation nennt rund 62 % statt 80 %; Definition der Bedingungen uneinheitlich. https://nexusfi.com/a/concepts/80-percent-rule ; https://futures.io/traders-hideout/30847-80-percent-market-profile-rule-2.html [PRAXIS/SEKUNDÄR aus Suchausschnitt, Seiten nicht geöffnet].
- IB-Statistik (Anteil Tage mit Erweiterung, Verhältnis zur Durchschnittsbreite): Ich habe **keine begutachtete oder nachvollziehbar dokumentierte Zahl** gefunden. TradingView-Skripte nennen Zahlen ohne Methode; ein Blog-Test (SPY 2004-2019, Hoch/Tief des Tages in der ersten Stunde) war nicht abrufbar (404). Eine Market-Profile-Besprechung (Traders.com) sagt nur qualitativ, die erste Erweiterung komme meist direkt nach der ersten Stunde. https://store.traders.com/traderscom/-v07-c04-underst-pdf.html [Suchausschnitt]. **Keine Zahlen übernommen.**
- Opening Range Breakout: Zarattini/Aziz/Barbon (SFI 24-97), SPY 2007 bis Anfang 2024: 1.985 % netto, 19,6 % p.a., Sharpe 1,33 (Abstract; Wochentags- und Gamma-Analysen werden dort genannt, Zahlen nicht gelesen). https://ideas.repec.org/p/chf/rpseri/rp2497.html [ABSTRACT]. Unabhängige Nachbauten: bis Frühjahr 2024 Edge, danach Sharpe um 0 auf SPY/ES (R5, Abschnitt 3, GitHub-/Blog-Quellen).
- Unabhängiger Nachbau des ursprünglichen 5-Min-ORB (Richtung der ersten 5-Min-Kerze, 10R-Ziel oder Schluss) auf NQ, SPX, Dow, DAX, FTSE (CFDs), Jan 2015 bis Jun 2026: brutto NQ +0,131 R (t 2,9), SPX +0,119 (t 2,4), DAX +0,116 (t 2,4); **netto** NQ +0,002, SPX -0,081, DAX -0,038, FTSE -0,079, Dow -0,081. Gegen zufällige Richtung netto: NQ +0,124 R (t 2,1), DAX +0,128 (t 2,5), FTSE +0,106 (t 2,0), SPX +0,092 (t 1,2), Dow +0,021 (t 0,4). Das heißt: Die Richtung der ersten Kerze trägt etwas Information (ca. 0,1 R), die Kosten fressen sie. https://www.mql5.com/en/blogs/post/776235 [PRAXIS-Blog, Seite gelesen; R5 konnte diese Quelle zuvor nicht bestätigen, jetzt gelesen].
- Mesfin (2026): ORB Long (Opening Range 09:30-09:55, Halten 15 Kerzen) netto +2,82 Punkte, t 0,88, n 447, scheitert. https://arxiv.org/pdf/2605.04004 [VOLLTEXT].

**Fehlermodi:** Opening-Range-Definition (5/15/30/60 Min) wird nach Ergebnis gewählt; IB bei 24-h-Märkten (Gold, EURUSD) ohne klare Eröffnung; Open-Typ-Kodierung subjektiv; Value Area braucht Tick-Volumen, CFD-Volumen ist nicht Börsenvolumen.

**Beleg-Stufe:** schwach bis keine. Open Types und 80-%-Regel: keine. ORB-Richtung als Information: schwach (brutto, nach Kosten null). **Verfügbar:** Gap und Eröffnung relativ zum Vortagsbereich sofort bei der Eröffnung; Open-Drive nach 5-15 Min; Open-Test/Rejection nach ca. 30 Min; IB und IB-Breite erst nach 60 Min; IB-Erweiterung später.

---

## 6. Komponente 5: Momentum der ersten 30-60 Minuten (Gao et al.)

**Definition:** `r1 = Close(Ende der ersten 30 Min) / PriorRTHClose - 1` (Gao: Vortagesschluss bis 10:00 ET, enthält also die Lücke). Variante nur Eröffnungsanteil: `d = Close(30 Min) / Open - 1`. Volatilitäts-Tor: OR-Spanne (Hoch minus Tief der ersten 30 Min) >= Median der letzten 20 Sessions.

**Beleg (aus R6, [VOLLTEXT] Arbeitspapier):** Gao, Han, Li, Zhou (2018), JFE 129(2), 394-414: r1 sagt die **letzte** halbe Stunde voraus, R² 1,6 % in-sample (1,2 % OOS), SPY 1993-2013; Timing-Rendite OOS 0,54 % p.a. (t 0,43) im Terzil niedriger, 14,73 % (t 3,80) im Terzil hoher Volatilität der ersten Halbstunde; Sharpe 1,08 brutto, 0,73 nach Spread. Baltussen, Da, Lammers, Martens (2021), JFE 142(1), 377-403: über 60 Futures, `rROD` (Vortagesschluss bis 30 Min vor Schluss) schlägt `rONFH`; nur brutto. **Ob r1 die Mitte des Tages vorhersagt, wurde in keinem der beiden Papiere getestet.** https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414 ; https://www3.nd.edu/~zda/intramom.pdf

**Fehlermodi:** Effekt konzentriert in wenigen volatilen Tagen und Krisen (ohne Dez 2007 bis Jun 2009 R² 0,8 %), Replikation CXO (2012-2014) R² 1,4 %, aber extreme Dezile tragen; Gold/Währungen kein Effekt (R6).

**Beleg-Stufe:** stark für die letzte halbe Stunde, **keine** für das 3-4-h-Fenster. **Verfügbar:** nach 30 Min (Gao) bzw. laufend (Baltussen, rROD).

---

## 7. Komponente 6: "ICT Daily Bias" und Komponente 7: Wochentag/Ereignistage

### 7a) ICT-Tages-Bias (Vortageshoch/-tief als Liquiditätsziel)
- **Definition (wie in Indikatoren umgesetzt):** Letzter Tageskörper schließt über dem Hoch des Vortags: bullisch, Ziel PDH; unter dem Tief des Vortags: bärisch, Ziel PDL; sonst Range. Quelle der Regel: LuxAlgo-Indikator-Beschreibung. https://www.luxalgo.com/library/indicator/R4Jv6gnc-ict-daily-bias/ [PRAXIS].
- **Beleg:** Ich habe keinen unabhängigen Backtest und keine veröffentlichte Trefferquote gefunden. Beschreibungen widersprechen sich (Schluss jenseits des Niveaus = Fortsetzung, aber Docht-Berührung = Umkehr; beides parallel im Umlauf). TradingView-Skripte zählen Trefferquoten, veröffentlichen aber keine Ergebnisse. **Beleg: unbelegt (keine).**
- **Prüfbar mit unseren Daten:** Die Regel "Close[1] > High[2]" bzw. "< Low[2]" ist rechenbar und könnte auf den heruntergeladenen Tagesdaten gegen Open-zu-Close getestet werden. Das habe ich **nicht** getan (nicht vorab registriert, Mehrfachtest).

### 7b) Wochentag
- NY-Fed-Report (Anhang A.1/A.3): Overnight-Drift an jedem Wochentag positiv und signifikant (1 %); negative Öffnungsstunde nur Donnerstag und Freitag signifikant; Close-to-Close Montag und Freitag signifikant niedriger (Text, Abbildung A.3). [VOLLTEXT]
- CXO (Suchzusammenfassung): Overnight-Überrendite gegenüber Intraday ist nicht stabil über die Zeit. [SEKUNDÄR]
- Cornell (1985): Montag-Effekt bei S&P-500-Futures nicht vorhanden (Suchzusammenfassung, alt) [SEKUNDÄR].
- Keine begutachtete Studie für Open-zu-Close-Richtung im Index-Future nach 2000 gefunden. **Beleg: keine** (Anmerkung: Gap-Füllquote Montag 65 % gegenüber 77-82 % in der ES-Praktikerauswertung, R6).

### 7c) Ereignistage
- Gao: Intraday-Momentum-Stärke größer an Tagen mit CPI, GDP, Michigan, FOMC-Protokoll (R6; wenige Tage, bis 2013). Mesfin (2026): nach den ersten Spike-Kerzen "kein persistenter Post-News-Drift" (993 Hochimpact-Termine 2022-2025, t 0,14 bis 0,69). [VOLLTEXT]
- Pre-FOMC-Drift nach 2015 praktisch verschwunden (Kurov et al., R6).
- **Beleg: schwach bis keine.** Ereignistage als **Risiko-Flag** behalten, nicht als Richtungsquelle.

---

## 8. Empfohlener Bias-Score

### 8.1 Was in den Score darf
Regel: nur Komponenten mit **mindestens etwas** Beleg für die gesuchte Richtung, jede mit festem, begründetem Gewicht. Bewusst **nicht** im Score: ICT-Bias (kein Beleg), Dalton-Typen, 80-%-Regel, IB-Statistik, Wochentag, Inside Day, CLV (Gegenrichtung, instabil). Diese bleiben als **Anzeige** (Linien, Beschriftung), aber ohne Punkte.

| Komp. | Wert | Regel | Gewicht | Begründung (ehrlich) |
|---|---|---|---|---|
| G Gap | -1/0/+1 | `g = (Open_RTH - PDC)/ATR14d`; +1 wenn >= +0,25, -1 wenn <= -0,25, sonst 0 | 1 | Einzige Komponente mit gleichgerichteter, wenn auch instabiler Spur in meiner Tagesrechnung (SPY/DAX/GLD, t 1,7 bis 2,4; nach 2012 bei Indizes weg), MNQ-Gap-Continuation "Beinahe-Treffer" (t 1,46, n 35). Beleg schwach. |
| T Daily-Trend | -1/0/+1 | +1 wenn `PDC > SMA20 and SMA20 > SMA50`, -1 umgekehrt, sonst 0 | 1 | Beleg stark nur für Monate (MOP 2012); für den Tag keiner, eigene Rechnung null. Gewicht nur 1, damit Trend allein nie einen Bias auslöst (siehe Neutral-Regel). |
| D Eröffnungsrichtung | -1/0/+1 | Nach 30 Min: `sign(Close30 - Open)` zählt nur, wenn OR-Spanne >= Median der letzten 20 Sessions, sonst 0 | 1 | Gao (r1) und Baltussen: Erstes-Halbstunden-Signal existiert, am stärksten bei hoher Eröffnungsvolatilität (R² 3,3 % gegen 0,6 %); ORB-Nachbau zeigt ca. +0,1 R Information, netto null. Test auf Mitte des Tages fehlt. Beleg schwach. |

- **Stufe 1 (vor der Eröffnung):** `S1 = G + T`, Bereich -2..+2.
- **Stufe 2 (ab 10:00 NY / 30 Min nach Open):** `S2 = G + T + D`, Bereich -3..+3.
- **Neutral-Regel:** Bias = BULLISCH nur bei `S >= +2`, BÄRISCH nur bei `S <= -2`, sonst **NEUTRAL**. Ein einzelner Punkt heißt höchstens "Tendenz". Widersprechen sich zwei Komponenten (+1 und -1), summieren sie sich zu 0 und der Tag ist neutral (entspricht Baltussen: bei Vorzeichenkonflikt ist die Information unsicher). Zusätzlich NEUTRAL, wenn: OR-Spanne unter dem 20-Sessions-Median **und** `|g| < 0,25` (ruhiger Tag, Gao: Effekt dort nicht signifikant); oder wenn ein Hochimpact-Termin im Handelsfenster liegt (Anzeige "Ereignis", Bias eingefroren bis nach der Meldung).
- **Alternative (vorab zu testen, nicht zu wählen):** Variante B ersetzt D durch `sign(Preis - PDC)` (Baltussen-rROD) und lässt G weg. Beide Varianten werden vorab registriert und auf getrennten Daten verglichen.
- **Gewichte alle gleich 1:** Mit der vorhandenen Evidenz lässt sich keine feinere Gewichtung rechtfertigen. Ungleiche Gewichte wären erfundene Genauigkeit.

### 8.2 Ehrliche Einordnung der Anzeige
- Label: "Bias (Kontext, für 3-4 h unbelegt)". Keine Prozentzahlen. Keine Farbe, die wie ein Handelssignal wirkt.
- Eigene Plausibilitätsrechnung der Stufe 1 [EIGEN, Tagesdaten, nur Open-zu-Close, Kosten ignoriert]: bullisch (S1 >= 2) gegen bärisch (S1 <= -2): SPY -3,8 gegen -4,9 bp (t +0,1), QQQ -6,4 gegen +13,3 bp (t -1,2), DAX +2,9 gegen -3,4 bp (t +0,6), GLD +5,7 gegen -2,3 bp (t +1,6); in Teilperioden wechseln Vorzeichen (z. B. DAX 2020-2026 bullisch -5,3, bärisch +25,8 bp). **Der Vorab-Score zeigt in Tagesdaten keine belastbare Trennung.** Er ist daher bis zum eigenen Intraday-Test nur Information.

### 8.3 Zeitliche Verfügbarkeit

| Komponente | Vor der Eröffnung | Nach 5-15 Min | Nach 30 Min | Nach 60 Min |
|---|---|---|---|---|
| Daily-Trend (SMA, Vortagesrichtung) | ja | | | |
| Vortags-Niveaus (PDH, PDL, PDC, CLV, Inside/Outside) | ja | | | |
| Overnight-Hoch/-Tief, Overnight-Richtung | ja | | | |
| Gap | bei Eröffnung, Vorschau pre-market | | | |
| Wochentag, Ereignis-Kalender | ja | | | |
| Open-Drive-Typ | | ja (grob) | | |
| Open-Test-Drive, Rejection-Reverse | | | ja | |
| OR-Richtung (D), r1 nach Gao | | | ja | |
| IB-Breite, IB-Erweiterung | | | | ja |
| Open relativ zur Value Area | ja (Eröffnungsort) | | | |
| rROD (laufend, Baltussen) | | laufend | laufend | laufend |

---

## 9. Eigene Rechnung: Methode und Grenzen [EIGEN]

- Daten: Yahoo Finance über `yfinance`, **Tages**-OHLC (roh, nicht dividendenbereinigt), SPY und QQQ ab 1999, ^GDAXI (Index, nicht Future) ab 1999, GLD ab 2004-11, bis 2026-11-06. Skripte: `C:\Users\spide\Desktop\Projekte\Quant-Lab\research\intraday\R8_code\` (`dl.py`, `an.py`, `gap2.py`, `sc.py`). Rohdaten nicht gespeichert (neu ladbar).
- Merkmale (alle mit Daten bis zum Vortag bzw. zur Eröffnung berechnet): Gap in ATR14 (True Range der Vortage), CLV des Vortags, Inside Day, Vortagesschluss gegen SMA20/SMA50, Vortagesrichtung. Ziel: Open-zu-Close-Rendite. Zeiträume: 1999-2011, 2012-2019, 2020-2026, Gesamt. Vergleich der Mittelwerte mit Welch-t.
- **Grenzen:** (1) Tagesdaten, kein Intraday: Das 3-4-h-Fenster ist nicht abgebildet. (2) Kosten nicht berücksichtigt. (3) **Mehrfachtest:** 5 Merkmale x 4 Märkte x 4 Zeiträume = 80 Vergleiche; bei 5 % erwartet man ca. 4 zufällige |t| >= 2. Gefunden wurden 11 (überlappende Zeiträume, nicht unabhängig): CLV bei QQQ/SPY (Gegenrichtung), Gap bei DAX/GLD/SPY. Das ist etwas mehr als Zufall, aber keine Validierung. (4) Schwellen (0,25 ATR, 0,33/0,67) vorab gewählt, nicht optimiert, aber ohne Hypothesen-Eintrag in `docs/HYPOTHESEN.md`. Das Ergebnis ist **explorativ** und darf nicht als Bestätigung dienen. (5) ^GDAXI-Eröffnungskurse vor 2012 zeigen eine auffällige Asymmetrie (Fortsetzung deutlich häufiger als Füllung, 0,84 gegen 0,65 im Bucket 0,1-0,25 ATR); vermutlich Artefakt der Indexberechnung (Eröffnungswert aus nicht aktualisierten Kursen), **nicht geprüft**. (6) GLD ist ein ETF mit US-Handelszeit, nicht Spot-Gold. (7) SPY-Eröffnungswerte bei Yahoo nicht gegen Primärquelle geprüft.
- Reproduzierbarkeit: Kommandos `python -I dl.py`, dann `an.py`, `gap2.py`, `sc.py`.

### Vorschlag für den Test vor Verwendung (nach Regel 3 in CLAUDE.md in `docs/HYPOTHESEN.md` eintragen, bevor gerechnet wird)
- Daten: 5-Min-Kerzen NQ/ES (nicht Yahoo; z. B. Databento/Kibot, kostenpflichtig, daher Rückfrage nötig) oder die TradingView-eigene Historie über ein Logging-Skript (begrenzt auf die verfügbaren Kerzen).
- Zielgrößen: (a) Vorzeichen und Größe der Rendite von 10:30 bis 13:30 NY und (b) der Netto-R der bestehenden Signale getrennt nach Bias-Stufe.
- Abbruchkriterium (Vorschlag): Die Differenz bullisch minus bärisch in (a) muss auf Daten **nach 2022** (nicht zur Auswahl genutzt) positiv sein mit t >= 2; sonst bleibt der Bias reine Anzeige.

---

## 10. Konkrete Empfehlungen für Full und Lite

**Lite:** Ein Wort: BULLISCH / BÄRISCH / NEUTRAL (nur Betrag >= 2) plus PDH/PDL-Linien und ein Gap-Hinweis. Keine Untermenüs. Keine Auswirkung auf Signale.
**Full:** Tabelle der drei Punktkomponenten plus Anzeigeinfos (CLV, Inside/Outside Day, Overnight-Hoch/-Tief, IB-Breite relativ, Eröffnungstyp als reiner Text, Ereignis-Flag, Wochentag), Stufe 1 vor Open, Stufe 2 nach 30 Min. Statistik-Spalte "Bias passte / passte nicht" aus den eigenen Handelstagen des Charts, um die Hypothese live zu prüfen (Zählwerk im Indikator).
**Beide:** Bias nur Weicher-Punkt in Signalzähler (R6, Empfehlung 1), keine Sperre. Bias wird bei jeder Änderung der Eingaben neu berechnet; Look-ahead-sicher (`lookahead_on` nur mit `[1]`).

---

## 11. Was ich NICHT finden oder prüfen konnte

- Direkter Test, dass irgendein Tagesbias die Rendite im 3-4-h-Fenster (Mitte des Tages) vorhersagt (keine Studie; eigene Rechnung nur auf Tagesdaten Open-zu-Close).
- IB-Statistiken (Erweiterungsquoten, IB-Breite gegen Tagesspanne): keine dokumentierte Zahl. Blog-Test SPY 2004-2019 nicht abrufbar.
- Dalton-Eröffnungstypen: keine statistische Untersuchung. 80-%-Regel: nur Forenangaben (62 % gegen 80 %), Seiten nicht geöffnet.
- Gap-Füllung für ES/NQ aus begutachteter Quelle: Nova-SBE-Masterarbeit (Zugriff durch Bot-Schutz blockiert). Vorhanden nur Praktiker (MyPivots 2002-2004, BacktestingMax 2020-2025).
- ICT-Tagesbias: kein Backtest; nicht selbst getestet.
- Zeitschriftenfassung und Zahlen von Li/Sakkas/Urquhart (Zugriff blockiert), Hurst/Ooi/Pedersen-Zahlen, Kim/Tse/Wald, MDPI-Studie, Boyarchenko-Zusammenhänge zur Overnight-Richtung (nur Suchzusammenfassungen).
- 15-Jahres-Studie zu Intraday-Umkehr an Index-Futures (Zugriff 403).
- Wochentags-Effekte für Open-zu-Close bei Index-Futures nach 2000 (begutachtet).
- Echte Intraday-Tests (5-Min) für Score-Varianten: nicht möglich ohne Daten; yfinance liefert 5-Min nur für die letzten Wochen.
- Pine-Snippets sind nicht in TradingView kompiliert.

---

## 12. Abschlusstabelle

| Befund | Beleg (stark/schwach/keine) | Folge für den Indikator |
|---|---|---|
| Trend-Persistenz über 1-12 Monate in 58 Futures (Moskowitz et al. 2012, 1985-2009) | stark (Monatshorizont) | Daily-Trend nur als Kontext-Punkt T, nicht als Tagesrichtung |
| Daily-Trend (SMA20/50) sagt Open-zu-Close am selben Tag voraus | keine (eigene Rechnung: |t| <= 1,1; Literatur: nicht getestet) | Gewicht 1, löst allein keinen Bias aus |
| Schlusslage des Vortags (CLV) sagt Folgetag voraus | schwach (CXO: Korrelation 0,02; Umkehr nach schwachem Close seit 2000; eigene Rechnung Gegenrichtung bei SPY/QQQ, 2012-2019 nicht signifikant) | Nicht im Score; als Info anzeigen |
| Inside Day bringt größere Spanne/Richtung am Folgetag | keine (Crabel 1982-87 alt; eigene Rechnung: keine Spannenvergrößerung bei SPY) | Nur Anzeige |
| Overnight-Drift (02:00-03:00 ET, 3,7 % p.a., Sharpe 1,1 vor, -0,5 nach Spread) | stark (Existenz), nach Kosten null | Außerhalb unseres Fensters; keine Regel |
| Overnight-Richtung sagt US-Tag voraus | keine (nicht getestet; Aktien-Querschnitt: Umkehr) | Overnight-Hoch/-Tief nur anzeigen, nicht werten |
| Gap-Füllung 76 % (ES 2002-04), 58 %/52 % (MNQ/MES 2020-25) | keine (Praktiker, "berühren irgendwann", Mechanik der Spanne; eigener Placebo-Test: Überschuss nur bei SPY/QQQ, 5-10 pp) | Gap anzeigen, keine Fill-Regel |
| Gap-Fill-Fade handelbar | keine (Mesfin: netto -1,92 Pkt, t -0,44; BacktestingMax: in keinem Markt beide Teilperioden positiv) | Keine Gegen-Gap-Signale |
| Gap-Fortsetzung / Gap-Richtung sagt Open-zu-Close voraus | schwach (eigene Rechnung SPY/DAX/GLD t 1,7-2,4, bei Indizes nach 2012 weg; MNQ-Beinahe-Treffer t 1,46, n 35) | Komponente G mit Gewicht 1, nur Weicher-Punkt |
| Dalton-Eröffnungstypen und 80-%-Regel | keine (Lehrbuch/Foren, 62 % statt 80 % in einer Rückrechnung) | Nur beschreibendes Label, ohne Punkte |
| Initial-Balance-Erweiterungsquoten | keine (keine nachvollziehbare Zahl gefunden) | IB-Linien anzeigen; Statistik aus eigenen Daten sammeln |
| Erste Halbstunde sagt letzte Halbstunde voraus (R² 1,6 %; Sharpe 1,08 brutto, 0,73 nach Spread; stärker bei hoher Eröffnungsvolatilität) | stark (Existenz), schwach (Nutzbarkeit) | Komponente D mit Volatilitäts-Tor; Hinweis auf Schlussfenster |
| Erste Halbstunde sagt Mitte des Tages (3-4 h) voraus | keine (nicht getestet) | Bias als "unbelegt für 3-4 h" kennzeichnen |
| ORB-Richtung der ersten 5-Min-Kerze trägt Information (ca. +0,1 R vs. Zufall, netto aber ca. 0) | schwach (Blog-Nachbau, Paper-Replikation brutto) | Information in D enthalten; kein eigenständiges Signal |
| Vorab-Score G+T trennt bullische von bärischen Tagen | keine (eigene Rechnung: t +0,1 / -1,2 / +0,6 / +1,6) | Bias nicht als Sperre; Test in Abschnitt 9 vor Verwendung |
| "ICT Daily Bias" (Vortageshoch/-tief als Liquiditätsziel) | keine | Nicht im Score; PDH/PDL nur als Referenzlinien |
| Wochentag: Overnight-Drift jeden Tag; negative Öffnungsstunde nur Do/Fr (NY Fed) | schwach (eine Studie, 1998-2020, Futures) | Keine Wochentagsregel |
| Ereignistage verstärken Intraday-Momentum / kein Post-News-Drift | schwach (Gao: wenige Tage; Mesfin: t 0,14-0,69) | Ereignis als Risiko-Flag, bei Termin im Fenster NEUTRAL |
| Volatilitäts-Clustering (Vortagsspanne sagt heutige Spanne voraus; Corsi 2009) | stark (Existenz; nur Abstract gelesen) | Aktivitäts-Flag (OR-Spanne gegen 20-Sessions-Median) als Tor und Neutral-Regel |
| Kosten fressen alle gefundenen Intraday-Effekte (NY Fed, Gao, ORB-Nachbau) | stark | `costPts` ungleich 0; Netto-R als Hauptzahl; Bias nie ohne Kostenrechnung bewerten |

---

## 13. Quellenliste

1. Moskowitz, Ooi, Pedersen (2012), JFE 104(2), 228-250. https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:228-250 ; https://fairmodel.econ.yale.edu/ec439/jpde.pdf
2. Hurst, Ooi, Pedersen (2017), JPM. https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing?aqrPDF=1
3. Gao, Han, Li, Zhou (2018), JFE 129(2). https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414 (Details R6)
4. Baltussen, Da, Lammers, Martens (2021), JFE 142(1). https://econpapers.repec.org/RePEc:eee:jfinec:v:142:y:2021:i:1:p:377-403 ; https://www3.nd.edu/~zda/intramom.pdf
5. Boyarchenko, Larsen, Whelan, "The Overnight Drift", NY Fed Staff Report 917. https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf
6. Lou, Polk, Skouras (2019), JFE 134(1), 192-213. https://researchonline.lse.ac.uk/id/eprint/87481
7. Mesfin (2026), arXiv 2605.04004. https://arxiv.org/pdf/2605.04004
8. BacktestingMax, Overnight Gap Fill. https://www.backtestingmax.com/backtests/overnight-gap-fill
9. MyPivots Gap Fill. https://mypivots.com/gapfill
10. CXO Advisory, Are Strong or Weak Daily Closes Predictive? https://www.cxoadvisory.com/technical-trading/are-strong-or-weak-daily-closes-predictive/
11. Zarattini, Aziz, Barbon (2024), SFI Research Paper 24-97. https://ideas.repec.org/p/chf/rpseri/rp2497.html
12. MQL5-Blog, ORB-Replikation auf fünf Indizes (25.09.2026). https://www.mql5.com/en/blogs/post/776235
13. Crabel, Inside day patterns in the S&P. https://store.traders.com/-v07-c11-insided-pdf.html
14. LuxAlgo, Open Types. https://www.luxalgo.com/library/concept/open-types/ ; ICT Daily Bias. https://www.luxalgo.com/library/indicator/R4Jv6gnc-ict-daily-bias/
15. NexusFi/futures.io, 80-%-Regel. https://nexusfi.com/a/concepts/80-percent-rule ; https://futures.io/traders-hideout/30847-80-percent-market-profile-rule-2.html
16. Traders.com, Understanding Market Profile Part 6. https://store.traders.com/traderscom/-v07-c04-underst-pdf.html
17. Corsi (2009), J. Financial Econometrics 7(2), 174-196. https://papers.ssrn.com/abstract=1365738
18. MDPI, Overlapping returns and TSM. https://www.mdpi.com/1911-8074/19/1/46
19. Frühere Arbeiten: R1 (Abschnitte 2.8, 3, 4), R5 (Abschnitt 3), R6.
