# R10 - Kursmarken im Tagesverlauf: Wie verhalten sich Index-Futures/-CFDs und XAUUSD an Vortages-, Nacht-, IB-, OR-, Wochen-, Runde-Zahlen- und VWAP-Marken?

Stand: 2026-11-07. Recherche per Websuche und Seitenabruf. Drei Volltexte lokal gelesen (Osler 2000, Osler 2001-Arbeitspapier, Aggarwal/Lucey 2005-Arbeitspapier), ein Preprint teilweise (Chung/Bellotti). Alles andere ist Abstract, Sekundärquelle oder Praktiker-/Anbieterseite. Alle Zahlen stammen aus den genannten Quellen. Eigene Rechnungen sind als **[EIGENE RECHNUNG]** markiert. Keine Anlageberatung.

**Kennzeichnung der Quellenlage**
- [VOLLTEXT] = PDF von mir gelesen (Tabellen teils verrutscht; dann Fließtext).
- [ABSTRACT] = nur Abstract/Katalogeintrag/Suchausschnitt gesehen.
- [WEB] = Webseite per Abruf-Tool gelesen. Das Tool fasst mit einem kleinen Modell zusammen, die Zahlen sind nicht am Original gegengeprüft.
- [PRAXIS] = Praktiker-Auswertung ohne Peer-Review (Blog, Forum, Hobby-Dashboard).
- [VENDOR] = Anbieter, der etwas verkauft (Indikator, EA, Statistik-Abo). Eigeninteresse.
- [PAYWALL] = nur frei sichtbarer Ausschnitt.

**Beleg-Stufen:** stark = mehrere unabhängige, begutachtete Studien, Out-of-Sample; schwach = eine Studie, nur Abstract/Sekundärquelle, alt, anderer Markt oder nur vor Kosten; keine = nichts Belastbares gefunden.

---

## 0. Kurzfazit

1. **Peer-Review-Evidenz zu "Kursmarken wirken" gibt es fast nur für FX und ist klein.** Osler (2000): Marken, die sechs Banken/Händler täglich veröffentlichen, stoppen Intraday-Trends in 60,8 % der Fälle, zufällige Marken in 56,2 %. Das sind +4,6 Prozentpunkte, bei Kursen von 1996-98 und mit einer schwachen "Bounce"-Definition (15 Minuten später noch auf der richtigen Seite der Marke). Für Index-Futures und Gold intraday gibt es **keine** begutachtete Studie, die Vortageshoch/-tief, Overnight-Hoch/-tief, IB, OR, Wochenmarken oder VWAP testet.
2. **Runde Zahlen** haben den besten Mechanismus-Beleg (Osler 2003: Take-Profit-Orders klumpen bei "00", Stop-Loss-Orders knapp dahinter; Kavajecz/Odders-White 2004: Marken fallen mit Tiefenspitzen im Orderbuch zusammen). Der gemessene Handelseffekt ist klein (+4,6 Prozentpunkte Bounce-Häufigkeit; nach einem Bruch nur 0,0014 % Zusatzbewegung in 30 Minuten). Für Indizes sind die Befunde gemischt (Cyree et al. 1999 ja; Koedijk/Stork 1994 und Mitchell 2001 nein), für Gold gibt es Belege für Hunderter-Marken bei Tagesdaten, bei 15-Minuten-Daten schwächer.
3. **Alle "Wahrscheinlichkeiten", die Anbieter und Foren nennen, lassen sich fast vollständig durch reine Zufallsbewegung mit Tagesvolatilitätsprofil erklären** (eigene Simulation, Abschnitt 4). Beispiele: Vortageshoch oder -tief wird an ca. 87-90 % der Tage getroffen (Zufall: 90-91 %). Mindestens eine IB-Seite fällt an 97-99 % der Tage (Zufall mit U-förmiger Volatilität: ca. 98,6 %). Beide IB-Seiten an 26-40 % der ES-Tage (Zufall: 30 %). Das sind Beschreibungen der Volatilität, keine handelbaren Vorhersagen.
4. **Lückenschluss:** alle Quellen zusammen: kleine Lücken füllen sich am selben Tag zu 85-93 %, "bedeutende" Lücken nur zu ca. 40-54 %, alle Lücken zusammen 60-76 %. Die Definition (Berührung des Vortagesschlusses irgendwann in der Handelszeit) macht daraus **keinen** handelbaren Rückläufer; ein DAX-Gap-Fade-Test zeigte Verluste.
5. **Pivot-Punkte** sind laut den beiden einzigen Tests kaum besser als Zufall (ES: Tageshoch im Pivot-Band 34,6 % gegen 34,2 % Zufall). Fibonacci-Pivots schnitten in Bulkowskis Test am schlechtesten ab.
6. **Für Wochenmarken und VWAP als Unterstützung/Widerstand fand ich keinen nachprüfbaren Beleg.** Die Zahlen, die kursieren (Reddit 83 %, TradingView-Skripte), sind nicht abrufbar oder nicht prüfbar.

---

## 1. Peer-reviewed bzw. institutionelle Studien (Quellenklasse A)

### A1. Osler (2000), "Support for Resistance: Technical Analysis and Intraday Exchange Rates" [VOLLTEXT]
- **Quelle:** FRBNY Economic Policy Review 6(2), Juli 2000, S. 53-68. https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.html (PDF: https://resources.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.pdf). Institutionelle Reihe der Fed, kein Fachjournal mit Gutachtern im üblichen Sinn.
- **Markt/Zeitraum/Stichprobe:** USD/DEM, USD/JPY, GBP/USD; Handelstage Januar 1996 bis März 1998 (28 Monate); 1-Minuten-Indikativkurse 9:00-16:00 New York. Marken: täglich veröffentlicht von sechs Firmen (16 Firma-Währung-Paare). Trefferzahlen je Paar von 859 bis 8.111.
- **Definition:** "Hit" = Kurs kommt auf 0,01 % an die Marke. "Bounce" = 15 Minuten später liegt der Kurs noch auf der richtigen Seite der Marke (Alternativen 0,00 %, 0,02 %, 30 Minuten gaben dasselbe Bild). Vergleich gegen 10.000 Sätze zufälliger Marken (Bootstrap).
- **Zahlen:** Bounce-Häufigkeit zufällige Marken **56,2 %**, veröffentlichte Marken **60,8 %** im Mittel. Vorsprung DEM +4,2, JPY +5,6, GBP +4,0 Prozentpunkte. In allen 16 Paaren lag die veröffentlichte Marke vorn; signifikant (5 %) in allen außer 3 Paaren. Wirkung hielt mindestens 5 Handelstage nach Veröffentlichung. Die von den Firmen mitgelieferte "Stärke" der Marke war **nicht** aussagekräftig. In der zweiten Hälfte der Stichprobe (höhere Volatilität) war der Vorsprung in der Hälfte der Fälle nicht mehr signifikant. **70 %** der veröffentlichten Marken enden auf 0, **96 %** auf 0 oder 5 (Zufall: 10 % bzw. 20 %).
- **Grenzen:** Definition von "Bounce" ist schwach (Basis 56 %, nicht 50 %). Marken stammen von Händlern, nicht aus Vortagesdaten. Kein Kostenabzug, kein Handelssystem.
- **Beleg:** schwach bis mittel für FX 1996-98; keine Übertragung auf Index/Gold belegt.

### A2. Osler (2003), "Currency Orders and Exchange Rate Dynamics" [VOLLTEXT des FRBNY-Arbeitspapiers sr125 vom März 2001; Journalfassung nur Abstract]
- **Quelle:** Journal of Finance 58(5), 1791-1819. https://econpapers.repec.org/RePEc:bla:jfinan:v:58:y:2003:i:5:p:1791-1819 ; Arbeitspapier: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf
- **Daten:** 9.667 Stop-Loss- und Take-Profit-Orders einer großen Devisenhandelsbank, 1.9.1999 bis 11.4.2000; USD/JPY 43 %, EUR/USD 33 %, GBP/USD 24 %.
- **Zahlen:** Ca. **8,7 %** der Orders liegen bei Kursen mit Endziffern "00" (Zufall ca. 1 %). Take-Profit-Orders klumpen bei "00" stärker als Stop-Loss-Orders (Signifikanz 1,1 %). Stop-Loss-Kauforders liegen gehäuft **knapp über** runden Zahlen, Stop-Loss-Verkaufsorders knapp darunter. Steigt der Kurs auf eine runde Zahl, werden im Mittel ca. 2,8 % der Stop-Loss-Kauforders ausgelöst gegen 10,5 % der Take-Profit-Verkaufsorders: dort dominiert Gegenfluss, daher "halb reflektierende Barriere". Im Text zitiert (aus Osler 2001, nicht direkt gelesen): bei echten Kursen steigt die Bounce-Häufigkeit an runden Zahlen um **4,6 Prozentpunkte** (DEM, JPY, GBP); nach einem Hit **ohne** Bounce ist die Bewegung der nächsten 30 Minuten nur um **0,0014 %** größer als bei zufälligen Marken (zufällige Marken: 0,0063 %).
- **Grenzen:** Eine Bank, 7 Monate. Die Autorin schreibt selbst, dass sich nicht beweisen lässt, dass das Orderbuch repräsentativ ist.
- **Beleg:** schwach bis mittel für den Mechanismus in FX.

### A3. Osler (2005), "Stop-loss orders and price cascades in currency markets" [ABSTRACT/Arbeitspapier-Abstract]
- J. Int. Money and Finance 24(2), 219-241. https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.html
- Kurse trenden schneller, wenn sie Niveaus erreichen, an denen Stop-Loss-Orders dokumentiert klumpen. Die Wirkung hält Stunden, nicht Tage. Passt zur 3-4-h-Haltedauer, aber ohne Zahl für uns.
- **Beleg:** schwach (Mechanismus, FX, eine Bank).

### A4. Kavajecz, Odders-White (2004), "Technical Analysis and Liquidity Provision" [ABSTRACT]
- Review of Financial Studies 17(4), 1043-1071. https://ideas.repec.org/a/oup/rfinst/v17y2004i4p1043-1071.html
- Unterstützungs-/Widerstandsmarken fallen mit **Spitzen der Tiefe im Limit-Orderbuch** zusammen. Die Marken zeigen also, wo schon Liquidität liegt. Daten, Zeitraum und Stichprobengröße konnte ich nicht prüfen (Volltext hinter Bezahlschranke). Eine Replikation an der Taiwan Stock Exchange berichtet ähnliche Ergebnisse (laut Suchausschnitt, chinesischsprachig, nicht geprüft).
- **Beleg:** schwach (nur Abstract; Aktien, nicht Futures/CFD).

### A5. Chung, Bellotti (2021), "Evidence and Behaviour of Support and Resistance Levels in Financial Time Series" [VOLLTEXT, teilweise; Preprint]
- arXiv:2101.07410. https://arxiv.org/abs/2101.07410. Ein Nachweis einer begutachteten Veröffentlichung wurde nicht gefunden.
- **Daten:** 1-Minuten-Kurse 2018 für EURUSD (372.607 Einträge), Lloyds-Aktie (127.606), Brent (307.678). Marken = lokale Hochs/Tiefs im Rückblickfenster (60 oder 240 Minuten). Daten frei (HistData, livecharts); Code nicht gefunden.
- **Befund:** Die Wahrscheinlichkeit, dass der Kurs erneut an der Marke abprallt, liegt über 0,5, steigt mit der Zahl früherer Abpraller und ist höher als bei vermischten (geshuffelten) Renditen. Sie **zerfällt mit dem Alter**: bei EURUSD fällt die Abprall-Wahrscheinlichkeit von Marken mit 1 früherem Abpraller bei ca. 350 Minuten Rückblick auf 0,5; Marken mit 4 früheren Abprallern erst bei ca. 900 Minuten. Die genauen Wahrscheinlichkeiten stehen nur in Grafiken, die ich nicht ablesen konnte.
- **Beleg:** schwach (Preprint, ein Jahr, drei Werte, kein Gold/Index).

### A6. Gold und runde Zahlen
- **Aggarwal, Lucey (2007)**, Review of Financial Economics 16(2), 217-230. https://econpapers.repec.org/RePEc:wly:revfec:v:16:y:2007:i:2:p:217-230 ; Arbeitspapier (Volltext gelesen): https://www.tcd.ie/triss/assets/PDFs/iiis/iiisdp53.pdf [VOLLTEXT, Arbeitspapier v2.4 Jan. 2005]. **Daten:** London AM Fix 2.1.1980-31.12.2000 (5.478 Punkte); COMEX Cash/Futures 2.1.1982-28.11.2002 (5.255); UBS 15-Minuten-Daten 28.8.2001-9.1.2003 (12.938 Punkte). **Befund:** Marken bei Hundertern ($200, $300 ...) sind in Tagesdaten belegt (weniger Kurswerte direkt an der Marke). Bei den 15-Minuten-Daten ist der Befund schwächer ("vielleicht eine Frage des Zeitraums"). Mittelwert-Effekte wenig signifikant, **sehr starke** Änderungen der Varianz in der Nähe und beim Überqueren der Marken. Erklärungskraft niedrig.
- **O'Connor, Lucey (2016)**, Finance Research Letters 17, 135-140. https://econpapers.repec.org/RePEc:eee:finlet:v:17:y:2016:i:c:p:135-140 [ABSTRACT]. Gold: Preise enden seltener auf 0 und 00. Silber: keine signifikanten Barrieren. (Ein Suchausschnitt nannte Daten 1975-2015; nicht bestätigt.)
- **Beleg:** schwach bis mittel für "Gold hat Barrieren bei Hundertern" (Tagesdaten, alte Daten); keine für ein Handelssignal.

### A7. Runde Zahlen in Aktienindizes [ABSTRACT bzw. Suchausschnitt]
- Cyree, Domian, Louton, Yobaccio (1999), Review of Financial Economics 8(1), 73-91. https://econpapers.repec.org/RePEc:wly:revfec:v:8:y:1999:i:1:p:73-91: acht Indizes, Vielfache von 100; bei 5 von 8 Indizes höhere bedingte Mittelwerte nach Aufwärtsüberschreitung, bei 7 von 8 Varianz-Effekte.
- Koedijk, Stork (1994) fanden keinen Beleg (laut Aggarwal/Lucey-Arbeitspapier). Mitchell (2001), J. Futures Markets 21(5), 395-428: kein Beleg, dass Klumpung/Barrieren aus einer natürlichen Ordnung der Zahlen entstehen. https://econpapers.repec.org/RePEc:wly:jfutmk:v:21:y:2001:i:5:p:395-428 . Sonnemans (2006), Eur. Econ. Review 50(8): Hypothese "Zielmarken" verworfen, "Odd-Price" bestätigt (Holland 1990-2001). https://dare.uva.nl/id/002f1717-0508-4db8-bdb0-f8606d283ec5
- **Beleg:** schwach, gemischt. Für Index-Futures intraday keine Studie gefunden.

### A8. Trading-Range-Break (Vorstufe des "Hochausbruchs") [ABSTRACT]
- Brock, Lakonishok, LeBaron (1992), J. Finance 47(5), 1731-64, Dow Jones 1897-1986: Kauf-Signale (u. a. Ausbruch über das Hoch der letzten Wochen) brachten höhere Renditen als Verkaufssignale. https://econpapers.repec.org/RePEc:bla:jfinan:v:47:y:1992:i:5:p:1731-64. Tagesdaten, 30+ Jahre alt; keine Prüfung auf Kosten und Datenschnüffeln durch mich (siehe R1). Für Intraday nicht verwendbar.

---

## 2. Transparente Großstichproben mit Code/Daten (Quellenklasse B)

**Ehrlich: Für die gefragten Marken habe ich keine einzige Statistik gefunden, die Daten und Code offenlegt und unabhängig ist.** Am nächsten kommen:
- Chung/Bellotti (A5): Algorithmus im Papier, Daten frei, Code nicht gefunden.
- GitHub-PR zachisit/july-backtester #400 (Opening Range ES, **Nullergebnis**; Repo-Autor zog den PR zurück): ES-1-Minuten-Daten ab 17.9.2024 (Polygon), **516 Sitzungen**, OR 15/30 Minuten, Handel bis 11:00 bzw. Schluss. 11 von 12 Konfigurationen verlieren, immer-Long ab 09:45 schlägt alle; Gegenhandeln ("Fade") verlor noch deutlicher (t bis -5,54); Folgen ca. 0. Kosten ca. 1 Tick je Seite. https://github.com/zachisit/july-backtester/pull/400 [WEB]. Nur 2 Jahre, ein Autor.
- R5 enthält zwei weitere GitHub-Nachbauten (VigorTas, giovannibrusco) zur Noise-Band-Strategie; nicht hier wiederholt.

---

## 3. Praktiker-Statistiken je Marke (Quellenklasse C) und Anbieter (Klasse D)

### 3.1 Vortageshoch/-tief (PDH/PDL) und Vortagesschluss
| Quelle | Markt, Zeitraum, n | Zahl | Klasse |
|---|---|---|---|
| Steenbarger/TraderFeed, https://traderfeed.blogspot.com/2007/10/intraday-movement-in-s-500-index.html | SPY, seit 2004 bis Okt. 2007, **961 Tage**, volle Handelstage | Handelte über Vortageshoch: 516 (**53,7 %**); unter Vortagestief: 433 (**45,1 %**); Hoch oder Tief gebrochen: 832 (**86,6 %**); beides (Außentag): 117 (12,2 %); Innentag: 129 (13,4 %). Schloss über Vortageshoch: 274 (28,5 %); unter Vortagestief: 211 (22,0 %). Nach "starkem" Schluss (obere Tageshälfte): am Folgetag über Vortageshoch 378 von 554 (68 %); nach schwachem Schluss: unter Vortagestief 244 von 407 (60 %) [Prozente eigene Rechnung aus den Zählwerten] | PRAXIS/WEB |
| Trade That Swing (Cory Mitchell), https://tradethatswing.com/high-probability-stock-market-statistics/ , Post vom 26.2.2026 | SPY, "letzte sechs Monate", n nicht genannt | Öffnet SPY innerhalb der Vortagesspanne: **86 %** Berührung von Vortageshoch oder -tief. Öffnet über dem Vortageshoch: 71 % Rückkehr bis zum Hoch; Wirkung fällt, wenn der Abstand mehr als ca. 0,2 % beträgt | PRAXIS/WEB |
| NexusFi-Forum (Suchausschnitt; Seite lieferte 403): "96 % von 1.400 Tagen" ES, Tagessitzung berührt Overnight-Hoch ODER -Tief; **27 %** beides | ES, ca. 1.400 Tage, Zeitraum unbekannt | s. 3.2; Quelle ist ein einzelner Foren-Beitrag, Methode unbekannt | PRAXIS, UNGEPRÜFT |
| Linnsoft-Hausaufgabe-Seite https://linnsoft.com/homework | ES, Tagessitzung | "Preis berührte den Vortagesschluss an 1.048 von 1.803 Tagen (**58,1 %**)"; Zeitraum nicht genannt; Zahl stammt von einer Seite, deren Zuordnung unklar war | PRAXIS/WEB, schwach |
| TradingView "Daily High/Low probability zones" (lucymatos) https://www.tradingview.com/script/eLZlBxhi-Daily-High-Low-probability-zones/ | beliebiger Chart | Indikator rechnet live aus der Chart-Historie (Standard 250 Tage), nennt **keine** festen Zahlen | VENDOR (Werkzeug, kein Ergebnis) |

**Vergleich mit Zufall [EIGENE RECHNUNG, Abschnitt 4]:** Zufallsbewegung liefert Vortageshoch ca. 50 %, Vortagestief ca. 50 %, eines von beiden 90-91 %, beide ca. 9-10 %. Die SPY-Werte 53,7 / 45,1 / 86,6 / 12,2 liegen in der Nähe. Der Unterschied (mehr Innentage als bei Zufall: 13,4 % gegen ca. 9 %) ist klein. Fazit: Die Vortagesspanne wird nahezu jeden Tag berührt, **weil die Tagesspanne größer ist als der Abstand**, nicht weil sie magnetisch wäre.

### 3.2 Overnight- (Globex-/Asien-) Hoch/-tief
- ES, ca. 1.400 Tage: Tagessitzung berührt Overnight-Hoch oder -Tief an 96 %, beides an 27 % [Suchausschnitt NexusFi, Original nicht abrufbar, Methode unbekannt]. Ein weiterer Ausschnitt nennt ES 2008-2012: RTH-Hoch auf/über Overnight-Hoch ca. 60 %, RTH-Tief auf/unter Overnight-Tief ca. 60 %, eines von beiden ca. 95 %; NQ: Hoch 66 %, Tief 59 %, beide 29 %. Beides nicht überprüfbar, **UNGEPRÜFT**. Die Werte sind mit Zufall vereinbar (60 + 60 - 27 = 93 %).
- Linnsoft zu Overnight-Hoch/-Tief: Beitrag verweist nur auf ein Diagramm ohne Zahlen. [WEB]
- XAUUSD: **keine** Statistik gefunden. Der Asien-Range-Breakout auf Gold (siehe 3.7) ist reines Anbieter-Backtest.

### 3.3 Initial Balance (erste 60 Minuten, ES 9:30-10:30 ET)
| Quelle | Markt, Zeitraum, n | Hoch gebrochen | Tief gebrochen | beide | keine | Klasse |
|---|---|---|---|---|---|---|
| Linnsoft "Homework #01 - IB Breakouts", https://www.linnsoft.com/videos/homework-ib-breakouts | ES, **1.000 Tage** bis 23.11.2010 | 68,2 % (nur Hoch 36,6 + beide 31,6) [eigene Summe] | 61,3 % (nur Tief 29,7 + beide 31,6) [eigene Summe] | **31,6 %** | **2,1 %** | PRAXIS/WEB |
| Chad Payne, Linnsoft/futures.io, https://www.linnsoft.com/comment/544 | ES Tagessitzung, **1.441 Tage** bis 16.10.2017 | 65,6 % (Zweitleser: 65,8 %) | 58,4 % | **26,5 %** | ca. 2,5 % [eigene Rechnung] | PRAXIS/WEB; der Beitrag nennt außerdem "nur Tief 18,7 %", das passt rechnerisch nicht (58,4 - 26,5 = 31,9 %); korrigierte Tabelle nur als Bild |
| "Initial Balance Dashboard" (TrevorTrades, Betreiber unbekannt), https://trevor-trades.vercel.app/initial-balance | ES, "10 Jahre", **2.577 Tage** (laut Suchausschnitt Aug. 2015-Aug. 2025; die Seite selbst nennt kein Datum) | 67,1 % (1.729) | 72,4 % (1.866) | **40,1 %** (1.033) | **0,6 %** (15) | PRAXIS/WEB; Quelle der Daten, Rollregel und Behandlung von Lücken nicht beschrieben |
| dieselbe Seite, NQ | NQ, 10 Jahre | | | **23,5 %** | | PRAXIS/WEB |
| edgeful (Anbieter), https://www.edgeful.com/blog/posts/initial-balance-indicator-tradingview | NQ, Newyork-Sitzung, **letzte 6 Monate**, n nicht genannt | | | Doppelbruch **15 %** an einer Stelle, **27 %** an anderer Stelle derselben Seite; Einzelbruch 80 % bzw. 73 % | keine 5 % | VENDOR; Zahlen widersprechen sich |

- **Schluss außerhalb der IB:** Für ES/NQ **keine** nachprüfbare Zahl gefunden. Das Dashboard nennt nur "IB-Schluss über/unter der IB-Mitte". Die einzige Zahl in diese Richtung ist Steenbarger (Tagesspanne, Abschnitt 3.1: 58 % der Tage, die die Vortagesspanne brechen, schlossen außerhalb).
- **Zeitpunkt des ersten Bruchs:** Linnsoft (Payne), ES, 1.810 Tage bis 27.1.2021: Erster Bruch in der ersten halben Stunde nach der IB (10:30-11:00): **63 %** (1.108 Tage; Nenner nicht genannt). Median der weiteren Höchstbewegung über dem IB-Hoch, wenn dort zuerst gebrochen: **25 Ticks** (Mittel 37, also ca. 6 ES-Punkte Median). "Break and stay": Zuerst in der Halbstunde 11:00-11:30 über das IB-Hoch: 182 Tage (10,1 %), davon blieben 24 (**13,2 %**) bis Schluss darüber. https://linnsoft.com/comment/1972 [WEB]. Kleine Zahlen, nur eine Halbstunde im Text.
- **Bedingte Zahlen des TrevorTrades-Dashboards (ES):** Schließt die IB in der oberen Hälfte: Hoch gebrochen **83,5 %**, Tief 54,0 % (n = 1.416). Schließt die IB in der unteren Hälfte: Tief **94,9 %**, Hoch 47,1 % (n = 1.161). Vergleich mit Zufall unten: Die Werte der "Long"-Seite (83,5 %) sind **reine Geometrie** (Zufall mit U-Volatilität: 83,4 %), die "Short"-Seite (94,9 %) liegt ca. 12 Prozentpunkte über Zufall (83,2 %). Ob das Marktdrift/Schiefe der Stichprobe ist oder ein Datenfehler, kann ich nicht sagen.
- **lucymatos "Initial Balance Statistical Mapping" (NQ, 2013-2025, "über 3.000 Sitzungen", Python offline gerechnet, Werte im Code fest)** nennt Erweiterungs-Perzentile über dem IB-Hoch (Median +0,31 %, 75 % +0,60 %, 90 % +1,00 %) und unter dem IB-Tief (Median -0,38 %, 75 % -0,79 %, 90 % -1,37 %). Bezugsgröße der Prozent nicht definiert, nicht nachprüfbar. https://www.tradingview.com/script/2iuvi66N-Initial-Balance-Statistical-Mapping/ [VENDOR/WEB]

### 3.4 Opening Range (erste 5/15/30 Minuten)
- **Zarattini, Aziz (SSRN 4416622) / Zarattini, Aziz, Barbon (SFI RP 24-98), "A Profitable Day Trading Strategy For The U.S. Equity Market"**: Opening-Range-Breakout, US-Aktien/ETF 2016-2023, leichte Kosten (laut Zusammenfassung 0,0005 USD/Aktie, kein Spread, kein Slippage). https://papers.ssrn.com/abstract=4416622 ; https://ideas.repec.org/p/chf/rpseri/rp2498.html [ABSTRACT/Suchausschnitt]. Autoren verkaufen Produkte (Concretum), Ergebnisse brutto.
- **Unabhängiger Nachbau (Krueger, MQL5-Blog, 25.9.2026)**: NQ, SPX, Dow, DAX, FTSE als **CFD**, Jan. 2015 bis Juni 2026, Regel des Papiers unverändert (Richtung der ersten 5-Minuten-Kerze, Stop am anderen Ende, Ziel 10R oder Schluss), ca. 2.900 Sitzungen je Markt. Brutto: NQ **+0,131 R** je Trade (Papier ca. +0,13 R), SPX +0,119, DAX +0,116. Netto nach Spread/Slippage (Anteil am Risiko 6-12 %): NQ **+0,002 R** (t = 0,0), SPX -0,081, Dow -0,081, DAX -0,038, FTSE -0,079. Regel schlägt zufällige Richtung um +0,10 bis +0,13 R in NQ/DAX/FTSE, Autor argumentiert, das sei ungefähr die Größe des Spreads. Trefferquote 20-23 %. https://www.mql5.com/en/blogs/post/776235 [WEB; Autor verkauft Prop-Firm-Tools = VENDOR]. Nur CFD-Daten, keine Futures.
- **Ausbruch aus OR ES 2024-2026**: siehe Klasse B (Nullergebnis).
- **Ergebnis:** Die Bruchhäufigkeit der OR liegt wie bei der IB nahe 100 %; die Frage ist die Richtung, und dafür gibt es netto keinen Beleg.

### 3.5 Lücken (Gap-Fill)
| Quelle | Markt, Zeitraum, n | Zahl | Klasse |
|---|---|---|---|
| MyPivots "Fading the Gap" (aus R6), https://mypivots.com/gapfill | ES, 15.1.2002-20.2.2004, **528 Lücken**, Tageskerzen | **76 %** (402 von 528) füllen sich; 1-Punkt-Lücken 93 %, 10-Punkt-Lücken 40 % | PRAXIS |
| Steenbarger/TraderFeed, https://traderfeed.blogspot.com/2006/11/do-opening-gaps-tend-to-fill.html | SPY, Mai 2003-Nov. 2006, **897 Tage**; Lücke in % der Vortagesspanne (Mittel 27 %) | Lücken < 40 % der Vortagesspanne: **717**, davon 144 offen = **80 %** gefüllt; < 20 %: 431, 51 offen = **88 %**; große Lücke nach oben (> 40 %): 99, 46 offen = ca. **54 %**; nach unten: 81, 40 offen = ca. **51 %** [Prozente eigene Rechnung aus den Zählwerten] | PRAXIS/WEB |
| Sierra Trading, Substack "Who Is Willing To Trade In The Gap", 6.9.2026, https://beyondcandlesticks.substack.com/p/who-is-willing-to-trade-in-the-gap | ES, NQ, RTY, GC; "letzte zehn Jahre"; n nicht genannt | Alle Lücken, Füllung in derselben RTH-Sitzung: ES **60 %**, NQ 61 %, RTY 63 %, **GC 49 %**. "Bedeutende" Lücken (Schwelle nicht genannt): ES **40,6 %**, NQ 42,5 %, RTY 44,8 %, GC **33,1 %**. Winzige Lücken ca. 85 %. ES Median-Lücke 11,5 Punkte, Tagesspanne ca. 43 Punkte | PRAXIS, PAYWALL (nur Anfang gelesen) |
| edgeful Blog (Anbieter), https://www.edgeful.com/blog/posts/half-gaps-vs-full-gaps , April 2026 | ES, NQ, YM, GC; **letzte 6 Monate**; n nicht genannt | Volle Füllung: ES Gap-up 64 %, Gap-down 63 %; NQ 51 % / 55 %; YM 60 % / 64 %; **GC 48 % / 35 %**. Halbe Füllung: ES 72 % / 87 %, NQ 69 % / 76 %, GC 64 % / 60 % | VENDOR |
| Kock, trading-treff.de, 20.8.2017 (DAX-Gap-Fade-Backtest), https://trading-treff.de/wissen/gap-fade-strategie-backtest-dax | DAX Xetra und FDAX, gut zwei Jahre bis 20.7.2015, Lücken > 5 Punkte, Ausstieg 17:45 | Trefferquote ca. 45 %; **Verlust ca. 35 % (Xetra), über 23 % (FDAX)**; Kosten nicht genannt; "Carter-Statistik" dort betrifft den Dow Jones | PRAXIS/WEB |

- **Zusammenfassung:** Über Quellen, Zeiträume und Märkte hinweg das gleiche Muster: Die Füllquote hängt fast nur von der **Lückengröße relativ zur Tagesspanne** ab (kleine ca. 85-93 %, große ca. 40-54 %). Gold füllt weniger (33-49 % laut zwei Quellen, beide ohne n).
- **Keine** dieser Quellen misst den Zeitpunkt der Füllung oder die Größe der Gegenbewegung vor einem Stop. Daher kein Beleg für einen handelbaren Rückläufer in 3-4 h.

### 3.6 Wochenmarken (Wochenöffnung, Vorwochenhoch/-tief)
- **Keine nachprüfbare Statistik.** Ein Reddit-Snapshot (Suchausschnitt, nicht abrufbar) behauptet für 2.509 Wochen in ES/NQ/YM/RTY, dass bei Eröffnung innerhalb der Vorwoche das Extrem auf der Seite der Mittelinie zuerst fällt (ES 83,2 %, YM 82,0 %, NQ 80,9 %), und Rückkehr zur Mitte 58-63 % nach Eröffnung außerhalb. **UNGEPRÜFT**, Methode unbekannt, 83 % ist nahe an der Geometrie-Zahl für "Kurs in der oberen Hälfte erreicht eher das obere Ende" (Zufall liefert in meiner IB-Simulation 83-88 %).
- Slope-of-Hope "ES Quantitative Analysis" (90,6 % "Wahrscheinlichkeit" für eine Long-Wochenumkehr, 3.2.2014, ohne Methode/n) ist Anbieter-Marketing und wird nicht verwendet. https://slopeofhope.com/?p=27646
- QQQ-Idee auf TradingView ("70,31 % Chance, dass das Wochentief der Vorwoche gebrochen wird") ist nicht Futures und ohne n. Nicht verwendet.

### 3.7 XAUUSD, EURUSD: Sitzungs-Spannen (Asien/London)
- MQL5-Blog "London Breakout on Gold" (13.10.2026): XAUUSD, Real-Tick Januar 2023 bis September 2026, Asien-Range 03:00-08:00 Serverzeit, Stop-Orders um 08:00, Ziel 2,5R, Schluss 21:00; **715 Trades** (Broker A), Gewinnfaktor **1,38**, Trefferquote ca. 49 %, Drawdown 17,3 %; "ungesehenes" 2026: 157 Trades, PF 1,61. Kosten nicht aufgeschlüsselt. https://www.mql5.com/en/blogs/post/777540 [WEB]. **VENDOR** (Autor verkauft den EA). Kein Beleg.
- "EURUSD bewegt sich an 70-80 % der Tage in der Asien-Sitzung innerhalb von 30-50 Pips" stammt von einer Partner-Broker-Werbeseite ohne Methode. Nicht verwendet.

### 3.8 Pivot-Punkte, Tages-Extrem-Zeit
- **MyPivots (Floor-Pivots):** ES (RTH), YM, ER2, NQ (RTH), ab 10.6.2005, **630 Handelstage**. Zählt, wie oft das Tageshoch bzw. -tief in ein Pivot-Band (±0,1 %) fällt, gegen Zufallserwartung (Band-Anteil an der S3-R3-Spanne). ES: Hoch 34,6 % gegen 34,2 % Zufall, Tief 37,3 %; YM Hoch 29,8 % (unter Zufall 32,4 %), Tief 35,9 %; NQ Hoch 24,6 % gegen 21,9 %, Tief 23,7 %. Fazit des Autors: "nur marginal wahrscheinlicher" als Zufall. https://www.mypivots.com/articles/articles.aspx?artnum=35 [WEB, PRAXIS]
- **Bulkowski (Pivots, 55 US-Aktien, 1-Minuten, Bull 2/2003-12/2005 und Bear 2/2007-2/2009):** "Halten"-Quote 51-60 % für Standard-Pivots (P, R1, S1, R2, S2), 28-36 % für Fibonacci-Pivots. Kein Zufallsvergleich im Text; Osler's Zufalls-Bounce lag bei 56 %. https://thepatternsite.com/PivotPoints.html [WEB, PRAXIS, Aktien nicht Futures]
- **Bulkowski (Zeit des Tages-Extrems, gleiche 55 Aktien, > 60.300 Tage-Minuten-Datensätze):** Tageshoch in der ersten Stunde **49 %**, Tagestief **46 %**; erste Minute 10 % / 9 %; letzte Stunde 19 % / 20 %. https://thepatternsite.com/IntradayHighLow.html [WEB, PRAXIS]. (Ein Suchausschnitt hatte diese Zahlen fälschlich als NQ-Futures ausgegeben; die Seite sagt: Aktien.)

### 3.9 VWAP als Marke
- **Keine** Studie mit Treffer-/Abprall-Quote gefunden. Das TradeStation-Whitepaper (Burke 2018) behauptet Unterstützung/Widerstand durch aktuelle und frühere VWAPs, ohne Daten. https://cdn.tradestation.com/uploads/Intraday-VWAP-Indicator-with-RadarScreen.pdf [ABSTRACT/VENDOR]. VWAP als Handelsregel siehe R5 (Noise-Band-Modell mit VWAP-Trail).

---

## 4. Eigene Zufalls-Vergleichsrechnung (Benchmark)  [EIGENE RECHNUNG]

Zweck: Prüfen, ob die Zahlen aus Abschnitt 3 nicht einfach aus Zufallsbewegung folgen. Skripte (Python, nur numpy) liegen im Arbeitsordner: `C:\Users\spide\AppData\Local\Temp\claude\81bdbca1f75f52eb\fd8c6e7d-2582-491e-b8b4-e35ec2d76021\scratchpad\rw.py`, `rw2.py`, `rw3.py`. Modell: 390 Ein-Minuten-Schritte, normalverteilt, 200.000 bis 300.000 Tage. **Das Modell ist eine Annahme, keine Marktdaten.** Der U-förmige Volatilitätsverlauf (stärkster Anfang und Ende) ist von mir gewählt; der Anteil der ersten Stunde an der Tagesvarianz (30 %) stammt **nicht** aus einer Quelle (nur Hinweis: R6 nennt "U-förmige Volatilität").

| Größe | Zufall, gleichmäßige Volatilität | Zufall, U-Volatilität (erste Stunde = 30 % der Varianz) | ES-Praktiker (Abschnitt 3.3) |
|---|---|---|---|
| IB-Hoch gebrochen | 74,5 % | 64,5 % | 65,6-72,4 % |
| IB-Tief gebrochen | 74,5 % | 64,4 % | 58,4-72,4 % |
| beide IB-Seiten | 49 % | **30 %** | **26,5-40,1 %** |
| keine IB-Seite | 0,1 % | 1,4 % | 0,6-2,5 % |
| IB schließt obere Hälfte: Hoch / Tief gebrochen | 88 % / 61 % | **83,4 % / 45,7 %** | 83,5 % / 54,0 % |
| IB schließt untere Hälfte: Tief / Hoch gebrochen | 88 % / 61 % | 83,2 % / 45,5 % | 94,9 % / 47,1 % |

| Größe (Vortag) | Zufall (Übernacht-Lücke mit 0 / 25 / 50 % der Tagesvarianz) | SPY 2004-07 (Steenbarger) |
|---|---|---|
| Vortageshoch getroffen | 49,8 / 50,2 / 50,1 % | 53,7 % |
| Vortagestief getroffen | 50,1 / 49,8 / 50,0 % | 45,1 % |
| eines von beiden | 89,9 / 90,6 / 91,4 % | 86,6 % |
| beide (Außentag) | 10,0 / 9,4 / 8,7 % | 12,2 % |

**Lesart:** Fast alles, was die Praktiker-Tabellen zeigen, ist mit Zufallsbewegung plus Tagesvolatilitätsprofil vereinbar. Die einzige auffällige Abweichung ist die Short-Seite im TrevorTrades-Dashboard (94,9 % gegen 83 %), aus einer ungeprüften Quelle. Der Nutzen dieser Zahlen für den Indikator ist **Orientierung ("so oft liegt der Kurs im Schnitt dort")**, nicht Richtungs-Edge.

---

## 5. Was lohnt sich im Indikator? Ziel, Hindernis oder Rauschen

Grundlage: Sicherheit der Daten, Wirkgröße, Haltedauer 3-4 h, Kosten. Zahlen aus Abschnitt 1-4.

**Hindernisse (Marken, an denen eine Gegenreaktion etwas wahrscheinlicher ist) und zugleich Ziele (Gewinnmitnahme davor):**
1. **Runde Zahlen, nur die großen** (XAUUSD: Hunderter und Fünfziger; EURUSD: "00" und "50"; NQ/ES/DAX: 100er/50er je nach Kursniveau). Beste Mechanismus-Evidenz, Wirkung klein (+4,6 Prozentpunkte Bounce-Quote im FX, 1996-98). Stop-Loss-Orders liegen **knapp dahinter**: also keine Stopps direkt hinter die runde Zahl legen (Osler 2003). Als Take-Profit-Marke sinnvoll (Gewinn vor der Zahl mitnehmen).
2. **Vortageshoch/-tief und Vortagesschluss.** Keine Studie zur Reaktion, aber die Marken sind gemeinsame Bezugspunkte (Osler 2000: veröffentlichte Marken übertreffen Zufall um 4-6 Prozentpunkte; ihre Herkunft waren Händler-Marken, nicht Vortagesdaten, daher nur indirekt). Als **Referenz** zeichnen. Die Statistik 86-91 % "wird getroffen" ist Zufallsniveau, kein Signal.
3. **Overnight-Hoch/-Tief** (Globex für Indizes, Asien-Spanne für Gold/FX): gleicher Status wie 2; Full ja, Lite nein.
4. **IB- und OR-Kanten** (Full) bzw. nur **OR 30 Minuten** (Lite): als Spanne zeichnen, nicht als Signal. Bruch ist nahezu sicher (97-99 %); netto kein Edge (R5, Nachbau 2015-2026: ca. 0 R).

**Ziele mit klarer Mechanik, aber ohne Edge:**
5. **Lückenschluss (Vortagesschluss)** als Ziel-Linie mit Lückengröße relativ zur Tagesspanne/ATR. Auf der Anzeige keine "Füllwahrscheinlichkeit" als Zahl behaupten; höchstens eine eigene, live aus dem Chart gezählte Quote anzeigen (siehe 6.).

**Rauschen (nicht zeichnen oder nur auf ausdrücklichen Schalter):**
6. **Pivot-Punkte** (P, R1-R3, S1-S3): Zufallsniveau (mypivots) bzw. Zufalls-Bounce-Basis (Bulkowski). **Fibonacci-Pivots**: schlechtester Wert im Test.
7. **Wochenöffnung, Vorwochenhoch/-tief**: kein Beleg. Optional, Standard aus, sehr dezent.
8. **VWAP als Wendepunkt**: kein Beleg. Als Bezugslinie (R5: Trail/Bias) belassen; keine "Abprall"-Beschriftung.
9. **Zahlenangaben wie "83 % Wahrscheinlichkeit"** aus Foren, Reddit und TradingView-Skripten: nicht in den Indikator übernehmen.

---

## 6. Empfehlung für Pine-Design (Full und Lite)

- **Lite (ruhig):** Vortageshoch, Vortagestief, Vortagesschluss (mit Lückenmarkierung), 30-Minuten-Opening-Range als Box, VWAP. Runde Zahlen aus. Keine Prozentangaben. Höchstens drei Linienfarben. Marken nur zeichnen, wenn sie innerhalb von ca. 2 ATR (Tages-ATR 14) vom Kurs liegen; sonst ausblenden (weniger Rauschen).
- **Full (alles):** zusätzlich Overnight-Hoch/-Tief (Index: Globex bis 9:30 ET, Gold/FX: Asien bis London), IB-Box (60 Minuten), die zwei nächstgelegenen runden Zahlen, Wochenhoch/-tief und Wochenöffnung (Standard aus), Pivot nur auf Schalter. Statistik-Tabelle mit **selbst gezählten** Quoten aus der geladenen Chart-Historie.
- **Selbst-Kalibrierung mit Zufalls-Benchmark (nach Osler 2000):** Der Indikator zählt für jede Markenart (PDH, PDL, ONH, ONL, runde Zahl, IB-Kante) auf dem geladenen Chart "Hits" (Kurs kommt auf x % an die Marke) und "Bounces" (15 Minuten später noch auf der richtigen Seite) und vergleicht sie mit einem **Zufalls-Satz künstlicher Marken** (zum Beispiel gleich viele Marken, um zufällige Abstände versetzt). Anzeige als "Vorsprung in Prozentpunkten". Das ist die einzige Methode in der Literatur (Osler 2000), die Marken sauber gegen Zufall prüft; sie liefert für jeden Markt und jede Zeiteinheit (5 Minuten bis 1 Stunde) eigene Werte, ohne fremde Zahlen zu behaupten. Parameter (Toleranz 0,01 % des Kurses, Horizont 15 Minuten) sind die von Osler; auf 5-Minuten-Kerzen entspricht 15 Minuten 3 Kerzen. Pine-Aufwand mittel (Arrays, feste Anzahl Marken).
- **Marke als Zone:** Toleranz in Bruchteilen von ATR einstellbar (Standard 0,05-0,1 ATR; **Annahme, nicht belegt**; Osler nutzt 0,01 % des Kurses). Für runde Zahlen eine kleine Zone **auf der Fluchtseite** der Marke einzeichnen (dort liegen die Stopps, Osler 2003).
- **Alter der Marke:** Marken aus den letzten 1-4 Stunden (Swing-Hoch/Tief) mit Alter ausblenden: Chung/Bellotti zeigen, dass die Abprall-Wahrscheinlichkeit mit dem Alter sinkt (schwacher Beleg).
- **Tagesrichtung (Bias):** Marken **nicht** in den Bias einrechnen (nach Abschnitt 4 steckt darin keine Richtungsinformation). Bias bleibt bei R6 (laufende Rendite seit Vortagesschluss als weicher Punkt).
- **Alarme:** keine "Ausbruch"-Alarme für IB/OR-Kanten (Bruch ist nahezu sicher, kein Signalwert). Sinnvoll: "Kurs nähert sich Marke (< 0,25 ATR) UND Position würde ins Ziel laufen" als Hinweis zum Gewinn sichern.
- **Gap:** Lücke nur in ATR oder % der Vortagesspanne anzeigen; Ziel-Linie; keine Füll-Prozent-Zahl.

---

## 7. Nicht verifiziert / offene Punkte

- **Osler (2001)** "Round numbers"-Arbeit (Quelle der 4,6 Prozentpunkte und der 0,0014 %): nur aus Zitat im Arbeitspapier sr125 entnommen, nicht selbst gelesen.
- **Kavajecz/Odders-White (2004):** nur Abstract. Daten, Zeitraum, Märkte unbekannt.
- **Cyree et al. (1999), Mitchell (2001), Sonnemans (2006), O'Connor/Lucey (2016):** nur Abstracts bzw. Suchausschnitte.
- **Brock et al. (1992):** nur Abstract; Out-of-Sample-Befunde (Sullivan/Timmermann/White 1999) nicht abgerufen.
- **NexusFi-Zahlen** (96 %/27 % für Overnight-Hoch/-Tief, ES 2008-2012, NQ 66/59/29 %): Seiten lieferten 403, nur Suchausschnitt. Ursprung, Zeitraum, Definition unbekannt.
- **TrevorTrades-Dashboard:** Betreiber, Datenquelle, Rollregel, Zeitraum unbekannt; nur die Seite gelesen.
- **Linnsoft-Beiträge (ES, 2010/2017/2021):** Teile der Tabellen nur als Bild; Payne-Beitrag intern widersprüchlich.
- **Linnsoft "Vortagesschluss berührt 58,1 %":** Seite ordnete die Zahl nicht klar zu.
- **TradingView "RTH Breaks + Midnight Confluence"** (Suchausschnitt: 87-93 % der Gap-down-Tage brechen das Vortages-RTH-Hoch nie, NQ/ES/GC 2016-2026): Seite im Abruf abgeschnitten, Zahl nicht bestätigt.
- **Sierra-Trading-Substack (Gap):** Bezahlschranke; Schwelle "bedeutende Lücke" und n unbekannt.
- **edgeful-Zahlen:** Anbieter, n nicht genannt, auf einer Seite widersprüchlich (IB doppelt 15 % und 27 %).
- **DAX/FDAX:** Keine Statistik zu Vortageshoch/-tief, IB, OR oder Tages-Extrem-Zeit gefunden; nur Gap-Fade-Backtest (2 Jahre bis 2015), money.it-Artikel (nicht abrufbar, HTTP 410) und Anbieter-Skripte. Der Krueger-Nachbau (DAX CFD) zur OR ist Anbieter.
- **XAUUSD intraday:** Keine Statistik zu Vortageshoch/-tief, Overnight, IB gefunden. Gap-Quoten (33-49 %) nur aus zwei Quellen ohne n.
- **Wochenmarken, VWAP:** nichts Belastbares (Abschnitt 3.6, 3.9).
- **"Schluss außerhalb der IB" und "Anteil der Tage, an denen Vortageshoch/-tief gehalten und umgekehrt wurde (Reversal nach Bruch)":** für ES/NQ/DAX/Gold nicht gefunden.
- **Zeitraum nach 2024:** Alle IB- und Vortags-Statistiken sind älter oder ohne klaren Zeitraum; ob sich die Quoten nach der Rauschband-Wende 2024/25 (R5) verändert haben, ist offen.
- Meine eigene Simulation setzt gleichmäßig normalverteilte Minutenschritte mit einem von mir gewählten Volatilitätsprofil an; echte Daten haben dickere Ränder und Volatilitätsballungen. Sie zeigt nur, dass die Praktiker-Zahlen kein Zufallsniveau übertreffen müssen.

---

## 8. Zusammenfassende Tabelle

| Befund | Beleg (stark/schwach/keine) | Folge fuer den Indikator |
|---|---|---|
| Veröffentlichte S/R-Marken stoppen Intraday-FX-Trends 60,8 % gegen 56,2 % bei Zufallsmarken (+4,6 Pp), 1996-98, 28 Monate, 6 Firmen | schwach bis mittel (Fed-Reihe, nur FX, Händlermarken, schwache Bounce-Definition) | Marken als Hindernis/Ziel zeigen; keine Prozentzahl aus diesem Papier behaupten |
| Orders klumpen bei "00" (8,7 %), Take-Profit auf der Zahl, Stop-Loss knapp dahinter; Bounce an runden Zahlen +4,6 Pp, nach Bruch nur 0,0014 % Zusatzbewegung (30 min) | schwach bis mittel (eine Bank, 7 Monate, FX) | Große runde Zahlen zeichnen (Full), Zone auf der Fluchtseite; als Take-Profit-Marke nutzen, nicht als Einstieg; Stops nicht direkt dahinter |
| Marken fallen mit Tiefen-Spitzen im Orderbuch zusammen (Kavajecz/Odders-White 2004) | schwach (nur Abstract, Aktien) | Stützt Mechanismus; keine Zahl übernehmen |
| Gold: Barrieren bei Hundertern in Tagesdaten 1980-2002; bei 15-min-Daten schwächer; starke Varianz-Effekte | schwach (Arbeitspapier/Abstract, alte Daten) | Gold: nur Hunderter/Fünfziger zeichnen; Volatilitäts-Warnung in Zone ist plausibler als Richtungs-Pfeil |
| Indizes: runde Zahlen gemischt (Cyree 1999 ja, Koedijk/Stork 1994 und Mitchell 2001 nein) | schwach, gemischt | Index-Rundzahlen nur Full, nur nächste zwei, dezent |
| Vortageshoch ODER -tief wird an ca. 86-91 % der Tage getroffen (SPY 2004-07: 86,6 %, n = 961; SPY 6 Monate 2026: 86 %), Zufall liefert ca. 90 % | keine als Signal (Zufallsniveau) | PDH/PDL als Referenz zeichnen; keine Wahrscheinlichkeitsanzeige |
| Overnight-Hoch/-Tief wird "an 95-96 % der Tage" berührt, beide an 27-29 % (Forum, ES/NQ) | keine (nur Suchausschnitt, Methode unbekannt) | ONH/ONL nur Full; keine Prozentzahlen |
| IB wird an 97-99 % der Tage mindestens einseitig gebrochen, beide Seiten 26-40 % (ES, 3 Quellen 2010-2025), NQ 15-27 %; Zufall mit U-Volatilität: 98,6 % bzw. 30 % | keine als Signal (Zufallsniveau); Zahlen selbst schwach (Foren, Dashboard) | IB-Box als Kontext, kein Ausbruchs-Alarm |
| IB schließt in oberer Hälfte, dann Hoch gebrochen 83,5 % (Zufall 83,4 %); untere Hälfte, Tief 94,9 % (Zufall 83,2 %) | keine (Geometrie; Short-Seite ungeprüft) | Kein Bias aus IB-Hälfte |
| Opening Range: Papier brutto +0,13 R (NQ), netto ca. 0 nach Spread in 5 CFD-Märkten 2015-2026; ES 15/30 min 2024-26 netto negativ | schwach (Nachbauten von Anbietern/Einzelpersonen); Papier selbst Autoren mit Eigeninteresse | OR nur als Kontext, kein Signal; Kosten-Parameter nicht auf 0 |
| Lücken füllen sich: kleine 85-93 %, bedeutende 40-54 %, alle 60-76 % (ES, SPY, 2002-2026); Gold 33-49 % | keine/schwach (Praktiker, Definition "Berührung irgendwann") | Lücke relativ zu ATR anzeigen, Ziel-Linie; keine Füll-Prozentzahl |
| DAX-Gap-Fade-Backtest (2 Jahre bis 2015): Verlust 23-35 % | schwach (ein Blog, Kosten unklar) | Kein Gap-Fade-Signal |
| Pivots: ES-Tageshoch im Pivot-Band 34,6 % gegen 34,2 % Zufall (630 Tage); Aktien 51-60 % "Halten" (Fibonacci 28-36 %) | schwach (zwei Praktiker-Tests) | Pivots/Fibonacci nicht zeichnen (Schalter aus) |
| Tageshoch in der ersten Stunde 49 %, Tagestief 46 % (55 US-Aktien, nicht Futures) | schwach (Praktiker, Aktien) | Nach 10:30 ET ist das Extrem des Tages in ca. der Hälfte der Fälle gesetzt: Vortages-/Tagesextrem als Hindernis zeichnen |
| Wochenmarken (Reddit 83 %, Foren-"Odds" 90,6 %, QQQ 70,3 %) | keine (nicht prüfbar, Marketing) | Wochenmarken Standard aus, dezent |
| VWAP als Unterstützung/Widerstand | keine | VWAP als Bezugslinie, ohne "Abprall"-Aussage |
| Asien-Range-Breakout auf Gold PF 1,38, Trefferquote 49 %, 715 Trades, 2023-2026 (EA-Entwickler) | keine (Anbieter) | Asien-Hoch/-Tief nur zeichnen; kein Breakout-Signal |
| Marken verlieren mit dem Alter an Abprallkraft (EURUSD 2018, Zerfall auf 0,5 nach ca. 350-900 min) | schwach (Preprint, 1 Jahr) | Intraday-Swing-Marken nach wenigen Stunden ausblenden |
| Kosten: Edge ist nach Spread meist ca. 0 (OR-Nachbau, ES-Nullergebnis) | stark (mehrere Quellen aus R5/R6/R10) | `costPts` realistisch setzen; Netto-R als Hauptzahl |

---

## 9. Quellenliste

1. Osler (2000), FRBNY EPR 6(2). https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.html
2. Osler (2003), J. Finance 58(5), 1791-1819. https://econpapers.repec.org/RePEc:bla:jfinan:v:58:y:2003:i:5:p:1791-1819 ; Arbeitspapier sr125: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf
3. Osler (2005), J. Int. Money Finance 24(2); Arbeitspapier sr150: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.html
4. Kavajecz, Odders-White (2004), RFS 17(4). https://ideas.repec.org/a/oup/rfinst/v17y2004i4p1043-1071.html
5. Chung, Bellotti (2021), arXiv:2101.07410. https://arxiv.org/abs/2101.07410
6. Aggarwal, Lucey (2007), RFE 16(2). https://econpapers.repec.org/RePEc:wly:revfec:v:16:y:2007:i:2:p:217-230 ; https://www.tcd.ie/triss/assets/PDFs/iiis/iiisdp53.pdf
7. O'Connor, Lucey (2016), FRL 17. https://econpapers.repec.org/RePEc:eee:finlet:v:17:y:2016:i:c:p:135-140
8. Cyree et al. (1999), RFE 8(1). https://econpapers.repec.org/RePEc:wly:revfec:v:8:y:1999:i:1:p:73-91
9. Mitchell (2001), J. Futures Markets 21(5). https://econpapers.repec.org/RePEc:wly:jfutmk:v:21:y:2001:i:5:p:395-428
10. Sonnemans (2006), EER 50(8). https://dare.uva.nl/id/002f1717-0508-4db8-bdb0-f8606d283ec5
11. Brock, Lakonishok, LeBaron (1992), J. Finance 47(5). https://econpapers.repec.org/RePEc:bla:jfinan:v:47:y:1992:i:5:p:1731-64
12. Zarattini, Aziz (SSRN 4416622). https://papers.ssrn.com/abstract=4416622 ; SFI RP 24-98: https://ideas.repec.org/p/chf/rpseri/rp2498.html
13. Krueger, MQL5-Blog, ORB-Nachbau auf fünf Index-CFDs. https://www.mql5.com/en/blogs/post/776235
14. zachisit/july-backtester PR #400 (ES ORB, Nullergebnis). https://github.com/zachisit/july-backtester/pull/400
15. Steenbarger/TraderFeed, SPY Vortagesspanne. https://traderfeed.blogspot.com/2007/10/intraday-movement-in-s-500-index.html ; Gap-Studie https://traderfeed.blogspot.com/2006/11/do-opening-gaps-tend-to-fill.html
16. Trade That Swing, 26.2.2026. https://tradethatswing.com/high-probability-stock-market-statistics/
17. Linnsoft: https://www.linnsoft.com/videos/homework-ib-breakouts ; https://www.linnsoft.com/comment/544 ; https://linnsoft.com/comment/1972 ; https://linnsoft.com/homework
18. TrevorTrades Initial Balance: https://trevor-trades.vercel.app/initial-balance
19. lucymatos IB Statistical Mapping: https://www.tradingview.com/script/2iuvi66N-Initial-Balance-Statistical-Mapping/ ; Daily High/Low: https://www.tradingview.com/script/eLZlBxhi-Daily-High-Low-probability-zones/
20. edgeful: https://www.edgeful.com/blog/posts/initial-balance-indicator-tradingview ; https://www.edgeful.com/blog/posts/half-gaps-vs-full-gaps
21. MyPivots Gap Fill: https://mypivots.com/gapfill ; MyPivots Pivots: https://www.mypivots.com/articles/articles.aspx?artnum=35
22. Sierra Trading Substack: https://beyondcandlesticks.substack.com/p/who-is-willing-to-trade-in-the-gap
23. Kock, DAX-Gap-Fade: https://trading-treff.de/wissen/gap-fade-strategie-backtest-dax
24. Bulkowski: https://thepatternsite.com/PivotPoints.html ; https://thepatternsite.com/IntradayHighLow.html
25. MQL5 London Breakout Gold: https://www.mql5.com/en/blogs/post/777540
26. TradeStation VWAP-Whitepaper: https://cdn.tradestation.com/uploads/Intraday-VWAP-Indicator-with-RadarScreen.pdf
27. Slope of Hope (nicht verwendet): https://slopeofhope.com/?p=27646
28. Frühere Arbeiten: R3 (A5 "Vortageshoch/-tief: unbelegt"), R5 (Noise-Band, VWAP), R6 (Gap, Tageszeit).
