# Hypothesen-Register

Regel: Eintrag **vor** dem Test. Ergebnis darf den Eintrag nicht nachträglich ändern, nur ergänzt werden.

## Vorlage
```
### H<Nr> — <Titel>
- Datum eingetragen:
- Idee in 2 Sätzen:
- Warum könnte es funktionieren (Mechanismus, kein Bauchgefühl):
- Daten + Quelle + Historienlänge:
- Erwartete Kosten (Spread/Gebühr/Slippage):
- Konkurrenten, die geschlagen werden müssen:
- Abbruchkriterium (z. B. Deflated Sharpe < 0,5 oder Walk-forward < 60 % der Fenster):
- Anzahl getesteter Varianten (für Mehrfachtest-Korrektur):
- Ergebnis (nach Test ausfüllen):
- Status: offen / bestanden / widerlegt
```

## Register
(noch leer — Phase 3)

### H1–H4 — Schnellere Trendfilter-Takte (mehr Trades) auf dem S&P 500
- Datum eingetragen: 2026-10-20 (VOR dem Test)
- Idee: Dieselbe Long/Cash-Logik wie `trend_ma12_us_equity_cash_etf`, aber mit häufigerem Signal, damit TradingView mehr Trades und damit mehr Daten zeigt. H1 = Wochenende, Schluss > SMA 40 Wochen. H2 = täglich, Schluss > SMA 200 Tage. H3 = täglich, SMA 50 > SMA 200 (Kreuzung). H4 = H2 mit 1-%-Puffer (Hysterese: Einstieg über SMA·1,01, Ausstieg unter SMA·0,99).
- Mechanismus: gleiche Trendprämie, aber schnellere Reaktion in Crashs (kleinere Drawdowns, früherer Wiedereinstieg). Gegenkraft: mehr Fehlsignale und mehr Kosten/Steuer. Die Recherche (Familie tsmom) fand, dass schnelle Signale seit ca. 2009 an Vorteil verlieren.
- Daten: ^GSPC (Preisindex) als Signal, SPY gehandelt, 1993-02 bis 2022-12 (Holdout ab 2023 bleibt ungeöffnet), Kosten 10 bp je Wechsel, deutsche Steuer wie im Prüfstand.
- Konkurrent: monatlicher MA12 (Basis), SPY Buy&Hold.
- Abbruchkriterium: Eine Variante gilt nur als Verbesserung, wenn ihr Nach-Steuer-Sharpe den der Basis um mindestens 0,05 übertrifft UND ihr Max-Drawdown nicht schlechter als −30 % ist. Sonst: "mehr Trades bringen keine bessere Strategie, nur mehr Daten und mehr Kosten".
- Anzahl getesteter Varianten: 4 (zählt als Versuche für die Mehrfachtest-Korrektur, zusätzlich zu den bisherigen ~54).
- Ergebnis (2026-10-20, `scripts/check_trend_modes.py`, 1994–2022, nach Kosten und Steuer): Basis monatlich MA12 CAGR 9,4 % (nach Steuer 8,0 %), Sharpe 0,59 (0,48), 0,55 Einstiege/Jahr, MaxDD −22,5 %. H1 wöchentlich SMA40: 7,0 % (6,0 %), Sharpe 0,45 (0,36), 1,9/Jahr, MaxDD −29,6 %. H2 täglich SMA200: 7,4 % (6,3 %), 0,47 (0,38), 3,6/Jahr, −23,0 %. H3 SMA50/200: 9,7 % (8,2 %), 0,59 (0,48), 0,48/Jahr, −33,7 %. H4 SMA200+1 %-Puffer: 8,0 % (6,8 %), 0,52 (0,42), 1,5/Jahr, −25,2 %. Δ Sharpe nach Steuer gegen Basis: −0,12 / −0,10 / 0,00 / −0,06, keine signifikant (p ≥ 0,49).
- Status: WIDERLEGT (Abbruchkriterium nicht erfüllt: keine Variante übertrifft die Basis um 0,05; mehr Trades bringen mehr Kosten/Steuer, aber keinen Vorteil). Konsistent mit der Literaturrecherche (schnelle Signale verlieren seit ~2009 Vorteil).

### H5 — Gilt der Monats-MA12-Trendfilter auch auf vielen anderen Märkten? (mehr Daten statt schnellerer Signale)
- Datum eingetragen: 2026-10-21 (VOR dem Test)
- Idee: Dieselbe, unveränderte Regel (Monatsschluss >= Mittel der letzten 12 Monatsschlüsse -> long, sonst Cash; Handel am Folgetag) auf einer vorab festgelegten Liste von Märkten. Das liefert viele unabhängige Einstiege/Ausstiege (mehr Daten), ohne die Regel zu verändern.
- Mechanismus: Trendfolge-Prämie und Drawdown-Schutz sollten nicht an den S&P 500 gebunden sein (Faber 2007 und Hurst/Ooi/Pedersen 2017 melden das über viele Märkte).
- Märkte (VOR dem Test festgelegt, alle werden berichtet, keine wird nachträglich gestrichen): ^GSPC, ^IXIC, ^DJI, ^N225, ^FTSE, ^GDAXI, ^FCHI, ^HSI, ^AXJO, ^GSPTSE, ^KS11, ^STOXX50E, EEM, EFA, TLT, GC=F, CL=F, BTC-USD.
- Daten: Yahoo (yfinance, über `load_panel`), Preisreihen (ohne Dividenden), nur bis 2022-12-31 (Holdout ab 2023 bleibt zu). Cash = US-Fama-French-RF (Vereinfachung auch für ausländische Indizes). Kosten 10 bp je Wechsel. Steuern in dieser Messung nicht enthalten.
- Konkurrent: Buy&Hold desselben Marktes auf derselben Preisbasis.
- Erfolgskriterium: (a) MaxDD der Strategie < MaxDD von Buy&Hold auf >= 70 % der Märkte UND (b) Sharpe >= Buy&Hold auf >= 50 % der Märkte.
- Abbruchkriterium: (a) auf < 60 % der Märkte erfüllt -> "Drawdown-Schutz ist nicht robust über Märkte". (b) < 40 % -> "Regel hat keinen Vorteil außer auf dem S&P 500".
- Anzahl getesteter Varianten: 1 Regel x 18 Märkte, keine Parameteroptimierung (zählt als 1 Versuch plus Marktbreite).
- Ergebnis (2026-10-21, `scripts/check_trend_multi_market.py`, 18 Märkte, Monats-MA12, bis 2022-12-31, 10 bp je Wechsel, Ausführung Folgeschluss, ohne Steuer, Preisreihen, Cash = US-RF; Rohdaten `results/H5_multi_market.csv`): MaxDD kleiner als Buy&Hold auf 17 von 18 Märkten (94 %; Ausnahme BTC-USD), Median MaxDD −36 % gegen −61 %. Sharpe >= Buy&Hold auf 10 von 18 (56 %, Vorzeichentest p = 0,41), Median ΔSharpe +0,02, Mittel +0,03; Median ΔCAGR −0,9 Pp. pro Jahr (ohne CL=F). Einstiege gesamt 457 (S&P 500 ab 1928: 56). Ohne CL=F (Yahoo-Schlusskurs −37,63 am 2020-04-20 zerstört die Buy&Hold-Reihe): DD besser 16/17, Sharpe ok 9/17 (53 %). Erster Lauf mit S&P-Cache ab 1990 gab dasselbe Bild (`results/H5_multi_market_lauf1_cache1990.csv`). Vorbehalte: Cash-Zins ist der US-Satz auch für Japan/Europa/Hongkong (begünstigt die Strategie); EEM/EFA/TLT sind dividendenbereinigt, die Indizes nicht; Märkte sind korreliert, 18 Märkte sind keine 18 unabhängigen Beobachtungen; Yahoo-Rohdaten alter Indizes unvalidiert; Open-Preise unbrauchbar, daher Folgeschluss.
- Status: BESTANDEN nach dem vorab festgelegten Kriterium (a) 94 % >= 70 %, (b) 56 % >= 50 %; (b) mit knappem Abstand und ohne statistische Signifikanz. Lesart: Drawdown-Schutz ist über Märkte robust, einen Rendite- oder Sharpe-Vorteil zeigt die Regel nicht.

### H6 — Macht Diversifikation über Märkte aus dem MA12-Filter einen Sharpe-Vorteil? (Portfolio aus den H5-Märkten)
- Datum eingetragen: 2026-10-21 (VOR dem Test; H5-Einzelergebnisse sind bekannt, die Portfolio-Zahlen nicht)
- Idee: Statt eines einzelnen Marktes ein gleichgewichteter Korb aller H5-Filter-Sleeves (Monats-MA12, unverändert) gegen den gleichgewichteten Korb der Buy&Hold-Reihen derselben Märkte. Trendfolge-Literatur sagt, dass der Nutzen vor allem aus der Streuung über viele Märkte kommt (Hurst/Ooi/Pedersen 2017, Moskowitz/Ooi/Pedersen 2012).
- Mechanismus: Der Filter verkleinert in jedem Markt die Verluste; ein Korb mittelt unabhängige Einbrüche und Trendphasen und senkt die Volatilität stärker als bei Buy&Hold, weil die Sleeves nicht gleichzeitig im Cash sind. Gegenkraft: Die 17 Märkte sind überwiegend Aktienindizes (hohe Korrelation), die Streuung bleibt begrenzt.
- Märkte: die 18 aus H5 ohne CL=F (a priori ausgeschlossen: Yahoo-Schlusskurs −37,63 am 2020-04-20 zerstört die Buy&Hold-Reihe; der Ausschluss wird VOR der Rechnung festgelegt). BTC-USD bleibt drin (ab 2015-08). Es bleiben 17 Märkte.
- Konstruktion: Tagesrendite des Korbs = einfacher Mittelwert der Tagesrenditen aller Sleeves, die an dem Tag gültig sind (täglich auf Gleichgewicht zurückgesetzt). Strategie-Sleeve und Buy&Hold-Sleeve starten je Markt am selben Tag wie in H5. Korbstart = erster Tag, an dem mindestens 8 Märkte gültig sind. Ende 2022-12-31 (Holdout zu). Kosten 10 bp je Wechsel pro Sleeve (wie H5), Cash = US-RF, Ausführung Folgeschluss, ohne Steuer.
- Konkurrenten: gleichgewichteter Buy&Hold-Korb derselben Märkte; Monats-MA12 auf dem S&P 500 allein im selben Zeitraum.
- Erfolgskriterium: (a) Sharpe(Strategie-Korb) − Sharpe(B&H-Korb) >= 0,10 mit stationärem Bootstrap p <= 0,10 UND (b) MaxDD des Strategie-Korbs besser als der des B&H-Korbs.
- Abbruchkriterium: Wenn (a) nicht erfüllt: "Diversifikation über diese Märkte macht den Filter nicht zu einem Sharpe-Vorteil; Nutzen bleibt der Drawdown." Ausgewiesen wird zusätzlich, ob der Strategie-Korb besser als der S&P-500-Sleeve allein ist (informativ, kein Kriterium).
- Anzahl getesteter Varianten: 1 (zählt als ein weiterer Versuch zusätzlich zu H1–H5).
- Ergebnis (2026-10-21, `scripts/check_trend_portfolio.py`, 17 Märkte, Korbstart 1991-02-28, bis 2022-12-31; `results/H6_portfolio.csv`, `results/H6_basket_returns.csv`):
  - Lauf 1 (Konstruktion wie eingetragen, mit Wochenend-/Feiertagen nur BTC; Rohdaten `..._lauf1.csv`): Strategie-Korb CAGR 11,3 %, Sharpe 0,61, MaxDD −47,1 % gegen B&H-Korb 12,8 %, 0,57, −46,4 %; ΔSharpe +0,03 (p = 0,39). Verfälscht durch BTC-Wochenendgewicht, siehe Korrektur unten.
  - Lauf 2 (korrigiert, nur Tage mit >= 8 Märkten, 8046 Tage): Strategie-Korb CAGR 7,3 %, Vol 8,2 %, Sharpe 0,63, MaxDD −14,8 %, Calmar 0,49, schlechtestes Jahr −11,2 %; B&H-Korb CAGR 8,3 %, Vol 13,5 %, Sharpe 0,49, MaxDD −47,1 %, Calmar 0,18, schlechtestes Jahr −33,3 %; S&P-500-Sleeve allein 8,1 %, 0,51, −21,7 %. ΔSharpe +0,14, 90-%-Intervall [−0,11 … +0,39], p einseitig = 0,177.
- Status: NICHT BESTANDEN nach dem vorab festgelegten Kriterium: (a) ΔSharpe >= 0,10 erfüllt, aber p = 0,18 > 0,10; (b) MaxDD besser erfüllt (−14,8 % gegen −47,1 %). Lesart: Der Korb halbiert die Volatilität und drittelt den maximalen Verlust bei etwa 1 Prozentpunkt weniger Rendite, der Sharpe-Vorsprung ist aber nicht statistisch belegt. Vorbehalte: Preisindizes ohne Dividenden, US-Cash-Zins für alle Märkte, überwiegend korrelierte Aktienmärkte, Zeitraum 1991–2022, ohne Steuer.
- **H6-Korrektur (2026-10-21, eingetragen VOR dem zweiten Lauf; Lauf 1 ist bekannt):** Lauf 1 nach obiger Konstruktion ergab Sharpe-Differenz +0,03 (p = 0,39), MaxDD −47,1 % gegen −46,4 %, also Kriterium nicht erfüllt. Der Lauf hatte einen Konstruktionsfehler von mir: An Wochenenden und an Feiertagen mit wenigen offenen Märkten hat nur BTC-USD einen Wert (765 Wochenendtage mit genau 1 Markt, 1009 Tage mit < 8 Märkten), der Korb besteht dann zu 100 % aus BTC. Korrektur: Beide Körbe zählen nur Tage mit mindestens 8 gültigen Märkten (`min_markets` gilt für jeden Tag, nicht nur für den Start). Kriterium unverändert. Beide Läufe werden berichtet; maßgeblich ist der korrigierte, weil Lauf 1 etwas anderes misst als die Hypothese. Zählt als weiterer Versuch (H6 insgesamt 2 Läufe).

### H7–H10 — Verbesserungsideen aus der GitHub-Recherche für den Monats-MA12-Filter
- Datum eingetragen: 2026-10-21 (VOR jedem Test). Ideenquellen (nur Ideen, kein Code übernommen; Roh-Recherche `research/github/ergebnis_rohdaten.json`): mehul532/time-series-momentum-backtester (MIT), federicogarzarelli/portfolio-allocation (GPL-3.0), letianzj/QuantResearch (MIT), Hugues-hash/volatility-strategy-backtesting (ohne Lizenz); Literatur: Faber 2007, Antonacci 2014 (Anleihen als sicheres Bein), Moreira/Muir 2017 (Volatility-Managed Portfolios), Harvey et al. 2018.
- Gemeinsame Messung (H7–H9): Basis = `trend_ma12_us_equity_cash_etf` (SPY, Signal ^GSPC, Monats-MA12, 10 bp je Wechsel, Ausführung Eröffnung Folgetag, Cash = US-RF). Auswahlzeitraum bis 2022-12-31, Holdout ab 2023 bleibt zu. Vergleich auf demselben Fenster wie die jeweilige Idee beginnt. Kennzahlen vor und nach deutscher Steuer berichten.
- **Gemeinsames Erfolgskriterium (H7–H10):** ΔSharpe (neu − Vergleich) >= +0,10 mit stationärem Bootstrap p (einseitig) <= 0,10 UND MaxDD des Neuen nicht um mehr als 2 Prozentpunkte schlechter als beim Vergleich. Sonst: "keine Verbesserung belegt; Basis bleibt". CAGR und Volatilität werden mit ausgewiesen, zählen aber nicht als Kriterium.
- **H7 — Anleihe als Cash-Ersatz mit eigenem Filter.** Regel: Ist der S&P-Filter am Monatsende LONG, 100 % SPY. Ist er FLAT, 100 % Anleihe-Bein B, wenn B am Monatsende selbst über dem Mittel seiner letzten 12 Monatsend-Schlusskurse liegt (angepasster Kurs, inkl. aktuellem Monat), sonst Cash. B = VUSTX (langlaufende US-Staatsanleihen, Fonds, Yahoo ab 1986), Fenster 1993-01 bis 2022-12. Varianten (vorab, zählen als Versuche): `ief` (B = IEF, Fenster ab 2003-07, Vergleich auf demselben Fenster), `uncond` (B = VUSTX ohne eigenen Filter). Mechanismus: In Aktien-Bärenmärkten (2000–2002, 2008) stiegen Staatsanleihen, Cash bringt weniger; der eigene Filter soll Anleihe-Bärenmärkte (1994, 2013, 2022) meiden. Gegenkraft: positive Aktien-Anleihen-Korrelation 2022. Vergleich: Basis (Cash).
- **H8 — Hysterese-Band 1 % auf dem Monats-MA12.** Regel: Aus FLAT erst LONG, wenn Monatsschluss >= MA12 × 1,01; aus LONG erst FLAT, wenn Monatsschluss < MA12 × 0,99; dazwischen Zustand halten. Erster Zustand: LONG, wenn Monatsschluss >= MA12 (wie Basis). Genau ein Band (1 %); andere Bänder werden auf diesen Daten NICHT getestet. Fenster 1993-01 bis 2022-12. Mechanismus: weniger Fehlsignale (Whipsaw) bei Grenzmonaten. Gegenkraft: später Wiedereinstieg, spätere Ausstiege. Vergleich: Basis.
- **H9 — Volatilitäts-Skalierung im LONG-Zustand.** Regel: Ist das Signal am Monatsende LONG, ist das SPY-Gewicht min(1; Ziel / σ), σ = annualisierte Standardabweichung (× √252) der täglichen SPY-Renditen der letzten 21 Handelstage bis einschließlich Monatsende, Rest Cash; bei FLAT 0. Gewichte nur an Monatsenden, kein Hebel. Hauptlauf Ziel = 15 %; Variante `target10` Ziel = 10 %. Fenster 1993-01 bis 2022-12. Mechanismus: In Phasen hoher Schwankung (Crash-Beginn, an dem der Trendfilter hinterherhinkt) wird das Gewicht gesenkt (Moreira/Muir 2017). Gegenkraft: weniger Rendite in ruhigen Erholungen. Vergleich: Basis.
- **H10 — Inverse-Volatilitäts-Gewichtung im 17-Märkte-Korb.** Regel: Gegenüber dem gleichgewichteten Filter-Korb von H6 (korrigiert: 17 Märkte ohne CL=F, nur Tage mit >= 8 Märkten, 1991-02 bis 2022-12, Folgeschluss, 10 bp) wird jeder Sleeve mit 1/σ_i gewichtet (σ_i = Standardabweichung der täglichen Buy&Hold-Renditen des Markts i über die letzten 60 Handelstage bis zum Vortag, Gewichte je Tag auf Summe 1 normiert über die an dem Tag gültigen Märkte mit >= 60 Beobachtungen). Cash-Phasen eines Sleeves bleiben in dessen Rendite (US-RF). Mechanismus: weniger Gewicht auf schwankungsstarke Märkte (BTC, Nikkei, Nasdaq) senkt die Korb-Volatilität. Vergleich: gleichgewichteter Filter-Korb (H6). Informativ zusätzlich: derselbe Gewichtungswechsel beim Buy&Hold-Korb.
- Anzahl getesteter Varianten: H7 3 Läufe, H8 1, H9 2, H10 1 = 7 weitere Versuche (zusätzlich zu den 107 Läufen von `audited_all` sowie H1–H6).
- Ergebnis (2026-10-21; H7–H9 `scripts/check_improvements.py`, 1993-01 bis 2022-12, Eröffnung Folgetag, 10 bp, vor Steuer, `results/H7_H9_vergleich.csv`; H10 `scripts/check_trend_basket_invvol.py`, `results/H10_invvol_basket.csv`):
  - Basis (SPY, MA12): CAGR 9,4 %, Vol 12,8 %, Sharpe 0,60, MaxDD −22,5 %.
  - H7 Anleihe als Cash-Ersatz: VUSTX mit eigenem Filter CAGR 9,9 %, Sharpe 0,59, MaxDD −24,9 % (ΔSharpe −0,01, p = 0,54); `ief` CAGR 10,0 %, Sharpe 0,62, MaxDD −22,5 % (ΔSharpe +0,03, p = 0,17); `uncond` CAGR 10,3 %, Sharpe 0,60, MaxDD −37,7 % (ΔSharpe 0,00, p = 0,49).
  - H8 Band 1 %: CAGR 9,7 %, Sharpe 0,61, MaxDD −20,2 % (ΔSharpe +0,02, p = 0,35).
  - H9 Vol-Skalierung: Ziel 15 % CAGR 8,7 %, Vol 11,6 %, Sharpe 0,59, MaxDD −20,3 % (ΔSharpe −0,01, p = 0,58); Ziel 10 % CAGR 7,5 %, Vol 9,4 %, Sharpe 0,59, MaxDD −17,9 % (ΔSharpe −0,01, p = 0,58).
  - H10 Inverse-Vol-Korb (1991-05 bis 2022-12): CAGR 6,5 %, Vol 7,6 %, Sharpe 0,57, MaxDD −16,4 % gegen gleichgewichteten Filter-Korb 7,2 %, 8,2 %, 0,62, −14,8 % (ΔSharpe −0,04, p = 0,87).
  - Hinweis: Ein Haiku-Agent fand und behob beim Bau von H10 einen Fehler (Vol über Zeilen des Vereinigungskalenders statt je Markt); alle Zahlen stammen aus der korrigierten Fassung.
- Status: ALLE NICHT BESTANDEN (kein Lauf erreicht ΔSharpe >= +0,10 bei p <= 0,10). Die Basis bleibt. Die meisten Ideen aus den GitHub-Repos (kleine, kaum geprüfte Projekte) bringen nichts Messbares; H8 und H9 senken den maximalen Verlust um 2–5 Prozentpunkte, kosten aber Rendite (H9) oder bringen keinen Sharpe-Vorteil.

### H11 — Trend-Korb mit Volatilitäts-Skalierung und Hebel bis 1,5x (Ziel von Nick: Marktrendite bei halbem Verlust, max. ca. 20 % Verlust)
- Datum eingetragen: 2026-10-23 (VOR dem Test). Anlass: Nicks Vorgaben (Antworten vom 2026-10-23): Marktrendite bei halbem Verlust; höchstens ca. 20 % Verlust vom Höchststand; "soll allgemein funktionieren" (breit über Märkte); Umsetzung per CFD mit Alarm/MetaTrader; Hebel bis 1,5x in ruhigen Phasen.
- Belege (Rohdaten `research/papers/belege_trend_vol_cfd_2026-10-23.json`, vom Haiku-Agenten über Abstracts gelesen, Primärtabellen meist nicht lesbar, Zahlen nicht verifiziert): (1) Trendfolge mit langem Fenster (12 Monate) über viele Märkte ist über Jahrhunderte belegt (Lempérière et al. 2014; Hurst/Ooi/Pedersen 2017; Moskowitz/Ooi/Pedersen 2012), kurze Trends haben seit 2009 nachgelassen (Lempérière; Kurth et al. 2026, Preprint). Gegenbeleg: Huang/Li/Wang/Zhou 2020 (je Einzelmarkt schwach). (2) Volatilitäts-Skalierung senkt Risiko (Harvey et al. 2018: EWMA mit Halbwertszeit 20 Tage; Nutzen vor allem bei Aktien/Credit, nicht bei Anleihen/Währungen/Rohstoffen); Out-of-Sample kein systematischer Sharpe-Vorteil (Cederburg et al. 2020; Liu/Tang/Zhou 2019); Trendfolge-Alpha stammt zu großen Teilen aus der Skalierung selbst, Effekte addieren sich nicht sicher (Kim/Tse/Wald 2016). (3) Hebel 1,5x ist in keiner gelesenen Quelle belegt. (4) Kosten: IG-Overnight-Finanzierung USD 4,00 % p. a. (indikativ, Woche 19.–25.10.2026, ohne Admin-Gebühr), IBKR Lite Benchmark + 2,5 %, S&P-500-CFD-Spread ca. 0,4 Punkte (Drittanbieter), ESMA-Grenze 20:1 für Major-Indizes (begrenzt Nicks 1,5x nicht).
- Regel (je Markt-Sleeve, am letzten Handelstag des Monats t entschieden, Ausführung zum Schluss des Folgetags wie H5/H6): Zustand LONG, wenn Monatsschluss >= Mittel der letzten 12 Monatsschlüsse (unveränderte Regel), sonst Cash. Bei LONG Gewicht w = min(1,5; Ziel / σ̂), σ̂ = annualisierte (× √252) EWMA-Standardabweichung der täglichen Markt-Renditen mit Halbwertszeit 20 Tage, nur Daten bis einschließlich Monatsende; Ziel σ* = 15 %; bei FLAT w = 0. Gewichte nur an Monatsenden, dazwischen konstant (täglich auf w zurückgesetzt). Der Rest ist Cash (US-RF).
- Kosten (vorab): Spread/Handel 10 bp je Seite auf die Gewichtsänderung |Δw|; Finanzierung des geliehenen Anteils (w − 1)+ zu US-RF + 2,5 % p. a. (Stresslauf informativ: + 4,0 %). Keine Steuer.
- Märkte: die 17 des H6-Korbs (H5-Liste ohne CL=F), gleichgewichteter Korb, nur Tage mit >= 8 gültigen Märkten, 1991-02 bis 2022-12, Holdout bleibt zu. Zusätzlich informativ: nur S&P 500.
- Varianten (vorab, zählen als Versuche): `vt15_cap15` (Hauptlauf), `vt15_cap10` (gleiche Regel ohne Hebel, Cap 1,0; zeigt, was der Hebel bringt).
- Vergleich: (i) H6-Filterkorb 1x ohne Skalierung (gleiche Märkte, gleiche Kosten), (ii) gleichgewichteter Buy&Hold-Korb.
- **Erfolgskriterium (Nicks Ziel):** Hauptlauf (a) CAGR >= CAGR des Buy&Hold-Korbs − 0,5 Prozentpunkte ("Marktrendite"), UND (b) MaxDD >= −20 %, UND (c) Sharpe nicht um mehr als 0,05 unter dem H6-Filterkorb (der Hebel darf das Risiko-Rendite-Verhältnis nicht zerstören), UND (d) in beiden Hälften des Zeitraums (1991–2006, 2007–2022) MaxDD >= −25 %. Sonst: "Ziel nicht erreicht; empfohlen bleibt die ungehebelte Variante" mit Angabe, was fehlt.
- Abbruchlogik: Wird (a) mit Hebel nicht erreicht, ist der Hebel mit den Finanzierungskosten nicht nützlich. Wird (b) verfehlt, ist 20 % Verlust mit dieser Regel nicht einhaltbar.
- Anzahl getesteter Varianten: 2 Läufe (zusätzlich zu den bisherigen).
- Ergebnis (2026-10-23, `scripts/check_trend_vt_basket.py`, `results/H11_vt_basket.csv`; gemeinsamer Zeitraum 1991-02-28 bis 2022-12-30, 8046 Tage, 10 bp je Seite): Buy&Hold-Korb CAGR 8,25 % / Vol 13,51 % / Sharpe 0,49 / MaxDD −47,09 %. Filterkorb 1x (`base1x`) 7,30 % / Sharpe 0,63 / MaxDD −14,75 %. `vt15_cap15` (Hebel bis 1,5x) 6,23 % / Sharpe 0,54 / MaxDD −16,30 % (Ø Gewicht 0,71, Hebel an 37,4 % der Marktage). `vt15_cap10` (ohne Hebel) 5,99 % / Sharpe 0,57 / MaxDD −12,59 %. Stresslauf Finanzierung +4 %: 6,04 % / 0,51 / −16,58 %. Hälften (MaxDD / CAGR): `vt15_cap15` 1991–2006 −14,91 % / 9,52 %, 2007–2022 −16,30 % / 3,07 %; `base1x` −14,75 % / 9,88 % und −14,54 % / 4,82 %. Nur S&P 500 (1928–2022): B&H 5,53 % / −86,19 %; `base1x` 6,87 %; `vt15_cap15` 6,54 % / −51,73 %.
  - Kriterien: (a) CAGR >= 8,25 − 0,5 = 7,75 %: NICHT erfüllt (6,23 %). (b) MaxDD >= −20 %: erfüllt (−16,30 %). (c) Sharpe >= 0,63 − 0,05 = 0,58: NICHT erfüllt (0,54). (d) beide Hälften >= −25 %: erfüllt. Gesamt: NICHT erfüllt.
  - Aussage: Der Hebel 1,5x bringt gegenüber dem ungehebelten Filterkorb weder Rendite noch Sharpe (Volatilitäts-Skalierung kostet 1,1 Pp. CAGR; der Hebel ist an 37,4 % der Tage aktiv und bringt gegenüber dem gleich skalierten ungehebelten Lauf +0,24 Pp CAGR, aber 0,03 weniger Sharpe und 3,7 Pp mehr MaxDD). Das Ziel "Marktrendite" (8,3 %) wird von keiner Variante erreicht, das Ziel "halber Verlust / <= 20 %" von allen Filterkörben deutlich. [Korrektur nach P1, 2026-10-26: Die −14,7 % sind historisches Terminglück; Bootstrap-Median −20,9 % (5-%-Fall −31,6 %), also etwa die Hälfte von Buy&Hold (−42,6 %); die 20 %-Grenze ist auch für den Korb nicht sicher einzuhalten.] Empfohlen bleibt der ungehebelte Filterkorb `base1x`.
- Status: NICHT BESTANDEN (Kriterien (a) und (c) verfehlt). Marktrendite plus halber Verlust ist mit dieser Regel nicht belegbar; belegt ist nur "ungefähr 1 Pp. weniger Rendite bei einem Drittel des Verlusts" (historisch; laut P1-Bootstrap eher die Hälfte des Buy&Hold-Verlusts).
- **H11-Ergänzung 2026-10-23 (VOR dem Test; auf Nicks Wunsch "Risk-Reward und Trailing-Stop"):** Zwei weitere Varianten mit Stop-Regeln, zählen als Versuche (H11 insgesamt 4 Läufe). Beide bauen auf dem Hauptlauf `vt15_cap15` auf. **Volatilitäts-Stop (Chandelier-Art, nur Schlusskurse, da nicht für alle Märkte High/Low vorliegen):** Nach dem Einstieg wird der höchste Schlusskurs HH seit Einstieg geführt; Stop = HH × (1 − m × σ̂ / √12) mit m = 2 und σ̂ = annualisierte EWMA-Volatilität (Halbwertszeit 20 Tage) des jeweiligen Tages (nur Daten bis dahin). Schließt der Kurs unter dem Stop am Tag t, wird zum Schluss von t+1 ausgestiegen (Gewicht 0); Wiedereinstieg nur am nächsten Monatsende mit Signal LONG. Variante `trail`. **Risk-Reward-Ziel:** Zusätzlich zum Stop ein Gewinnziel bei Einstiegskurs E + 3 × D, wobei D = m × σ̂_Entscheidung / √12 × E der anfängliche Risikoabstand ist (R:R = 3:1, σ̂ vom Entscheidungstag); Schlusskurs >= Ziel am Tag t löst Ausstieg zum Schluss von t+1 aus, Wiedereinstieg wieder nur am nächsten Monatsende mit Signal LONG. Variante `trail_rr`. **Kriterium für die Stop-Regeln (e):** Eine Stop-Variante wird nur als Standard übernommen, wenn sie gegenüber `vt15_cap15` den MaxDD um mindestens 2 Prozentpunkte verbessert UND die CAGR nicht um mehr als 0,5 Prozentpunkte verschlechtert UND der Sharpe nicht schlechter wird. Sonst bleiben Trailing-Stop und R:R in Pine und EA als Eingaben vorhanden, aber standardmäßig AUS. Vorbehalt aus den Papers: Kaminski/Lo 2014 sehen einfache Stop-Regeln unter Random-Walk als renditemindernd; ein Gewinnziel schneidet bei Trendfolge Gewinner ab.
  - **Ergebnis der Ergänzung (2026-10-23):** `trail` CAGR 5,29 % / Sharpe 0,44 / MaxDD −17,27 %; `trail_rr` 5,06 % / 0,42 / −17,54 %; Vergleich `vt15_cap15` 6,23 % / 0,54 / −16,30 %. Beide Stop-Varianten verschlechtern MaxDD (+1,0 bis +1,2 Pp. mehr Verlust), CAGR (−0,9 bis −1,2 Pp.) und Sharpe (−0,10 bis −0,12). Kriterium (e) NICHT erfüllt. Status: NICHT BESTANDEN. Trailing-Stop und Risk-Reward bleiben in Pine und EA als Eingaben, standardmäßig AUS. Grund (Haiku-Auslegung, plausibel): Der Monatsfilter steigt bei Abschwüngen ohnehin aus, ein Tages-Stop erzeugt zusätzliche Whipsaws und verpasst Erholungen bis zum nächsten Monatsende. Der Lauf nutzt Schlusskurse und Ausführung am Folgetag-Schluss, also ohne Intraday-Stops; ein echter Stop im Broker könnte anders ausfallen (nicht getestet).

### H12 — Konstanz-Optimierung des ungehebelten Korbs: wenig Verlust UND gleichmäßig gute Gewinne (Auftrag von Nick 2026-10-23: "optimiere alles für niedrigen Drawdown und gute Gewinne konstant")
- Datum eingetragen: 2026-10-23 (VOR dem Test). Anlass: genaue Analyse des H11-Korbs `base1x` (Daten `results/H11_basket_returns.csv`): MaxDD −14,7 %, aber 2010–2016 und 2019 viele Jahre um 0 % (Whipsaws), 19,6 % aller Tage mehr als 10 % unter dem Höchststand, Ulcer-Index 6,75 %; `vt15_cap10` (Vol-Skalierung ohne Hebel) senkt den Ulcer-Index auf 5,22 % und die Zeit unter −10 % auf 5,3 %, kostet aber 1,3 Pp. CAGR.
- Ziel-Kennzahlen (vorab festgelegt, Konstanz statt nur Maximalverlust): **UPI = CAGR / Ulcer-Index** (Martin-Ratio; Ulcer = Wurzel aus dem Mittel der quadrierten Drawdowns), MaxDD, Anteil der Tage mit Drawdown < −10 %, Anteil rollierender 36-Monats-Fenster mit positiver Rendite, schlechtester 3-Jahres-CAGR, positive Kalenderjahre.
- Belege/Begründung: (1) Mehrere Signal-Fenster mischen statt eines (Hurst/Ooi/Pedersen 2017 und Lempérière et al. 2014 nutzen Mehrfenster-Trend; verteilt das Pfadrisiko, glättet den Ein-/Ausstieg). (2) Vol-Skalierung senkt Risiko (Harvey et al. 2018), Out-of-Sample kein sicherer Sharpe-Vorteil (Cederburg et al. 2020). Beides ist Hypothese, nicht belegt.
- Kandidaten (alle ohne Hebel, ohne Stops, 17 Märkte, 10 bp je Seite, Ausführung wie H11, Cash = US-RF, keine Steuer, Zeitraum 1991-02 bis 2022-12, Holdout bleibt zu): `vt15_cap10` (bereits in H11 gerechnet), `vt20_cap10`, `vt25_cap10` (Vol-Ziel je Markt 20 % bzw. 25 %, Gewicht = min(1,0; Ziel / Vol), EWMA-Halbwertszeit 20 Tage), `ens3` (Gewicht = Mittel der drei Monats-Signale MA6, MA9, MA12, also 0, 1/3, 2/3 oder 1, ohne Vol-Skalierung), `ens3_vt20` (ens3 mit Vol-Ziel 20 %, Cap 1,0). Vergleich: `base1x` (Monats-MA12, kein Vol) und gleichgewichteter Buy&Hold-Korb.
- Auswahl (vorab): Unter den fünf Kandidaten gewinnt der mit dem höchsten UPI in der **ersten Hälfte (1991–2006)**; er wird in der **zweiten Hälfte (2007–2022)** und über den ganzen Zeitraum bestätigt. Die Auswahl wird nicht auf der zweiten Hälfte getroffen.
- **Erfolgskriterium (alle müssen erfüllt sein, Gewinner W gegen `base1x`):** (a) UPI(W) >= 1,10 x UPI(base1x) über den ganzen Zeitraum UND UPI(W) >= UPI(base1x) in beiden Hälften. (b) CAGR(W) >= CAGR(base1x) − 0,7 Pp. (c) MaxDD(W) >= MaxDD(base1x) − 0,5 Pp. (d) Anteil positiver 36-Monats-Fenster(W) >= Anteil(base1x) − 1 Pp. (e) S&P 500 allein, lange Reihe ab 1928: UPI(W) >= UPI(base1x). Sonst: `base1x` bleibt die Empfehlung, "keine belegte Verbesserung".
- Abbruchlogik: Erfüllt kein Kandidat (a)–(e), wird nicht weiter an Parametern gedreht (kein Nachjustieren auf denselben Daten). Mehrfachtest-Hinweis: H12 zählt 4 neue Läufe; kumulativ sind es nach eigenen Angaben mindestens etwa 137 Versuche (107 Läufe in audited_all plus etwa 30 in H1–H21), alle auf denselben Daten; ein Deflated Sharpe/PBO für den Korb steht aus, ein Gewinner gilt daher höchstens als "kein Verlust gegenüber der Basis", nicht als bewiesener Vorteil.
- Anzahl getesteter Varianten: 4 neue Läufe (`vt20_cap10`, `vt25_cap10`, `ens3`, `ens3_vt20`) plus der schon gerechnete `vt15_cap10`.
- Ergebnis (2026-10-23, `scripts/check_h12_robust_basket.py` mit 10 Tests, `results/H12_robust_basket.csv`; gemeinsamer Zeitraum 1991-02-28 bis 2022-12-30, 8046 Tage; `sleeve2` reproduziert `base1x` und `vt15_cap10` aus H11 exakt): 
  - Ganzer Zeitraum (CAGR / MaxDD / Ulcer / UPI / Zeit unter −10 % / Anteil 36M>0): Buy&Hold 8,25 % / −47,09 % / 13,98 % / 0,59 / 33,6 % / 87,3 %. `base1x` 7,30 % / −14,75 % / 6,75 % / 1,08 / 19,6 % / 94,7 %. `vt15_cap10` 5,99 % / −12,59 % / 5,22 % / 1,15 / 5,3 % / 94,1 %. `vt20_cap10` 6,43 % / −14,10 % / 5,99 % / 1,07 / 8,0 % / 93,6 %. `vt25_cap10` 6,72 % / −14,39 % / 6,31 % / 1,07 / 9,7 % / 94,2 %. `ens3` 7,28 % / −13,47 % / 6,21 % / 1,17 / 13,1 % / 95,5 %. `ens3_vt20` 6,33 % / −13,00 % / 5,49 % / 1,15 / 5,0 % / 94,1 %.
  - Erste Hälfte 1991–2006 (UPI): base1x 1,56; vt15_cap10 2,08; vt20 1,83; vt25 1,71; ens3 1,50; ens3_vt20 1,80. Zweite Hälfte 2007–2022 (UPI): base1x 0,68; vt15_cap10 0,53; vt20 0,52; vt25 0,56; ens3 0,85; ens3_vt20 0,62.
  - Auswahl nach erster Hälfte: Gewinner `vt15_cap10` (UPI 2,08); in der zweiten Hälfte nur Rang 4 von 5.
  - Kriterien für den Gewinner: (a) UPI 1,147 gegen Schwelle 1,10 x 1,081 = 1,189: NICHT erfüllt (+6,1 % statt +10 %); zusätzlich zweite Hälfte 0,53 < 0,68: NICHT erfüllt (Korrektur 2026-10-26 nach Verifikation V6, vorher fälschlich als "ganz erfüllt" geführt; Gesamturteil unverändert). (b) CAGR 5,99 % >= 6,60 %: NICHT erfüllt. (c) MaxDD −12,59 % besser als −15,25 %: erfüllt. (d) 36M>0 94,1 % >= 93,7 %: erfüllt. (e) S&P allein (1928–2022) UPI 0,50 >= 0,45: erfüllt. Gesamt: NICHT erfüllt.
  - Informativ (keine Auswahl): `ens3` hat CAGR −0,02 Pp, MaxDD +1,28 Pp, UPI +8,5 % gegen base1x, in der zweiten Hälfte klar besser (UPI 0,85 gegen 0,68), in der ersten leicht schlechter (1,50 gegen 1,56); auf dem S&P allein ist der Verlust größer (−57 % gegen −52 %) und der UPI gleich (0,45). Nach den Kriterien wäre `ens3` knapp gescheitert (UPI +8,5 % unter der Schwelle +10 %, erste Hälfte nicht besser).
- Status: NICHT BESTANDEN. `base1x` bleibt die belegte Empfehlung. Kein Nachjustieren auf denselben Daten (Abbruchlogik). `ens3` bleibt Kandidat: Eine Bestätigung wäre nur auf neuen Daten (Holdout ab 2023, nur mit ausdrücklicher Freigabe von Nick) oder durch mehr Märkte sinnvoll.

### H13 — Nachziehender Stop ("Ratsche"): Stop wandert Schritt für Schritt in den Gewinn (Auftrag von Nick 2026-10-23)
- Datum eingetragen: 2026-10-23 (VOR dem Test). Anlass: Nick will einen Trailing-Stop, der nach und nach in den Gewinn gezogen wird. H11 prüfte einen Chandelier-Stop, dessen Abstand mit der Volatilität schwankt und der deshalb auch zurückweichen kann; er verschlechterte den Korb. Hier die strengere Form: der Stop darf nie sinken.
- Belege: Kaminski/Lo 2014 (einfache Stops unter Random-Walk renditemindernd, bei Trend/Momentum-Strukturen kann ein Stop helfen); H11-Ergebnis des Chandelier-Stops (schlechter). Keine Quelle belegt die Stufenform. Es ist eine Hypothese.
- Regel (je Markt-Sleeve, ohne Vol-Skalierung, Gewicht 1,0 bei LONG, sonst wie `base1x`): R = m x sigma_E / Wurzel(12) x E mit m = 2, sigma_E = EWMA-Vol (Halbwertszeit 20 Tage) am Entscheidungstag, E = Einstiegskurs (Schluss des Ausführungstags). **`steps` (Stufen):** Anfangs-Stop E − R. Sobald der höchste Schlusskurs HH seit Einstieg E + k x R erreicht (k = 1, 2, 3, ...), steigt der Stop auf E + (k − 1) x R: bei +1R auf Break-even (E), bei +2R auf E + 1R usw., also immer eine Stufe unter dem höchsten erreichten Schritt. Stop sinkt nie. **`chand_ratchet`:** Stop = max(bisheriger Stop, HH x (1 − m x sigma_t / Wurzel(12))), sinkt nie. Referenz **`chand`:** wie H11 `trail` ohne Vol-Skalierung (Stop darf zurückweichen). Schließt der Kurs unter dem Stop am Tag t, Ausstieg zum Schluss von t+1; Wiedereinstieg nur am nächsten Monatsende mit Signal LONG. Der Monatsfilter bleibt unverändert und steigt unabhängig aus.
- Kosten/Märkte/Zeitraum wie H12 (17 Märkte, 10 bp je Seite, Cash = US-RF, 1991-02 bis 2022-12, Holdout zu). Zusätzlich informativ: S&P 500 allein 1928–2022.
- Kriterium (vorab): Eine Stop-Variante wird nur Standard, wenn sie gegen `base1x` (a) den MaxDD um >= 1,0 Pp verbessert UND (b) die CAGR um höchstens 0,5 Pp senkt UND (c) den Sharpe nicht senkt UND (d) den UPI (CAGR / Ulcer) nicht senkt UND (e) (a)–(d) in beiden Hälften (1991–2006, 2007–2022) ohne Verschlechterung des UPI gilt UND (f) auf dem S&P allein der UPI nicht sinkt. Sonst bleibt der Stop als Schalter AUS.
- Anzahl getesteter Varianten: 2 neue Läufe (`steps`, `chand_ratchet`) plus Referenz `chand`. Mehrfachtest-Hinweis wie H12.
- Ergebnis (2026-10-23, `scripts/check_h13_ratchet_stop.py` mit 8 Tests, `results/H13_ratchet_stop.csv`; `sleeve3` reproduziert `base1x` und `chand` aus H11 exakt; 17 Märkte, 1991-02 bis 2022-12, 8046 Tage):
  - Korb (CAGR / MaxDD / Ulcer / UPI / Sharpe / Zeit unter −10 %): `base1x` 7,30 % / −14,75 % / 6,75 % / 1,08 / 0,63 / 19,6 %. `chand` (Referenz, darf zurückweichen) 6,38 % / −16,51 % / 7,42 % / 0,86 / 0,55 / 22,2 %. `chand_ratchet` 5,62 % / −17,61 % / 7,81 % / 0,72 / 0,48 / 24,1 %. `steps` (Stufen) 6,29 % / −15,82 % / 7,51 % / 0,84 / 0,53 / 27,3 %.
  - Hälften (UPI base1x / steps / chand_ratchet): 1991–2006: 1,56 / 1,34 / 1,22; 2007–2022: 0,68 / 0,45 / 0,33.
  - S&P 500 allein 1928–2022 (CAGR / MaxDD / UPI): `base1x` 6,87 % / −52,1 % / 0,45; `steps` 7,13 % / −43,7 % / 0,56; `chand_ratchet` 6,94 % / −39,7 % / 0,61; `chand` 6,29 % / −50,5 % / 0,42.
  - Kriterien: für `steps` und `chand_ratchet` (a) MaxDD +1 Pp besser: NICHT erfüllt (im Korb sogar 1,1 bzw. 2,9 Pp schlechter); (b) CAGR: NICHT erfüllt (−1,0 bzw. −1,7 Pp); (c) Sharpe: NICHT erfüllt; (d) UPI: NICHT erfüllt; (e) Hälften: NICHT erfüllt; (f) S&P-UPI: erfüllt. Gesamt: NICHT erfüllt.
  - Explorativ (nicht vorab registriert, nur Beschreibung): S&P allein nach Teilperioden (UPI base1x → steps / chand_ratchet): 1928–1949 0,03 → 0,09 / 0,15; 1950–1974 1,39 → 1,58 / 1,84; 1975–1999 1,43 → 2,12 / 1,92; 2000–2022 0,74 → 0,61 / 0,36. Der Stop hilft dem S&P allein bis 1999, schadet seit 2000 (schnelle Erholungen, Stop-Ausstieg und Wiedereinstieg erst zum nächsten Monatsende). Ausstiege S&P gesamt: 56 ohne, 72 mit Stufen-Stop.
- Status: NICHT BESTANDEN (im Korb schlechter). Der Stufen-Stop bleibt als Schalter (AUS). Beschreibend: Nur auf einem einzelnen Aktienindex lieferte er über die lange Reihe Vorteile, die seit 2000 wieder verschwinden.

## Prüfblock P1 (2026-10-24, VOR den Läufen eingetragen): fünf Härtetests des ungehebelten Korbs `base1x`
Auftrag von Nick: "check alles", volle Agenten-Welle. Das sind Diagnosen der bestehenden Empfehlung `base1x` (Monats-MA12 je Markt, 17 Märkte, gleichgewichtet, ohne Hebel, 10 bp je Seite, Ausführung Schluss Folgetag, Cash = US-RF, 1991-02 bis 2022-12, Holdout zu). Es wird KEIN Parameter ausgewählt oder nachgestellt; die Ergebnisse werden unverändert berichtet. Die Kriterien stehen hier, bevor jemand die Ergebnisse sieht.

### H14 — Placebo: Schlägt das MA12-Timing zufälliges Timing mit gleicher Marktzeit?
- Je Markt wird der Monatszustand (an/aus) durch eine zufällige Markov-Kette ersetzt, deren Übergangswahrscheinlichkeiten (an→aus, aus→an) aus dem echten Zustandsverlauf desselben Marktes geschätzt werden (gleiche Marktzeit und gleiche Wechselhäufigkeit im Mittel). Gleiche Ausführung und Kosten wie `base1x`. 1000 Ziehungen (feste Seeds), je Ziehung alle 17 Märkte, Korbkennzahlen CAGR, MaxDD, UPI, Sharpe.
- Kriterium: Timing-Beitrag belegt, wenn UPI(`base1x`) >= 95. Perzentil der Placebo-UPI UND MaxDD(`base1x`) besser als das 75. Perzentil der Placebo-MaxDD. Sonst: "Der Vorteil lässt sich nicht vom reinen Weniger-im-Markt-Sein unterscheiden". Anzahl Läufe: 1000 Placebos (zählt nicht als Strategieversuch).

### H15 — Bootstrap-Konfidenz: Wie sicher sind die Unterschiede zu Buy&Hold?
- Stationärer Block-Bootstrap (mittlere Blocklänge 60 Handelstage, 2000 Ziehungen, feste Seeds) der gepaarten Tagesrenditen (Korb `base1x` und Buy&Hold-Korb, gleiche Tage). Statistiken: CAGR-Differenz, MaxDD-Differenz, UPI-Differenz, Sharpe-Differenz; 90-%-Intervalle.
- Kriterium: "Verlustvorteil belegt", wenn die 5. Perzentil-Grenze der MaxDD-Differenz (`base1x` minus B&H, in Prozentpunkten, positiv = besser) > 0 ist. "Renditenachteil" wird als Wahrscheinlichkeit P(CAGR(`base1x`) < CAGR(B&H)) berichtet (kein Bestehen/Durchfallen).

### H16 — Timing-Luck: Wie stark hängt das Ergebnis vom Entscheidungstag ab?
- Statt am Monatsende wird alle 21 Handelstage entschieden, mit Phasenverschiebung phi = 0..20 Handelstage (21 Läufe): Signal an = Schlusskurs am Entscheidungstag >= Mittel der 12 Schlusskurse im Abstand von 21 Handelstagen (der Entscheidungstag und die 11 davor liegenden), Ausführung zum Schluss des Folgetags, Rest wie `base1x`. Dazu das Tranchen-Portfolio `tranche21`: Mittel der 21 Phasen-Läufe (je 1/21). Gleiche 17 Märkte und Kosten.
- Kriterium (Streuung): Es wird die Spannweite der 21 Phasen-Läufe berichtet (CAGR, MaxDD, UPI). "Timing-Luck groß", wenn die Spannweite der UPI > 0,25 oder des MaxDD > 3 Pp ist. Kriterium Tranche: `tranche21` besser als der Median der 21 Phasen-Läufe in UPI UND MaxDD. Hinweis: Der Lauf mit Monatsende-Entscheidung ist `base1x` und wird nicht in die 21 Phasen eingerechnet.

### H17 — Marktauswahl: Hängt der Vorteil an einzelnen Märkten?
- (a) Leave-one-out: 17 Körbe aus je 16 Märkten. (b) 300 Zufallsteilmengen aus je 8 bis 12 der 17 Märkte (feste Seeds, mindestens 6 gültige Märkte je Tag). Je Teilmenge `base1x` gegen Buy&Hold-Korb derselben Märkte.
- Kriterium: `base1x` hat in >= 95 % der Teilmengen den kleineren MaxDD UND in >= 80 % der Teilmengen den höheren UPI als Buy&Hold; es wird zusätzlich der schlechteste Fall und der Markt berichtet, dessen Entfernen den UPI am meisten senkt.

### H18 — Kosten und Umsetzung: Wie viel Spielraum gibt es?
- Kostenstufen 5, 10, 25 und 50 bp je Seite für `base1x`. Szenarien: A = Lab (Cash zum US-RF); B = CFD (Finanzierung zu US-RF + 2,5 % p. a. auf den Nominalwert, solange der Markt long ist; Cash im Konto verzinst mit 0 %; Dividendenausgleich nicht modelliert und als Einschränkung genannt); C = Futures/ETF (10 bp, Cash zum US-RF). Ergebnis je Szenario: CAGR, MaxDD, UPI. Zusätzlich: wie viele bp Zusatzkosten je Seite bzw. wie viel Prozent Finanzierungsaufschlag p. a. den CAGR-Vorsprung gegenüber reinem US-RF-Cash aufzehren.
- Kriterium: keines (reine Messung); berichtet wird, ab welcher Kostenstufe `base1x` den UPI von Buy&Hold verliert.

**Ergebnisse Prüfblock P1 (2026-10-26).** Je Eintrag ein umsetzender Agent (Skript `scripts/check_h1x_*.py`, Tests `tests/test_h1x_*.py`, Ergebnisse `results/H1x_*.csv`) und ein unabhängiger Opus-Gegenprüfer mit eigenem Nachrechnen; alle fünf Gegenprüfungen bestätigen Umsetzung nach Registrierung und die Zahlen (kleine Auslegungen unten genannt). Kriterien wurden nicht geändert.

- **H14 Placebo: BESTANDEN.** 1000 Markov-Placebos (gleiche Marktzeit 66,0 %, gleiche Wechselhäufigkeit je Markt). Placebo Median / p5 / p95: CAGR 6,32 % / 5,36 % / 7,22 %, MaxDD −34,74 % / −39,53 % / −29,26 % (bestes Placebo −23,31 %), UPI 0,683 / 0,491 / 0,961. `base1x`: CAGR 7,30 %, MaxDD −14,75 %, UPI 1,081 (Perzentilrang 98,9; Schwelle p95 0,961), MaxDD besser als alle 1000 Placebos. Kriterium UPI >= p95 UND MaxDD besser als p75: erfüllt. Einschränkungen (Gegenprüfer): Übergangswahrscheinlichkeiten aus der ganzen Markthistorie geschätzt (Schätzung nur ab 1991 gibt dasselbe Urteil: UPI-p95 0,973, Rang 98,3); Placebo-Märkte unabhängig gezogen, was die Placebo-Streuung des Korbs nach unten verzerrt, also günstig für `base1x` ist; nur Markov-Kette erster Ordnung. Beim UPI knapp, klar beim Drawdown.
- **H15 Bootstrap: BESTANDEN (Verlustvorteil).** Stationärer Block-Bootstrap, 2000 Ziehungen, Blocklänge 60. Differenz `base1x` minus B&H (Median [5.; 95. Perzentil]): CAGR −1,01 Pp [−4,11; +2,28]; MaxDD +20,96 Pp [+7,80; +38,89] (99,5 % der Ziehungen > 0); UPI +0,449 [−0,158; +1,201]; Sharpe +0,135 [−0,105; +0,379]. P(CAGR `base1x` < B&H) = 70,0 %. Kriterium p05(MaxDD-Differenz) = +7,80 Pp > 0: erfüllt (Seeds 16/17: +7,60 / +8,13). **Nicht belegt:** ein Renditenachteil (Intervall schließt 0 ein), aber auch kein Vorteil bei UPI und Sharpe (Intervalle schließen 0 ein). Wichtiger Zusatzbefund des Gegenprüfers: Im Bootstrap liegt der MaxDD von `base1x` im Median bei −20,9 % (5./95. Perzentil −31,6 % / −15,1 %); in 97,0 % der Ziehungen (1939 von 2000) ist er schlechter als der historische Wert −14,75 %. Zu erwarten sind eher −20 bis −30 %, nicht −15 %. B&H Median −42,6 %.
- **H16 Timing-Luck: URTEIL "Timing-Luck GROSS"; Tranchen-Kriterium knapp erfüllt.** 21 Phasen (Entscheidung alle 21 Handelstage, Phasen 0..20), Index 1991-03-05 bis 2022-12-30. Spannweite der Phasen: CAGR 6,58 % bis 7,55 %, MaxDD −24,02 % bis −15,93 % (8,09 Pp), UPI 0,90 bis 1,20 (0,308); Median UPI 1,041, Median MaxDD −20,71 %. `base1x` (Monatsende): MaxDD −14,75 %, besser als alle 21 Phasen; UPI-Rang 8 von 22. `tranche21`: CAGR 7,15 %, MaxDD −20,40 %, UPI 1,053 (Median-Vergleich knapp erfüllt: +0,012 UPI, +0,31 Pp). Gegenprüfer: Alle 21 Phasen haben ihr MaxDD-Tief im Corona-Crash (März 2020); außerhalb liegen alle Phasen bei −14,0 % bis −16,3 %, gleichauf mit `base1x`. `base1x` fiel im Crash Feb. bis März 2020 nur um 11 % vom Hoch (Kalenderjahr 2020: +10,0 %; Entscheidung zum Monatsende Februar), sein MaxDD stammt aus 1998. Die ganze Streuung hängt also an einem einzigen schnellen Crash; die Aussage "realistisch −20 %" gilt für Crashs wie 2020. Auslegungen: Phase je Markt auf dessen eigener Handelstage-Reihe (kein gemeinsamer Kalendertag); BTC (7-Tage-Woche) hat ein kürzeres Fenster; Index 8043 statt 8046 Tage.
- **H17 Marktauswahl: BESTANDEN.** Leave-one-out: MaxDD kleiner 17 von 17, UPI höher 17 von 17 (kleinster UPI-Vorsprung +0,419 ohne KOSPI). Entfernen von BTC senkt den UPI am meisten (0,942 statt 1,081), danach Gold (0,949) und KOSPI (0,989). 300 Zufallsteilmengen (8–12 Märkte): MaxDD kleiner 300 von 300 (Vorsprung Median +28,8 Pp, Minimum +19,7 Pp), UPI höher 298 von 300 (99,3 %); die beiden Ausreißer sind 8-Märkte-Körbe mit Start 2003/2004, denen der Bärenmarkt 2000–02 fehlt. Kriterium (>= 95 % MaxDD, >= 80 % UPI): erfüllt. Gegenprüfer: Der Test prüft die Marktauswahl, nicht Zeitraum oder Regime; Teilmengen überlappen stark (nicht unabhängig); **bei der Rendite liegt `base1x` in 290 von 300 Zufallsteilmengen und in 17 von 17 LOO-Körben unter Buy&Hold (Median −0,79 Pp).**
- **H18 Kosten und Umsetzung: reine Messung (kein Kriterium).** Szenario A (Lab, Cash zum US-RF), CAGR / MaxDD / UPI: 5 bp 7,38 % / −14,71 % / 1,108; 10 bp 7,30 % / −14,75 % / 1,081; 25 bp 7,05 % / −15,28 % / 1,004; 50 bp 6,64 % / −16,50 % / 0,886 (B&H 8,25 % / −47,09 % / 0,590). Der UPI fällt erst bei etwa 125 bp je Seite unter B&H. Szenario C (Futures/ETF, 10 bp, Cash zum US-RF) = A bei 10 bp (per Konstruktion identisch: Rollkosten, TER, Tracking und Spreads von Futures/ETF sind nicht modelliert). **Szenario B (CFD: Finanzierung US-RF + 2,5 % p. a. auf den vollen Nominalwert solange long, Cash 0 %):** CAGR 3,15 % (10 bp) bis 3,23 % (5 bp), MaxDD −22,0 %, UPI 0,31, also nur 0,9 Pp über reinem US-RF-Cash (2,28 %) und UPI unter B&H (0,59). Zum Vergleich B&H mit derselben CFD-Finanzierung: 3,21 % / −53,8 % / UPI 0,156. Break-even Finanzierungsaufschlag (Cash 0 %, 10 bp): 3,76 % p. a.; bei Cash zum US-RF (B2) 4,74 % p. a. Der Kostentreiber ist die Finanzierung des Nominalwerts, nicht der Spread. Einschränkungen: Dividendenausgleich nicht modelliert (er würde die CFD-Kosten bei Aktienindizes teilweise ausgleichen), Aufschläge und Cash-Verzinsung sind je Anbieter verschieden, B&H-Vergleich asymmetrisch (kostenfrei).

**Gesamtbild P1 (2026-10-26):** Der Verlustvorteil gegenüber Buy&Hold ist robust (nicht vom Zufall, nicht von einzelnen Märkten, H14/H15/H17) und der Renditenachteil von etwa 1 Pp ist möglich, aber statistisch nicht belegt. **Die Höhe des historischen MaxDD (−14,75 %) ist optimistisch:** Bootstrap-Median −20,9 %, Phasen-Median −20,7 %, Corona-artiger Crash −16 % bis −24 %. Als Erwartung gelten −20 % bis −30 %. Tranchen (`tranche21`) nehmen den Termin-Zufall heraus und halten die Rendite (7,15 %). Mit CFDs und Finanzierung zum vollen Nominalwert bleibt vom Renditeabstand zum Geldmarkt kaum etwas; Futures oder ETFs sind kostenseitig deutlich besser.

### H19 — Struktur-Stop an Swing-Lows (Support-/Liquiditätszonen) und Swing-Low-Trail (Auftrag von Nick 2026-10-26)
- Datum eingetragen: 2026-10-26 (VOR dem Test). Anlass: Nick will "klare Liquidity Zones und Support/Resistance" im Algorithmus, Fokus MT5. Belege: Brock/Lakonishok/LeBaron 1992 (Trading-Range-Durchbruch), Osler 2000/2003 (Support-/Resistance-Niveaus im FX, vor allem Intraday), Lo/Mamaysky/Wang 2000 (Chartmuster, schwach); Swing-Low-Trailing ist Praktikerstandard ohne belastbaren Beleg für Monatsfilter. H11/H13: Vol-basierte Stops waren im Korb schlechter. Es ist eine Hypothese.
- Definitionen (kausal, Zeitraster Handelstage): **Pivot-Tief** am Tag i, wenn der Kurs (Python: Schlusskurs; MT5: Tages-Tief) am Tag i <= alle Kurse der Tage i−k..i+k mit k = 10; bestätigt erst am Tag i+10 (kein Blick in die Zukunft). **Zone** = Pivot-Tief-Niveau L; **Stop-Niveau** = L − 0,5 x ATR (Python: Mittel von |Schlusskurs-Änderung| der letzten 14 Tage; MT5: ATR(14) D1) am Entscheidungstag. **Liquiditätszone** ist die Fläche unter dem Pivot-Tief: Stop-Orders sammeln sich dort, daher der Puffer.
- Regel (je Markt-Sleeve, Gewicht 1,0 bei LONG, sonst wie `base1x`): Beim Einstieg (Ausführungstag, Einstiegskurs E) wird das jüngste bestätigte Pivot-Tief L mit L < E aus den letzten 120 Handelstagen gesucht. Anfangs-Stop S0 = L − 0,5 x ATR. Der Abstand d = E − S0 wird auf [1R, 4R] begrenzt (R = 2 x sigma_E / Wurzel(12) x E wie in H13); gibt es kein Pivot-Tief, gilt d = 1R. Schließt der Kurs unter dem Stop am Tag t, Ausstieg zum Schluss von t+1, Wiedereinstieg nur am nächsten Monatsende mit Signal LONG. **`sr_stop`:** Stop bleibt auf S0. **`sr_trail`:** Wird während der Position ein neues Pivot-Tief L_neu bestätigt, ist der Kandidat L_neu − 0,5 x ATR; Stop = max(Stop, Kandidat), sinkt nie. Der Monatsfilter bleibt unverändert und steigt unabhängig aus.
- Kosten/Märkte/Zeitraum wie H13 (17 Märkte, 10 bp je Seite, Cash = US-RF, 1991-02 bis 2022-12, Holdout zu); zusätzlich informativ S&P 500 allein 1928–2022 und die Referenzen `base1x`, H13-`steps`.
- Kriterium (wie H13): Variante wird nur Standard, wenn gegen `base1x` (a) MaxDD um >= 1,0 Pp besser UND (b) CAGR höchstens 0,5 Pp niedriger UND (c) Sharpe nicht niedriger UND (d) UPI nicht niedriger UND (e) UPI in beiden Hälften nicht niedriger UND (f) S&P-allein-UPI nicht niedriger. Sonst bleibt der Stop Schalter AUS (im EA als Option vorhanden).
- Anzahl Läufe: 2 (`sr_stop`, `sr_trail`).
- Ergebnis (2026-10-26, `scripts/check_h19_sr_stop.py` mit 9 Tests, von mir aus `results/H19_basket_returns.csv` nachgerechnet; `sleeve4` ohne Stop = `base1x`, die Referenz `steps` stimmt mit H13 überein): 17 Märkte, 1991-02 bis 2022-12. Korb (CAGR / MaxDD / UPI / Sharpe): `base1x` 7,30 % / −14,75 % / 1,081 / 0,628; `sr_stop` 7,08 % / −15,31 % / 1,012 / 0,606; `sr_trail` 5,25 % / −18,26 % / 0,662 / 0,441; `steps` (H13) 6,29 % / −15,82 % / 0,837 / 0,533. Hälften (UPI base1x / sr_stop / sr_trail): 1991–2006 1,56 / 1,54 / 1,14; 2007–2022 0,68 / 0,59 / 0,30. S&P 500 allein 1928–2022 (CAGR / MaxDD / UPI): `base1x` 6,87 % / −52,07 % / 0,45; `sr_stop` 6,93 % / −51,82 % / 0,47; `sr_trail` 6,44 % / −34,93 % / 0,65.
  - Kriterien `sr_stop`: (a) MaxDD −0,57 Pp statt +1,0 Pp besser: NICHT erfüllt; (b) CAGR −0,22 Pp: erfüllt; (c) Sharpe 0,606 < 0,628: NICHT erfüllt; (d) UPI 1,012 < 1,081: NICHT erfüllt; (e) Hälften: NICHT erfüllt; (f) S&P-UPI 0,47 >= 0,45: erfüllt. Gesamt: NICHT erfüllt. `sr_trail`: (a) −3,51 Pp: NICHT erfüllt; (b) −2,05 Pp: NICHT erfüllt; (c)/(d)/(e) NICHT erfüllt; (f) erfüllt. Gesamt: NICHT erfüllt.
  - Beschreibend (nicht für die Entscheidung): Auf dem S&P 500 allein senkt der Swing-Low-Trail den größten Verlust deutlich (−34,9 % statt −52,1 %), im Korb schadet er. MT5-Strategietester US500 2012–2026 (EA v3): Struktur-Stop fest 8 283 USD bei 26,5 % Equity-DD (Basis 8 238 USD / 27,0 %), Swing-Low-Trail 6 124 USD bei 27,2 % (26 Trades). Das stimmt mit dem Python-Befund überein: fester Struktur-Stop neutral, Trail schlechter. [Vorbehalt: MT5-Läufe im Modell 2 (Nur Eröffnungspreise) sind für Stops nicht belastbar; Grundlage ist der Python-Befund.]
- Status: NICHT BESTANDEN. Beide Stops bleiben Schalter (AUS) im EA (`InpStopMode` 2 und 3).

### H20 — Tranchen: Entscheidung auf 4 Tage verteilen (praxisnahe Umsetzung von H16-`tranche21`)
- Datum eingetragen: 2026-10-26 (VOR dem Test). Anlass: H16 zeigte großen Timing-Luck (MaxDD −15,9 % bis −24,0 % je Entscheidungstag); `tranche21` hielt die Rendite und lag knapp über dem Phasen-Median. Ein Privatanleger setzt eher 4 Tranchen um als 21.
- Regel: Wie H16, aber nur die Phasen phi in {0, 5, 10, 15} des 21-Tage-Rasters, Gewicht je 1/4 (`tranche4`), Entscheidung/Ausführung/Kosten/Märkte/Zeitraum wie H16. Vergleich: `base1x`, die 21 Einzelphasen (Median), `tranche21`.
- Kriterium (vorab): `tranche4` besteht, wenn (a) MaxDD besser als der Median der 21 Einzelphasen UND (b) UPI nicht niedriger als der Median der 21 Einzelphasen UND (c) CAGR nicht mehr als 0,7 Pp unter `base1x`. Sonst: kein Vorteil durch 4 Tranchen belegt.
- Anzahl Läufe: 1 (`tranche4`; `tranche21` und Phasen kommen aus H16).
- Ergebnis (2026-10-26, `scripts/check_h20_tranche4.py` mit 7 Tests, aus `results/H20_basket_returns.csv` nachgerechnet; Index 1991-03-05 bis 2022-12-30, 8043 Tage): `base1x` 7,28 % / −14,75 % / UPI 1,078 / Sharpe 0,625; `tranche4` (Phasen 0, 5, 10, 15) 7,09 % / −19,83 % / 1,031 / 0,609; `tranche21` 7,15 % / −20,40 % / 1,053 / 0,616; Median der 21 Einzelphasen MaxDD −20,71 %, UPI 1,041. Hälften (MaxDD / UPI): 1991–2006 `base1x` −14,75 % / 1,550, `tranche4` −13,43 % / 1,547; 2007–2022 `base1x` −14,54 % / 0,676, `tranche4` −19,83 % / 0,605.
  - Kriterien: (a) MaxDD −19,83 % besser als Median −20,71 %: erfüllt; (b) UPI 1,031 nicht niedriger als Median 1,041: NICHT erfüllt (Differenz −0,010; das Kriterium lässt keine Toleranz zu); (c) CAGR −0,20 Pp gegen `base1x` (Grenze −0,7 Pp): erfüllt. Gesamt: NICHT erfüllt.
- Status: NICHT BESTANDEN. Vier Tranchen sind kein belegter Vorteil; sie nehmen den Termin-Zufall heraus (realistischer MaxDD ca. −20 % statt −14,75 %), liegen beim UPI aber knapp unter dem Phasen-Median.

### H21 — Fair-Value-Gap-Stop (FVG) als Struktur-Stop (Auftrag von Nick 2026-10-26)
- Datum eingetragen: 2026-10-26 (VOR dem Test). Anlass: Nick will mit Fair Value Gaps arbeiten (Drei-Kerzen-Ungleichgewicht, Konzept aus dem ICT-/Smart-Money-Umfeld). Belege: keine akademische Quelle für die Wirksamkeit gefunden oder geprüft; verwandt mit Kurslücken-/Gap-Fill-Studien (z. B. Gap-Fill-Effekte bei Aktien, gemischte Ergebnisse) und mit Unterstützung/Widerstand (siehe H19). Es ist eine Hypothese ohne Beleg; H19 und H11/H13 sprechen eher gegen Stops im Korb.
- Definition (Tages-OHLC, kausal): **Bullische FVG** entsteht am Tag t (bekannt zum Schluss von t), wenn Low[t] > High[t−2]. Zone = [unten = High[t−2], oben = Low[t]]. Größe = oben − unten; nur Zonen mit Größe >= 0,25 x ATR (ATR = Mittel der True Range der letzten 14 Tage am Tag t) zählen. Eine bullische FVG ist **ungültig (mitigiert)** ab dem ersten Tag u > t, an dem der Schlusskurs unter dem unteren Rand liegt. Aktiv nur innerhalb der letzten 120 Handelstage.
- Regel (je Markt-Sleeve, Gewicht 1,0 bei LONG, sonst wie `base1x`; Einstieg/Ausstieg/Wiedereinstieg/Kosten wie H13 und H19): Beim Einstieg (Einstiegskurs E, Entscheidungstag f) wird unter den am Tag f aktiven, unmitigierten bullischen FVGs mit oberem Rand < E diejenige mit dem höchsten unteren Rand gewählt. Anfangs-Stop S0 = unterer Rand − 0,5 x ATR_f; Abstand d = E − S0 auf [1R, 4R] begrenzt (R = 2 x sigma_f / Wurzel(12) x E wie H13); gibt es keine FVG, ist d = 1R. **`fvg_stop`:** Stop bleibt fest. **`fvg_trail`:** Entsteht während der Position am Tag t eine neue bullische FVG, ist der Kandidat unterer Rand − 0,5 x ATR_t; Stop = max(Stop, Kandidat), sinkt nie. Schließt der Kurs unter dem Stop, Ausstieg zum Schluss des Folgetags; Wiedereinstieg nur am nächsten Monatsende mit Signal LONG.
- Daten: Tages-OHLC der 17 Märkte aus dem lokalen Cache (qlab.data.load_ticker liefert Open/High/Low/Close); Zeitraum wie H13 (1991-02 bis 2022-12); S&P 500 allein nur im Zeitraum, für den OHLC im Cache vorliegt (informativ).
- Kriterium (wie H13/H19): Stop-Variante wird nur Standard, wenn gegen `base1x` (a) MaxDD um >= 1,0 Pp besser UND (b) CAGR höchstens 0,5 Pp niedriger UND (c) Sharpe nicht niedriger UND (d) UPI nicht niedriger UND (e) UPI in beiden Hälften nicht niedriger UND (f) S&P-allein-UPI nicht niedriger (im verfügbaren Zeitraum). Sonst bleibt der Stop Schalter AUS.
- Anzahl Läufe: 2 (`fvg_stop`, `fvg_trail`).
- Ergebnis (2026-10-26, `scripts/check_h21_fvg_stop.py` mit 11 Tests, aus `results/H21_basket_returns.csv` nachgerechnet; `sleeve5` ohne Stop reproduziert `sleeve3`/`base1x` auf allen 17 Märkten mit Abweichung 0): 17 Märkte, 1991-02 bis 2022-12. Korb (CAGR / MaxDD / UPI / Sharpe): `base1x` 7,30 % / −14,75 % / 1,081 / 0,628; `fvg_stop` 7,09 % / −15,43 % / 1,010 / 0,606; `fvg_trail` 3,63 % / −21,62 % / 0,431 / 0,251. Hälften (UPI base1x / fvg_stop / fvg_trail): 1991–2006 1,56 / 1,53 / 1,15; 2007–2022 0,68 / 0,59 / 0,15. S&P 500 allein 1960–2022 (OHLC im Cache, informativ): `base1x` 8,26 % / −33,24 % / 1,10; `fvg_stop` 8,29 % / −33,24 % / 1,10; `fvg_trail` 5,05 % / −30,66 % / 0,60. Einstiege ohne FVG: 2,4 % (`fvg_stop`), 3,1 % (`fvg_trail`).
  - Kriterien: `fvg_stop`: (a) MaxDD −0,68 Pp: NICHT erfüllt; (b) CAGR −0,21 Pp: erfüllt; (c) Sharpe 0,606 < 0,628: NICHT erfüllt; (d) UPI 1,010 < 1,081: NICHT erfüllt; (e) Hälften-UPI 1,53 < 1,56 und 0,59 < 0,68: NICHT erfüllt; (f) S&P-UPI 1,096 < 1,103 (in der Tabelle beide gerundet 1,10): NICHT erfüllt. Gesamt NICHT erfüllt. `fvg_trail`: alle Teilkriterien NICHT erfüllt (MaxDD −6,88 Pp schlechter, CAGR −3,67 Pp). Gesamt NICHT erfüllt.
  - Hinweis (Auslegung des Agenten): Der Lauf hat 17 Preis-Caches in `data_cache/` aktualisiert (der S&P-Cache beginnt jetzt 1960 statt 1990). Das Ergebnis der 17-Märkte-Zahlen ist davon unberührt (Zeitraum bis 2022-12-30, `base1x` reproduziert die bekannten Werte), alle 1147 Tests laufen.
- Status: NICHT BESTANDEN. FVG-Stop und FVG-Trail bleiben Schalter (AUS) im EA (`InpStopMode` 4 und 5). Der feste FVG-Stop löst im MT5-Test (2021–2026) nie aus; der FVG-Trail ist schlechter als die Basis.


### H-WF1 — Einheitlicher Walk-forward-Prüflauf aller 34 Strategien (Auftrag 2026-11-30, VOR dem Lauf eingetragen)
- Datum eingetragen: 2026-11-30, bevor ein Walk-forward, p-Wert, Ulcer oder CDaR einer Strategie gerechnet wurde.
- Idee: Alle registrierten Strategien mit base und vorab festgelegten Varianten durch denselben Walk-forward (5 Folds, Training wachsend ab 50 %, 21 Tage Embargo), Auswahl der Variante nur im Training, Messung nur im Test. Danach Mehrfachtest-Korrektur über alle Strategien.
- Daten: wie `run_all.py`, gekürzt auf 2022-12-31. Holdout ab 2023 bleibt zu.
- Konkurrenten: SPY bzw. US-Gesamtmarkt (French) auf denselben Testtagen.
- Tests: F1 Sharpe-Vorsprung (Bootstrap), F2 Alpha (Newey-West), je einseitig, Holm α = 0,05 maßgeblich, BH q = 0,10 nur Screening.
- Einstufung: Edge-Kandidat = Holm in F1 und F2 + Sharpe > Benchmark + DSR ≥ 0,95. Sicherer Halter = Ulcer ≤ 0,5 × Benchmark, Sharpe ≥ Benchmark − 0,10, CAGR > 0, Bootstrap-p95-MaxDD (10 J.) < 25 %.
- Anzahl Versuche: je Strategie ein Eintrag `H-WF1/wf_oos` im Versuchs-Register (bis 34).
- Erwartung: 0 Edge-Kandidaten, 3–8 sichere Halter.
- Volle Festlegung: `results/PREREG_hwf1_wf_alle_2026-11-30.md`.
- Ergebnis (2026-11-30, `results/SUMMARY_hwf1_wf_all.md`): 32 von 34 gerechnet (2 Anleihen-Strategien ohne Shiller-Daten). Edge-Kandidaten 0. F1 nach Holm 0, F2 nach Holm 2 (nur nicht handelbare French-Reihen). Sichere Halter 2: `tom_spy_m2_p3` (Index, ETF-Version besteht nicht) und `index_etf_ibs_rsi2_longonly` (Rendite 7 Pp. unter dem Markt). Mittlerer Walk-forward-Testrang 0,51.
- Status: **kein Edge bestätigt**; Erwartung (0 Edge) getroffen, sichere Halter weniger als erwartet (2 statt 3–8).

## Prüfblock P2 (2026-10-27, VOR dem Lauf eingetragen): Messfehler-Check des Korbs nach der Verifikation V5
Anlass: Die unabhängige Prüfung V5 meldet, dass `tp.basket` Tage mit weniger als 8 offenen Märkten verwirft (darunter 765 Wochenenden, an denen nur BTC handelt) und dadurch deren Renditen verloren gehen, und dass BTC (erst ab 2015 im Korb) etwa 0,9 Pp CAGR beiträgt. Das sind Messfragen, keine neue Strategie: Es gibt keine Auswahl und keine Parameter. Behauptungen des Prüfers (CAGR 7,55 %, MaxDD −15,79 %, UPI 1,118 gefaltet; CAGR 6,40 %, UPI 0,942 ohne BTC) sind noch nicht von mir nachgerechnet.

### P2 — Korb mit eingefalteten Tagen und ohne Bitcoin
- Varianten (je für `base1x` und den Buy&Hold-Korb, Märkte, Sleeve-Renditen, Kosten und Zeitraum unverändert wie H12; mindestens 8 Märkte): **A** wie bisher (Tage mit < 8 Märkten verwerfen, muss `base1x` aus H12 exakt reproduzieren); **B** gefaltet: statt zu verwerfen, werden die Tagesrenditen jedes Marktes über die verworfenen Tage aufgezinst und zur Rendite des nächsten behaltenen Tages desselben Marktes gerechnet (Tage ohne Handel zählen als 1,0; Markt ohne jede Beobachtung in der Gruppe bleibt NaN); die Cash-Rendite rf wird über dieselben Gruppen aufgezinst; **C** ohne BTC-USD (16 Märkte, Verwerfen wie A); **D** ohne BTC-USD und gefaltet.
- Erwartung (Behauptung von V5, nicht bestätigt): B hebt CAGR auf rund 7,5 % und senkt MaxDD auf rund −15,8 %; C senkt CAGR auf rund 6,4 % (UPI rund 0,94) bei MaxDD rund −14,75 %.
- Berichts-Kriterium (keine Strategieänderung, nur Berichtsgrundlage): (1) Weicht B beim MaxDD um mehr als 0,75 Pp von A ab, werden die Kopfzahlen in README/STRATEGIE auf B umgestellt und A als alte Zahl vermerkt. (2) Liegt C um mehr als 0,5 Pp CAGR unter A, nennen README und STRATEGIE die Spanne "mit BTC / ohne BTC" in der Kopfzeile. (3) Bleibt der Vorteil gegenüber Buy&Hold beim MaxDD in B, C und D erhalten (MaxDD besser als der Buy&Hold-Korb derselben Variante), bleibt die Aussage "kleinerer Verlust" stehen; sonst wird sie eingeschränkt.
- Anzahl Läufe: 4 Varianten (Messvarianten, keine Auswahl; zählen nicht als Strategieversuche).
- Nicht Teil von P2: das 21-Tage-Raster von H16/H20 für BTC (7 Zeilen pro Woche statt 5); dafür fehlt noch ein eigener Eintrag.
- Ergebnis (2026-10-27, `scripts/check_p2_btc.py` mit 8 Tests, `results/P2_btc.csv`; Variante A reproduziert H12 `base1x` exakt: CAGR 7,3013 %, MaxDD −14,7462 %): 8046 Tage (A, B), 8042 Tage (C, D). `base1x` / Buy&Hold-Korb (CAGR / MaxDD / UPI): **A** 7,30 % / −14,75 % / 1,081 und 8,25 % / −47,09 % / 0,590; **B** (gefaltet) 8,07 % / −16,02 % / 1,203 und 9,07 % / −46,85 % / 0,637; **C** (ohne BTC) 6,40 % / −14,75 % / 0,942 und 7,25 % / −47,09 % / 0,521; **D** (ohne BTC, gefaltet) 6,92 % / −15,16 % / 1,033 und 7,81 % / −46,85 % / 0,552. Sharpe `base1x`: A 0,628, B 0,684, C 0,535, D 0,569.
  - Kriterien: (1) MaxDD B minus A = −1,27 Pp (Schwelle 0,75 Pp): ERFÜLLT, die Kopfzahlen in README und STRATEGIE werden auf B umgestellt, A bleibt als alte Messung vermerkt. (2) CAGR C minus A = −0,91 Pp (Schwelle 0,5 Pp): ERFÜLLT, die Spanne "mit BTC / ohne BTC" wird genannt. (3) Der Verlustvorteil gegenüber Buy&Hold bleibt in B, C und D erhalten (−16,02 % gegen −46,85 %; −14,75 % gegen −47,09 %; −15,16 % gegen −46,85 %).
  - Abweichung zur Behauptung von V5: V5 meldete für das Einfalten der BTC-Wochenenden CAGR 7,55 %, MaxDD −15,79 %, UPI 1,118. Die hier registrierte Variante B faltet alle verworfenen Tage (auch Wochentage mit weniger als 8 offenen Märkten) und kommt auf 8,07 % / −16,02 % / 1,203. Die V5-Zahl habe ich nicht reproduziert; die Differenz ist nicht aufgeklärt (Vermutung, nicht geprüft: V5 hat nur BTC eingefaltet). Der BTC-Beitrag von etwa 0,9 Pp CAGR (A gegen C) ist bestätigt (V5: 0,9 Pp).
  - Einordnung: Das Verwerfen hat Strategie und Buy&Hold gleichermaßen etwa 0,8 Pp Rendite gekostet (der Abstand bleibt etwa −1,0 Pp); der größte Verlust der Strategie wird −16,0 % statt −14,7 %. Für alle relativen Vergleichstests H11–H21 ändert sich nichts, weil sie dieselbe Konstruktion (A) verwenden; absolute Kopfzahlen sind ab jetzt B.
- Status: Messbefund bestätigt (BTC-Beitrag; Verwerfen kostet Rendite und verschiebt den MaxDD). Die alte Kopfzahl (7,3 % / −14,7 %) wird ersetzt.

### P3 — Vergleich mit S&P 500 und MSCI World (Auftrag von Nick, 2026-10-27, VOR dem Lauf eingetragen, beschreibend)
- Frage: Hätte der Korb (`base1x` und die bisherigen Varianten) gegenüber Buy&Hold auf dem S&P 500 und auf dem MSCI World ein Plus oder ein Minus gebracht, bei Rendite, größtem Verlust, Jahren im Minus und Jahren vorn?
- Daten: S&P 500 Preisindex (`^GSPC`, lange Reihe wie im Korb); MSCI World USD Preisindex (Yahoo `^990100-USD-STRD`, ab 1972, Standard-Index ohne Dividenden); Strategie-Reihen aus den vorhandenen Ergebnisdateien (H12, H19, H20, H21, P2). Gemeinsamer Zeitraum: alle Reihen auf den gemeinsamen Handelstagen, bis 2022-12-30 (Holdout bleibt für den Korb zu; die Strategie wird nach 2022 nicht ausgewertet).
- Messung: Reihen werden über ihren NAV auf die gemeinsamen Tage gelegt (mehrtägige Lücken aufgezinst). Berichtet: CAGR, größter Verlust, UPI, Sharpe, Endwert von 100, Anzahl Kalenderjahre im Minus, schlechtestes Jahr, Anzahl Jahre vorn gegenüber jedem Benchmark; ganzer Zeitraum und zwei Hälften.
- Kein Kriterium, keine Auswahl, keine Parameter: reine Beschreibung. Anzahl Läufe: 1 (zählt nicht als Strategieversuch).
- Einschränkungen vorab: Äpfel gegen Birnen (Korb aus 17 Märkten mit Cash-Phasen gegen reine Aktienindizes; Preisindizes ohne Dividenden benachteiligen Buy&Hold stärker als die Strategie, die zeitweise im Cash ist); der MSCI World wird nur als Buy&Hold-Benchmark genutzt, nicht als Strategie-Markt; keine Steuer; Lokalwährung des Korbs gegen US-Dollar-Index.
- Ergebnis (2026-10-27, `scripts/check_p3_benchmarks.py` mit 7 Tests, `results/P3_benchmarks.csv`, `P3_yearly.csv`): gemeinsamer Zeitraum 1991-03-05 bis 2022-12-30, 7906 Handelstage, 31 vollständige Kalenderjahre (1992–2022). CAGR / größter Verlust / Endwert von 100 / Jahre im Minus / schlechtestes Jahr: `base1x` A 7,25 % / −14,75 % / 926 / 10 von 31 / −11,2 %; `base1x` B (gefaltet) 8,02 % / −16,02 % / 1 163 / 10 von 31 / −12,4 %; Buy&Hold-Korb 17 Märkte 8,17 % / −47,09 % / 1 218 / 8 von 31 / −33,3 %; **S&P 500** 7,57 % / −56,78 % / 1 019 / 9 von 31 / −38,5 %; **MSCI World (USD)** 5,19 % / −59,07 % / 500 / 9 von 31 / −42,0 %.
  - Plus oder Minus gegenüber den Benchmarks (Strategie minus Benchmark): `base1x` A gegen S&P 500 CAGR −0,32 Pp, größter Verlust 42,0 Pp kleiner, Jahre vorn 12 von 31; gegen MSCI World CAGR +2,06 Pp, Verlust 44,3 Pp kleiner, Jahre vorn 15 von 31. `base1x` B gegen S&P 500 +0,45 Pp, Verlust 40,8 Pp kleiner, Jahre vorn 13 von 31; gegen MSCI World +2,83 Pp, Verlust 43,1 Pp kleiner, Jahre vorn 17 von 31. Die Strategie hatte also in 10 von 31 Jahren ein Minus (S&P 500 und MSCI World je 9), aber ein kleines.
  - Hälften (CAGR): 1991–2006 `base1x` A 9,77 % / B 10,68 % gegen S&P 500 8,74 % und MSCI World 6,85 %; 2007–2022 A 4,82 % / B 5,46 % gegen S&P 500 6,43 % und MSCI World 3,57 %. In der zweiten Hälfte liegt die Strategie bei der Rendite hinter dem S&P 500 (−1,6 bzw. −1,0 Pp).
  - Varianten (CAGR / größter Verlust): `vt15_cap10` 5,94 % / −12,59 %; `ens3` 7,21 % / −13,47 %; Stufen-Stop 6,23 % / −15,82 %; Swing-Low-Stop 7,03 % / −15,31 %; Swing-Low-Trail 5,20 % / −18,26 %; FVG-Stop 7,03 % / −15,43 %; FVG-Trail 3,58 % / −21,62 %; 4 Tranchen 7,05 % / −19,83 %. Alle liegen bei der Rendite 0,3 bis 4,0 Pp unter dem S&P 500; keine liegt bei Rendite und Verlust gleichzeitig vor `base1x` B.
  - Lesart: Der Vorteil der Strategie liegt beim Verlust (rund 40 Pp kleiner), nicht bei der Rendite. Gegenüber dem MSCI World ist die Rendite vorn, weil der MSCI World in diesem Zeitraum als Preisindex nur 5,2 % p. a. erreichte (Japan, Währung, ohne Dividenden); das ist kein Beleg für Stärke der Strategie, sondern für die Schwäche dieses Benchmarks in der Stichprobe.
  - Grenzen: Äpfel gegen Birnen (Korb aus 17 Märkten mit Cash-Phasen, Lokalwährungen, gegen reine Aktienindizes); Preisindizes ohne Dividenden benachteiligen Buy&Hold stärker; in-sample (Auswahl der Regel auf denselben Jahren); der S&P 500 ist selbst Korbmitglied; keine Steuer; Vergangenheit ist kein Beleg für die Zukunft.
- Status: beschreibend abgeschlossen (kein Kriterium).

### P4 — H16 und H20 ohne Bitcoin (Raster-Check nach V5, 2026-10-28, VOR dem Lauf eingetragen)
- Anlass: V5 meldet, dass das 21-Handelstage-Raster in `sleeve_phase` (Grundlage von H16 und H20) für BTC-USD nicht passt, weil BTC 7 Zeilen pro Woche hat und die 12 Punkte des Durchschnitts damit nur etwa 8 Monate abdecken. Die Wirkung auf das Urteil ist nicht quantifiziert.
- Regel: H16 und H20 laufen unverändert (gleiche Skripte, gleiche Kriterien), aber mit der Marktliste ohne BTC-USD (16 Märkte, mindestens 8 Märkte je Tag). Ergebnisse gehen in eigene Dateien (`results/P4_*`), die H16/H20-Dateien bleiben unberührt.
- Berichts-Kriterium (keine Auswahl, keine Parameter): Ändert sich das Urteil von H16 ("Timing-Luck groß", Tranchen-Kriterium) oder von H20 (`tranche4` nicht bestanden)? Wenn ja, wird das in HYPOTHESEN und STRATEGIE vermerkt; wenn nein, gilt das Urteil auch ohne BTC.
- Anzahl Läufe: 2 (Messvarianten, keine Strategieversuche).
- Ergebnis (2026-10-28, `scripts/check_p4_ohne_btc.py`, Logs `results/P4_H16.log` und `P4_H20.log`, Daten `results/P4_*`; 16 Märkte, die Skripte H16 und H20 unverändert): **H16 ohne BTC:** Timing-Luck GROSS: JA. Spannweite der 21 Phasen: CAGR 5,74 % bis 6,69 % (0,95 Pp), MaxDD −23,71 % bis −16,34 % (7,37 Pp), UPI 0,75 bis 1,05 (0,298). `base1x` (Monatsende): CAGR 6,38 %, MaxDD −14,75 %, UPI 0,939, UPI-Rang 6 von 22. `tranche21` gegen den Median der Phasen: UPI 0,900 > 0,882 und MaxDD −20,43 % besser als −21,13 %: Tranchen-Kriterium ERFÜLLT. **H20 ohne BTC:** (a) MaxDD `tranche4` −20,03 % besser als Median −21,13 %: erfüllt; (b) UPI `tranche4` 0,881948 gegen Median 0,882061 (Differenz −0,0001): NICHT erfüllt (knapp); (c) CAGR 6,18 % gegen 6,38 % (−0,19 Pp): erfüllt; Gesamturteil NICHT erfüllt. Hälften: 1991–2006 `base1x` 9,84 % / −14,75 % / UPI 1,550, `tranche4` 9,84 % / −13,43 % / 1,547; 2007–2022 `base1x` 3,06 % / −14,38 % / 0,426, `tranche4` 2,69 % / −20,03 % / 0,355.
  - Einordnung: Beide Urteile bleiben wie mit BTC (H16: Timing-Luck groß, Tranchen-Kriterium erfüllt; H20: nicht bestanden, UPI knapp unter dem Phasen-Median). Das BTC-Raster ändert die Aussagen nicht. Beobachtung am Rand: Ohne BTC erreicht `base1x` in der zweiten Hälfte (2007–2022) nur 3,06 % p. a. (UPI 0,43) gegenüber 4,82 % mit BTC (BTC ist erst ab 2015 im Korb); die zweite Hälfte hängt also stark an diesem einen Markt.
- Status: abgeschlossen, die Urteile von H16 und H20 bleiben unverändert.


### H-ID1 — Intraday Guide v5 Full als Handelsregel (MT5-Backtest + Alpaca-Papier)
- Datum eingetragen: 2026-11-09 (VOR jedem Backtest und vor dem ersten Papier-Trade)
- Idee: Die Regeln des Indikators (Opening Range 30 min, Ausbruch/Ruecksetzer, Filter 1h-EMA50 + Vortagesschluss + VWAP, Stop 1,5 ATR(15 min), Ziel 2R, Zeitstopp 240 min, max. 3 Trades / 2 Verluste je Tag) handeln automatisch.
- Mechanismus: Intraday-Momentum nach der Eroeffnung (Gao 2018, Zarattini 2024). Recherche R1-R10: brutto teils positiv, unabhaengig nachgebaut netto ~0. Erwartung daher: kein Vorteil nach Kosten.
- Daten: MT5-Strategietester mit Broker-Daten (XAUUSD, EURUSD; Modus "Jeder Tick basierend auf echten Ticks"), Standardeinstellungen, Session US 09:30-16:00 NY. Alpaca-Papier: GLD, FXE.
- Erwartete Kosten: echter Spread im Tester + 0 Kommission (CFD) bzw. Broker-Kommission; Alpaca ohne Kommission, Spread ueber Marktorder.
- Konkurrenten: Muenzwurf-Modus des EA (gleiche Zeiten, zufaellige Richtung), Buy&Hold des Instruments im selben Zeitraum.
- Abbruchkriterium: Gilt als "kein Vorteil", wenn (a) der Schnitt je Trade nach Kosten < +0,10 R ist ODER (b) der Abstand zum Muenzwurf kleiner als 2 Standardfehler ist ODER (c) die zweite Haelfte des Zeitraums negativ ist. Kein Herumdrehen an Parametern auf denselben Daten: Standardwerte zuerst, jede weitere Variante zaehlt als eigener Versuch.
- Anzahl getesteter Varianten: 1 (Standardwerte) je Instrument; Muenzwurf ist Kontrolle, keine Variante.
- Ergebnis (2026-11-09, MT5-Tester, MetaQuotes-Demo, M5, Modell „1 Minute OHLC“, 2024-11-01 bis 2026-11-01, 100.000 USD, 1:100, 500 USD Risiko je Trade):
  - EURUSD: 446 Trades, −19.755 USD, **−0,089 R je Trade**, t = −1,80.
  - XAUUSD: 420 Trades, −4.500 USD, **−0,021 R je Trade**, t = −0,43.
  - Kriterium (a) ist bei beiden verfehlt. Echte Ticks wurden nicht gerechnet: „1 Minute OHLC“ ist eher zu optimistisch und rettet ein negatives Ergebnis nicht.
  - Vorher gefundene und behobene EA-Fehler:
    1. Bei MetaQuotes-Demo ist der Gold-Tick-Wert falsch (0,10 statt 1,00), dadurch waren die Positionen 10-mal zu groß. Jetzt wird über `OrderCalcProfit` gerechnet.
    2. OnInit brach ab, wenn die Indikatoren noch nicht geladen waren. Sie werden jetzt beim nächsten Tick nachgeholt.
    3. Im Tester wurde der Hebel 1:100 nur im Format „1:100“ übernommen. Vorher galt 1:10, und 185 Orders wurden mangels Margin abgelehnt.
- Status: **verworfen** (kein Vorteil mit Standardwerten).

### H-ID1-OPT — Parameter-Optimierung des EA im MT5-Tester (Nicks Auftrag)
- Datum eingetragen: 2026-11-09, VOR jedem eigenen Optimierungslauf. Raster und Regeln standen schon in der Chat-Nachricht davor fest.
- Vorher gesehen (ehrlich vermerkt): Nicks eigene Läufe am 09.11. vormittags. Sie zählen nicht als Test, weil das Modell „nur Eröffnungspreise“ war und feste Fakten wie Server-Zeitzone und Terminzeiten mitoptimiert wurden. Ein Standardlauf EURUSD M5, 01.01.–08.11.2026 (Eröffnungspreise), endete bei −10,8 %. Das überschneidet sich mit dem Prüfzeitraum unten, hat das Raster aber nicht beeinflusst.
- Daten: Broker MetaQuotes-Demo, M5-Chart, Modell „1 Minute OHLC“, Zeitraum 2024-11-01 bis 2026-11-01. Forward-Datum 2026-03-01.
  - In-Sample (Optimierung): 2024-11-01 bis 2026-03-01, 16 Monate.
  - Out-of-Sample (ungesehen): 2026-03-01 bis 2026-11-01, 8 Monate.
- Konto: 100.000 USD, Hebel 1:100. Risiko 0,5 % des Startkapitals = 500 USD je Trade, fest. Schnitt in R = Erwartungswert je Trade / 500.
- Raster: 4 × 4 × 3 × 4 × 2 × 2 = **768 Kombinationen je Instrument**, vollständig gerechnet (nicht genetisch). Alle übrigen Werte bleiben auf Standard.

  | Parameter | Werte |
  |---|---|
  | Stop ATR × | 1,0 / 1,5 / 2,0 / 2,5 |
  | CRV | 1,5 / 2 / 2,5 / 3 |
  | Einstieg | Ausbruch / Rücksetzer / beides |
  | Opening Range (min) | 15 / 30 / 45 / 60 |
  | Session | US / London |
  | Tagesrichtung | laufend / aus |

- Instrumente: EURUSD und XAUUSD, also 1.536 Kombinationen insgesamt.
- Kriterium: „Custom max“ = t-Wert des Netto-Ergebnisses je Trade (OnTester im EA). Unter 30 Trades zählt der Wert als 0.
- Auswahlregel, vorab fest: **Kandidat = höchster In-Sample-t-Wert.** Nur dessen Out-of-Sample-Ergebnis zählt. Es wird nie nach dem Forward-Ergebnis ausgewählt.
- Diagnose: Rangkorrelation (Spearman) zwischen In-Sample- und Out-of-Sample-t-Wert über alle vorwärts getesteten Läufe, dazu der Anteil der Läufe mit positivem Out-of-Sample.
- Mehrfachtest: Der beste von 768 reinen Zufallswerten erreicht im Mittel einen t-Wert von etwa √(2·ln 768) ≈ 3,6. Ein In-Sample-t-Wert unter ~3,6 ist deshalb mit purem Glück vereinbar und **kein Beleg**.
- Annahme nur, wenn der Kandidat ALLE fünf Punkte erfüllt:
  1. Out-of-Sample-Schnitt ≥ +0,10 R je Trade nach Spread.
  2. Out-of-Sample-t-Wert ≥ 2.
  3. Out-of-Sample-Gewinn über dem 97,5-%-Perzentil von 100 Münzwurf-Läufen (gleiche Parameter, gleicher Zeitraum, Startwerte 1–100).
  4. Prüflauf mit echten Ticks im Out-of-Sample bestätigt Punkt 1.
  5. Die H-ID1-Kriterien gelten zusätzlich.
- Erwartung: kein Vorteil. Der In-Sample-Beste sieht gut aus (t ≈ 3–4), out-of-sample fällt er auf ≈ 0, die Rangkorrelation liegt bei ≈ 0.
- Selbst wenn er besteht: Das ist nur ein ungesehener Zeitraum von 8 Monaten. Danach kommen Alpaca-Papier und neue Daten. Über echtes Geld entscheidet allein Nick (Phase-7-Tor).
- Anzahl getesteter Varianten: geplant 1.536, tatsächlich **4.608**. MT5 ignoriert bei Auswahllisten (enum) die Schrittweite und hat deshalb auch DAX-Session sowie Tagesrichtung „Eröffnung“ und „EMA“ gerechnet: 2.304 Läufe je Instrument. Der Kandidat wurde trotzdem nur aus den vorab eingetragenen 768 gewählt. Die DAX-Session liefert bei EURUSD und Gold dieselben Zeiten wie London, also identische Ergebnisse.
- Ergebnis (2026-11-09):

  | | EURUSD | XAUUSD |
  |---|---|---|
  | Kandidat | London, nur Ausbruch, OR 15, Stop 2,0 ATR, CRV 1,5, Tagesrichtung laufend | US, nur Rücksetzer, OR 30, Stop 2,5 ATR, CRV 2,5, Tagesrichtung aus |
  | In-Sample | +0,143 R, t = 1,59, 150 Trades | +0,049 R, t = 1,15, 242 Trades |
  | Out-of-Sample | **+0,042 R, t = 0,33**, 81 Trades, PF 1,08, +1.689 USD | **−0,084 R, t = −1,35**, 119 Trades, PF 0,74, −4.976 USD |
  | Münzwurf (100 Läufe) | besser als 85 von 100 (nötig: > 97,5) | besser als nur 25 von 100, also schlechter als der typische Münzwurf |
  | Rangkorrelation In-Sample/Forward | +0,36 (n = 92) | **−0,37** (n = 93) |
  | Forward positiv | 23 von 92 | 6 von 93 |

  - Keine der 4.608 Kombinationen erreichte in-sample t > 2. Bestwert 1,70, Zufallserwartung ~3,9.
  - EURUSD verfehlt die Punkte 1, 2 und 3, XAUUSD verfehlt alle.
  - Nur als Beobachtung, nicht vorab eingetragen und deshalb kein Beleg: Bei EURUSD liegen London-Ausbruch mit kurzer OR immer oben, und die Variante Tagesrichtung „Eröffnung“ lag forward bei +0,156 R (t = 1,08, 64 Trades). Wenn überhaupt, ist das eine neue Hypothese, die nur auf **neuen** Daten geprüft werden darf, also ab 2026-11-02.
- Status: **verworfen**.

### H-ID1-OPT2 — Breite genetische Optimierung („optimier alles“, Nick 2026-11-09)
- Datum eingetragen: 2026-11-09, vor dem Lauf. Das Ergebnis des Rasters H-ID1-OPT kannte ich zu diesem Zeitpunkt noch nicht.
- Daten, Split, Konto und Kriterium: wie bei H-ID1-OPT.
- Algorithmus: genetisch (MT5 „Fast genetic“), Forward ab 2026-03-01.
- 24 Stellschrauben werden gleichzeitig optimiert:
  - Session, Opening Range, Restzeit, Haltedauer
  - Einstieg (inkl. Noise-Band), Ausbruch-Frische, Rücksetzer-Alter, VWAP-Abstand, Noise-Faktor
  - HTF-EMA-Länge, Tagesrichtung, schnelle und langsame EMA
  - ADX an/aus und Schwelle, Bias an/aus, VWAP-Art
  - Stop-Art, ATR ×, Ausstiegsart, CRV, Break-even
  - Max. Trades je Tag, Mittagspause

  Feste Fakten bleiben fest: Server-Zeitzone, Terminzeiten, Kontowerte.
- Auswahlregel und Annahme: identisch mit H-ID1-OPT (Kandidat = höchster In-Sample-t-Wert, alle fünf Annahmepunkte).
- Mehrfachtest: Der Suchraum hat über 10^12 Kombinationen, die genetische Suche probiert Tausende davon. Ein In-Sample-t-Wert hat hier praktisch **keinen** Beweiswert. Nur Forward und Münzwurf zählen.
- Erwartung: Der In-Sample-Beste wird noch besser aussehen als im Raster, der Forward-Einbruch noch stärker (klassisches Overfitting).
- Anzahl getesteter Varianten: je Instrument 8.704 genetische Läufe (EURUSD 4.814 verschiedene, XAUUSD 4.714), zusammen ca. 17.400.
- Ergebnis (2026-11-09):

  | | EURUSD | XAUUSD |
  |---|---|---|
  | In-Sample bester t | 3,61 (+0,335 R, PF 1,90, 144 Trades), Zufallserwartung ~4,1 | 3,18 (+0,156 R, PF 2,37, 129 Trades) |
  | Forward (1-Minuten-OHLC) | **+0,143 R, t = 1,09**, 75 Trades, PF 1,31, +5.374 USD | **−0,086 R, t = −1,04**, 59 Trades, PF 0,70 |
  | Münzwurf (100 Läufe, Forward) | besser als 94 von 100 (nötig: > 97,5) | nicht gerechnet, weil negativ |
  | Echte Ticks (Forward) | +0,178 R, t = 1,35, +6.681 USD | – |
  | Rangkorrelation In-Sample/Forward | +0,61 (viele fast gleiche Läufe, daher überschätzt) | **−0,50** |
  | Buy & Hold im Forward | EURUSD −4,9 % | Gold −26,6 % (in-sample +41,8 % über 2 Jahre) |

  - EURUSD erfüllt die Punkte 1 und 4, verfehlt aber 2 (t ≥ 2) und 3 (Münzwurf > 97,5).
  - Bei XAUUSD hat sich das Marktregime gedreht: Gold-Hausse in-sample, Absturz um 27 % im Forward. Was in-sample gut war, war danach schlecht.
  - Kandidat EURUSD: Session EU/London, nur Ausbruch, OR 15, Stop „weit“ 2 ATR, CRV 1,5, Tagesrichtung EMA, Bias-Filter an, max. 2 Trades je Tag, Haltedauer 360, Restzeit 240.
- Status: **verworfen**. Der EURUSD-London-Ausbruch bleibt als Idee für eine **neue** Hypothese, die nur auf Daten ab 2026-11-02 geprüft wird.

### H-ID2 — „Voll optimiert“: alle MT5-Modi, Rückwärts-Test, rollende Forward-Optimierung (Nick 2026-11-09)
- Datum eingetragen: 2026-11-09, vor allen Läufen dieses Blocks.
- Kandidat ist fest aus H-ID1-OPT2: EURUSD London-Ausbruch, OR 15, Stop „weit“ 2 ATR, CRV 1,5, Tagesrichtung EMA, Bias an, max. 2 Trades, Restzeit 240, Haltedauer 360. Er wird in diesem Block **nicht mehr verändert**.
- Einstellungen wie bisher: MetaQuotes-Demo, M5, Modell „1 Minute OHLC“ (wo nicht anders angegeben), 100.000 USD, 1:100, 500 USD Risiko je Trade. R = Netto / 500, aus der CSV jedes Trades (`InpDumpTag`). t-Wert = Mittel / Standardabweichung · √n.
- Die Teiltests:

  | Test | Daten | Annahme |
  |---|---|---|
  | **a. Rückwärts-Test** (entscheidend) | Kandidat auf EURUSD 2019-01-01 bis 2024-11-01. Diese Daten hat noch keine Optimierung gesehen. | Schnitt ≥ +0,10 R UND t ≥ 2 UND besser als das 97,5-%-Perzentil von 100 Münzwürfen UND beide Hälften (2019–2021, 2022–2024) positiv |
  | **b. Andere Märkte** (beschreibend) | Kandidat auf USDJPY 2019-01 bis 2026-11 und XAUUSD ab Verfügbarkeit bis 2026-11. Dazu der Market Scanner (alle Symbole der Marktübersicht, 2024-11 bis 2026-11). | „Überträgt sich“, wenn ≥ 60 % der FX-Majors im Scanner positiv sind |
  | **c. Rollende Forward-Optimierung** | Je Fenster 12 Monate optimieren, dann 6 Monate vorwärts. Raster: Session × Einstieg × OR {15, 30} × ATR {1,5; 2} × CRV {1,5; 2} × Tagesrichtung = 288 Kombinationen. Auswahl = höchster In-Sample-t-Wert, die Vorwärts-Stücke werden aneinandergehängt. EURUSD und USDJPY: Vorwärts 2020-01 bis 2026-11 (14 Fenster). XAUUSD: Vorwärts ab 2024-01 (6 Fenster). | je Symbol aneinandergehängt ≥ +0,10 R UND t ≥ 2 |
  | **d. Stress & Verzögerung** | Kandidat EURUSD, echte Ticks, 2026-03 bis 2026-11, Verzögerung zufällig / 500 ms / 2.000 ms | Schnitt bleibt ≥ 80 % des Werts ohne Verzögerung (+0,178 R) |
  | **e. Plateau** (Complete Optimization) | Nachbarschaft um den Kandidaten, 864 Kombinationen (ATR 1,5–2,5; CRV 1,25–2; OR 10–25; Trades je Tag 1–3; Restzeit 180–300; Stop-Art), 2024-11 bis 2026-11, Forward ab 2026-03 | robust, wenn ≥ 60 % der Nachbarn forward positiv sind UND der Median-Forward > 0 |
  | **f. Genetisch USDJPY** | 24 Stellschrauben wie bei OPT2, gleicher Zeitraum | wie bei H-ID1-OPT |
  | **g. Math Calculations** (beschreibend) | Prop-Challenge-Simulation (+10 % Ziel, −10 % Max-DD, −5 % Tag) mit den Trade-Werten aus a/c, Risiko je Trade 0,25–2 %, gleiche Rechnung mit Vorteil 0 als Gegenprobe | – |

- Endauswahl „voll optimiert“: Es zählt nur der Out-of-Sample-Beleg aus a und c, nie ein In-Sample-Wert. Besteht nichts, ist die Antwort „kein belastbares Setup“, und es wird gezeigt, was am nächsten dran war.
- Anzahl Varianten in diesem Block: a 1, b 1 Kandidat × Symbole, c 34 Fenster × 288, d 3, e 864, f ca. 8.700.
- Ergebnis (2026-11-10):

  | Test | Ergebnis | Urteil |
  |---|---|---|
  | a. Rückwärts 2019–2024 | 681 Trades, **−0,024 R, t = −0,54**, Münzwurf 26/100, Hälften +0,01 / −0,06 R, Max-DD −43 R | ❌ |
  | b. Andere Märkte | USDJPY 2019–2026 +0,032 R, t = 0,88. XAUUSD 2021–2026 −0,054 R, t = −1,25. Scanner 2024–26: nur 2 von 6 FX-Majors positiv (GBPUSD, USDJPY), US500 t = −3,4 | ❌ |
  | c. Rollende Forward-Optimierung | EURUSD 1.095 Trades −0,043 R, t = −1,27. **USDJPY 1.278 Trades +0,064 R, t = +2,01**, +40.582 USD, 6 von 7 Jahren positiv, 2024 −0,09. XAUUSD 563 Trades −0,035 R | ❌ (USDJPY knapp: t erfüllt, R < 0,10) |
  | d. Verzögerungen | 0 / zufällig / 500 / 2.000 ms: +0,178 / +0,204 / +0,179 / +0,201 R | ✅ |
  | e. Plateau | 846 von 864 Nachbarn in-sample positiv, 256 von 256 forward positiv, Median +0,172 R | ✅ für 2024–2026. Zusammen mit a heißt das: Es ist ein Regime-Effekt von 2024–2026, kein Dauer-Vorteil |
  | f. Genetisch USDJPY | 5.883 Läufe, bester in-sample t = 4,02 (Zufallserwartung ~4,2). Forward +0,237 R, t = 1,48, nur 36 Trades | ❌ (Punkt 2) |
  | g. Prop-Simulation | Mit den Trades aus a liegt die Bestehensquote je nach Risiko bei 31–44 %. Mit Vorteil auf 0 gesetzt sind es 38–49 %. Die Quote hängt also vom Risiko ab, nicht vom Algorithmus | – |

- Mehrfachtest: In c wurden 3 Symbole getestet. Die Chance, dass eines davon zufällig t ≥ 2 erreicht, liegt bei etwa 7 %. Die USDJPY-Kette ist deshalb nur ein Hinweis.
- Status: **verworfen**, kein Setup besteht alle Kriterien. Am nächsten dran ist die rollende Neu-Optimierung auf USDJPY. Sie wäre eine neue Hypothese, prüfbar nur auf Daten ab 2026-11-02.

### H-ID3 — IG v6: Session-Liquidität (Sweep), Volumen, Tagesspanne, Marken als Hindernis — Langzeit-Test über 8 Märkte (Nick 2026-11-10)
- Datum eingetragen: 2026-11-10, vor dem Bau von v6 und vor allen Läufen dieses Blocks.
- Idee: v6 = v5 mit Standardwerten plus vier einzeln schaltbare Funktionen (alle standardmäßig AUS, v6 ohne Schalter muss exakt v5 ergeben). Geprüft wird, ob eine davon aus dem bisher negativen v5-Standard einen belastbaren Vorteil macht.
- Die vier Funktionen und ihr Mechanismus (vorab festgelegt, keine Werte aus Daten):

  | Kürzel | Funktion | Feste Werte | Mechanismus |
  |---|---|---|---|
  | F1 | **Liquiditäts-Sweep** als Einstieg: Eine fertige 5-min-Kerze sticht über/unter eine Session-Marke und schließt wieder innerhalb → Einstieg in Gegenrichtung, Stop hinter dem Extrem der Kerze (+0,1 ATR, 0,5–4 ATR), Ziel 2R. Marken: Hoch/Tief des Vortags (Server-Tag), Asien 00:00–06:00 UTC, London 08:00–13:00 London, New York 09:30–16:00 NY, jeweils letzte **fertige** Session. Eine Marke gilt, bis eine Kerze jenseits schließt oder sie einmal gesweept wurde. | Varianten: `f1s` nur Sweep, `f1a` Sweep zusätzlich zu v5 | Hinter alten Hochs/Tiefs liegen Stop- und Ausbruchs-Orders. Werden sie ausgelöst und der Kurs hält sich nicht jenseits, sitzen Ausbruchs-Käufer fest und müssen glattstellen. Beleg in der Literatur schwach (Osler 2003/2005 zeigt eher Kaskaden nach dem Bruch). |
  | F2 | **Volumen-Filter**: relatives Tick-Volumen = Volumen der Kerze / Mittel derselben Uhrzeit der letzten 20 Tage. Ausbruch: die Ausbruchskerze. Rücksetzer/Sweep: die Signal-Kerze. | Schwelle 1,0 („mehr als üblich“), mind. 10 Vergleichstage | Ausbrüche mit Beteiligung spiegeln echten Orderfluss, Ausbrüche in dünnem Markt eher Rauschen. Vergleich mit derselben Uhrzeit nimmt das Tagesmuster heraus. |
  | F3 | **ADR-Filter**: Einstieg nur, wenn der Zielabstand (CRV × Stop) noch in die übliche Tagesspanne passt: Long: Tagestief + ADR − Kurs ≥ Zielabstand, Short spiegelbildlich. | ADR = Mittel der letzten 20 Server-Tage, Faktor 1,0 | Tagesspannen sind in ihrer Größe gut vorhersagbar (Volatilitäts-Cluster). Ein Ziel jenseits der üblichen Spanne wird seltener erreicht. |
  | F4 | **Marken als Hindernis**: Kein Einstieg, wenn zwischen Kurs und Ziel eine noch offene Session-Marke liegt (Long: Hoch-Marke, Short: Tief-Marke). | Faktor 1,0 × Zielabstand | An alten Hochs/Tiefs liegen Gewinnmitnahmen und Gegenorders, der Kurs stockt dort häufiger. |

- Daten: MetaQuotes-Demo, M5, Modell „1 Minute OHLC“, EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, USDCHF, XAUUSD, US500. Alle v5-Eingaben auf Standard (Session 09:30–16:00 New York für alle Märkte, kein Markt bekommt eigene Werte). Einlage 1.000.000 USD mit `InpAcct=100000`, damit das Risiko 500 USD je Trade bleibt und eine lange Verlustserie die Ordergröße nicht verfälscht. R = Netto / 500 aus der Trade-CSV.
  - **In-Sample** 2015-01-01 bis 2022-01-01 (je Markt ab verfügbarer Historie): Basis v5 und jede Funktion einzeln.
  - **Out-of-Sample** 2022-01-01 bis 2026-11-01: nur die Basis (als Vergleich) und **ein** Kandidat. Einschränkung: 2024-11 bis 2026-11 wurde auf EURUSD, XAUUSD und USDJPY schon mit optimierten v5-Werten angesehen. Die v6-Funktionen und die Standardwerte auf diesen Daten sind neu.
- Auswahl (nur In-Sample): Varianten `f1s`, `f1a`, `f2`, `f3`, `f4`. Dazu höchstens eine Kombination `combo` = alle aus `f1a`, `f2`, `f3`, `f4`, deren gepooltes R/Trade über der Basis liegt (nur wenn das mindestens zwei sind). Kandidat = höchster gepoolter In-Sample-t-Wert bei mindestens 300 Trades. Ist dessen In-Sample-Mittel ≤ 0, gilt H-ID3 schon als verworfen, der Out-of-Sample-Lauf ist dann nur beschreibend.
- Annahmeregeln (Out-of-Sample, alle acht Märkte gepoolt, alle müssen gelten):
  1. Mittel ≥ +0,10 R je Trade
  2. t ≥ 2, gerechnet je Trade und zusätzlich je Kalendertag (Summe aller Märkte, weil USD-Paare gleichzeitig laufen). Es zählt der kleinere Wert.
  3. mindestens 5 von 8 Märkten positiv (ein Markt mit weniger als 30 Trades zählt als nicht positiv)
  4. gepooltes Mittel über dem 97,5-%-Perzentil von 100 Münzwurf-Läufen (`InpDirMode=1`, `InpCoinSeed` 1–100, gleiche Einstellungen, gepoolt je Startwert)
  5. In-Sample-Mittel des Kandidaten > 0
- Vorab-Kontrolle: v6 mit Standardwerten muss auf EURUSD 2024-11 bis 2026-11 dieselbe Trade-Liste liefern wie v5 (446 Trades, −0,089 R). Sonst wird nicht getestet.
- Anzahl Varianten: In-Sample 6 feste + höchstens 1 Kombination, je 8 Märkte. Out-of-Sample 1 Kandidat. Münzwurf 100 Startwerte × 8 Märkte. Keine Optimierung von Zahlenwerten.
- Erwartung (ehrlich): eher Ablehnung. Die Basis ist auf allen bisher geprüften Märkten leicht negativ, Filter nehmen nur Trades weg, und der Sweep ist im Kern eine unbelegte Händler-Regel. Geschätzte Chance, dass alle fünf Regeln halten: unter 10 %. Wert des Tests: Er zeigt über 8 Märkte und bis zu 12 Jahre, ob Sessions, Volumen oder Tagesspanne überhaupt Information tragen.
- Ergebnis (2026-11-10): Paritaet OK (v5 und v6 mit Standard: je 446 Trades, −0,089 R, identische Trade-Datei). US500 fehlt (Tester haengt auf Tick-Warnungen 2017, nach 2 Versuchen als fehlend gemeldet). Kandidat nach Regel = f4 (InpLvlRoomOn=true), In-Sample-Mittel negativ.

  | Variante (In-Sample, 2015–2022, 7 Maerkte) | Trades | R/Trade | t | positive Maerkte |
  |---|---|---|---|---|
  | base (v5) | 10.631 | −0,069 | −6,62 | 0/7 |
  | f1s (Sweep allein) | 2.758 | −0,174 | −7,00 | 0/7 |
  | f1a (Sweep + v5) | 11.990 | −0,085 | −8,45 | 0/7 |
  | f2 (Volumen) | 7.733 | −0,068 | −5,70 | 0/7 |
  | f3 (ADR) | 4.889 | −0,100 | −6,38 | 1/7 |
  | f4 (Marken als Hindernis, Kandidat) | 7.218 | −0,069 | −5,52 | 1/7 |

  Kombination: keine (nur f2 lag ueber der Basis, weniger als zwei). Kontrollen: f1s/f1a andere Trade-Zahl als base; f2, f3, f4 weniger Trades als base; keine Variante über +0,30 R; erster Trade je Markt 2015 (kein Historienproblem).

  | Out-of-Sample 2022–2026 | Trades | R/Trade | t (Trade / Tag) | positive Maerkte |
  |---|---|---|---|---|
  | base, gepoolt | 7.381 | −0,054 | −4,42 / −2,91 | 1/7 (XAU +0,029) |
  | Kandidat f4, gepoolt | 5.086 | −0,063 | −4,26 / −3,00 | 1/7 (XAU +0,009) |

  Je Markt Kandidat (R/Trade, Trades): EURUSD −0,112 (746), GBPUSD −0,060 (727), USDJPY −0,003 (672), AUDUSD −0,108 (683), USDCAD −0,074 (835), USDCHF −0,080 (736), XAUUSD +0,009 (687), US500 fehlt.
  Basis USDJPY: −0,011 R (996), t −0,34. Kandidat USDJPY: −0,003 R (672), t −0,06.
  Muenzwurf (nur beschreibend, 7 Maerkte, weil US500 fehlt, Regel 4 nach Vorgabe nicht auswertbar): Perzentil 97,5 % = −0,030 R; Kandidat −0,063 R liegt besser als 25 von 100 Startwerten.

  Regeln: 1 Mittel ≥ +0,10: NEIN (−0,063). 2 t ≥ 2: NEIN (−4,26 / −3,00). 3 ≥ 5 von 8 positiv: NEIN (1 von 8). 4 über 97,5-%-Perzentil: NEIN (nicht auswertbar ohne US500; Kandidat liegt nicht darüber). 5 In-Sample-Mittel > 0: NEIN (−0,069).
- Status: **verworfen** (alle fünf Regeln verfehlt; Regeln 1, 2, 3, 5 klar, Regel 4 wegen fehlendem US500 nicht auswertbar, aber ohne Einfluss auf das Urteil)

### H-ID4 — USDJPY-Demo: rollende Neu-Optimierung von v5 (Vorwärtstest ab 2026-11-02)
- Datum eingetragen: 2026-11-10, VOR dem Lauf der Neu-Optimierung und VOR jedem Demo-Start.
- Hypothese: Die Rolling-Forward-Optimierung von H-ID2c (Raster 288 Kombinationen, 12 Monate In-Sample, dann vorwärts) hat auf USDJPY einen Vorteil, der mit Daten nach dem Optimierungsfenster weiterbesteht. Die Neu-Optimierung läuft auf dem Fenster 2025-11-01 bis 2026-11-01, der beste In-Sample-t-Wert (wfo_pick.py) wird als feste Eingabe in v5 gesetzt. v5 bleibt unverändert, Standardwerte für alle anderen Eingaben.
- Ehrlicher Hinweis: Das In-Sample-Fenster überlappt mit Daten, die schon in H-ID2 und H-ID3 gesehen wurden (USDJPY 2024-11 bis 2026-11). Ein Vorteil in diesem Fenster ist deshalb kein Beleg. Einziger unberührter Test ist das Vorwärtsfenster ab 2026-11-02.
- Vorwärtsfenster: 2026-11-02 bis 2027-05-01 (6 Monate). Bewertung nur auf diesen Trades, gleiche Regeln wie H-ID2c: R/Trade ≥ 0,10 und t ≥ 2 (Trade-CSV via eval_trades.py). Nächste Neu-Optimierung fällig: 2027-05-01.
- Nachtrag 2026-11-23, vor jeder Ansicht von Vorwärtsdaten (der Pick war bis dahin nicht berechnet, der Demo-Lauf nie gestartet):
  - Gegenfall: **verworfen**, wenn am 2027-05-01 R/Trade < 0,10 oder t < 2 (Trade-t aus eval_trades.py). Beides erfüllt = bestanden, nur für dieses eine Fenster.
  - Monatliche Zwischenstände sind nur beschreibend. Die Eingaben bleiben fest, auch bei schlechtem Zwischenstand.
  - Pflichtvergleich: Münzwurf-Perzentil (100 Startwerte, `InpDirMode=1`, gleiche Eingaben, gleiches Fenster). Es wird berichtet, ist aber kein zusätzliches Kriterium.
  - Pick: In-Sample 2025-11-01 bis 2026-11-01, Raster 288 (`GRID_WFO`), höchster In-Sample-t (`wfo_pick.py`), berechnet am 2026-11-23. Danach `deploy/mt5/IG_USDJPY_HID4.set`, Auswertung mit `deploy/mt5/hid4_forward.ps1`.
- Status: **offen**. Kein Live-Geld, nur MetaQuotes-Demo. Nichts wird gehandelt, bevor der Demo-Lauf vom Nutzer bestätigt ist.

### H22 — 20-%-Drawdown-Grenze: p95 des Bootstrap-MaxDD unter 20 % (Auftrag 2026-11-30)
- Datum eingetragen: 2026-11-30 (VOR dem Lauf), Vorab-Festlegung vollständig in `results/PREREG_h22_dd20_2026-11-30.md`. Anlass: P5 zeigt für `base1x` p95 des MaxDD bei ca. 30 % (Vollhorizont), Nicks Grenze ist 20 %.
- Hypothese: Positionsgröße oder Vol-Targeting senkt p95 unter 20 %, ohne mehr als 2 Pp CAGR und ohne Sharpe-Einbuße über 10 %.
- Kriterium: (a) p95 < 20 % bei L = 21 und 63 im Vollhorizont, (b) p95 < 20 % (10 Jahre) in beiden Hälften, (c) CAGR >= base1x − 2,0 Pp, (d) Sharpe >= 0,9 x base1x. Holdout ab 2023 zu. 7 neue Varianten, alle im Versuchs-Register.
- Ergebnis (2026-11-30, `scripts/check_h22_dd20.py`, `results/H22_dd20.csv`, `results/SUMMARY_h22_dd20.md`): keine Variante erfüllt (a)–(d). Nur `scale60` (konstant 60 % investiert) kommt im Vollhorizont an 20 % (p95 20,3 % bei L = 21 und 19,4 % bei L = 63), verfehlt (a) knapp und kostet 2,9 Pp CAGR (4,40 % statt 7,30 %). Vol-Targeting auf Korb-Ebene (`bvt6` p95 22,7 / 22,3 %, CAGR 5,31 %) und die bekannten Reihen (`ens3` 29,9 / 28,2 %, `vt15_cap10` 27,0 / 25,6 %) bleiben klar darüber.
- Status: NICHT BESTANDEN. Ehrliche Lesart: die Streuung (p95 ~30 %) kommt aus langen Folgen mittlerer Verluste, die Vol-Targeting kaum dämpft; nur Verkleinern der Position wirkt, etwa linear, und kostet Rendite im selben Maß. Entscheidung für Nick: Grenze als Perzentil-Aussage anders setzen (z. B. p95 < 25 % ⇒ Gewicht ca. 0,8) oder Rendite opfern.
- Nachtrag 2026-11-30 (Entscheidung Nick, nach dem Ergebnis): Grenze gelockert auf p95 des Bootstrap-MaxDD < 25 %. Gewählt wird die kleinste Kürzung, die das im Vollhorizont bei beiden Blocklängen erfüllt: Gewicht 0,7 (`scale70`, p95 23,4 % / 22,3 %, 10 Jahre 18,6 %, CAGR 5,13 %, historischer MaxDD −10,5 %). `scale80` (26,4 % / 25,1 %) reicht knapp nicht. Das ist eine Risiko-Wahl, keine Bestätigung eines Vorteils: konstante Skalierung ändert den Sharpe nicht, und die Wahl beruht auf denselben Daten (nicht auf dem Holdout). Cash-Rendite im Lauf 0; mit Zins auf den 30 % Cash läge die CAGR höher.

---

## Block 2026-11-30: fünf neue Signalquellen (H27–H31)

Umnummerierung (2026-11-30, nach dem Lauf, nur Namen): ursprünglich als H22–H26 vorab festgelegt (Commit 022e49c), wegen Nummernkonflikt mit parallelen Branches in H27–H31 umbenannt (H22→H27 … H26→H31). Inhalt, Regeln und Ergebnisse unverändert.

Eingetragen am 2026-11-30, **vor** dem Bau der Module und vor jedem Lauf. Auftrag: 3–5 gut begründete Hypothesen, die sich klar von den verworfenen unterscheiden (kein Trend-, Momentum-, Low-Vol-, Vol-Target-, Kalender-Fenster-, Kurz-Umkehr- oder Put-Write-Ansatz), Test nur bis 2022-12-31, Holdout bleibt zu.

Ehrlicher Hinweis zum Vorwissen: Ich kenne die Marktgeschichte (2000, 2008, 2020, 2022) und die Papers. Die Regeln unten stammen aus den Papers bzw. sind vorab fest übersetzt, nicht aus diesen Daten gewählt. Trotzdem ist kein Test auf Daten vor 2023 „unberührt“. Drei der Ideen standen 2026-10-12 auf der Liste „nicht ausgewählt, ungetestet“ (`research/strategie-kandidaten.json`): `vrp_equity_timing_btz`, `same_month_seasonality_industry`, `htv_industry_leads_market_combo`. Nicht wieder aufgenommen wird `term_spread_recession_filter`, weil der eigene Vorab-Check dort schon negativ war.

**Gemeinsame Regeln für H27–H31**
- Lauf: `scripts/run_all.py --ids <5 Module> --tag h27_h31` (Ausführung Eröffnung bzw. Folgeschluss bei French-Daten, Kosten 5 bp je Seite, Auswahlzeitraum bis 2022-12-31). Jeder Lauf geht ins Versuchs-Register (`results/trials_ledger.csv`). Zusatzprüfungen in `scripts/check_h27_h31.py` (Hälften, doppelte Kosten).
- Bewertet wird **nur die Basis** jeder Hypothese. Varianten (je höchstens 2, unten fest) werden berichtet und gezählt, aber nicht ausgewählt.
- **Bestanden** nur, wenn alle fünf gelten:
  1. Deflated Sharpe ≥ 0,95 (projektweite Versuchszahl aus dem Register)
  2. Alpha-t gegen die Benchmark (Newey-West, `alpha_t_nw`) ≥ 2,0
  3. Sharpe minus Sharpe des beta-gematchten Mix > 0 in **beiden** Hälften des Testzeitraums
  4. bei doppelten Kosten (`--cost-mult 2`) Alpha-t ≥ 1,65, und Sharpe mit der anderen Ausführungsart ≥ 80 % der Basis
  5. `p_random` ≤ 0,05, wo der Harness ihn berechnet (Timing-Strategien)
- Sonst **verworfen**. Zusätzlich berichtet (kein Kriterium): MaxDD, CAGR nach Steuer, Korrelation der Investitionsquote mit dem MA12-Trendfilter, damit ein reiner Drawdown-Schutz sichtbar wird.
- Erwartung gesamt: eher keine bestanden. Mit rund 130 projektweiten Versuchen braucht ein DSR von 0,95 über 30–70 Jahre etwa Sharpe 0,6–0,9 über dem Zufall. Geschätzte Chance, dass mindestens eine besteht: unter 15 %.

### H27 — Varianzrisikoprämie als Aktien-Timing (Bollerslev/Tauchen/Zhou 2009)
- Idee: Ist die implizite Varianz (VIX²) hoch gegenüber der zuletzt realisierten, ist die Risikoprämie hoch und die Aktienrendite der Folgemonate höher. Ist realisierte Varianz höher als implizite (laufender Crash), eher draußen bleiben.
- Mechanismus: Anleger zahlen für Absicherung gegen Varianz; die Differenz IV−RV misst die zeitvariable Risikoaversion (BTZ 2009, RFS 22(11): Quartals-R² 4–7 %, t 2,3–2,9, nur In-Sample 1990–2007). Das ist kein Trend- und kein Vol-Target-Signal: es vergleicht Erwartung mit Realität.
- Daten: SPY (Yahoo, ab 1993), ^VIX (ab 1990). Test 1996–2022 (ab 36 Monatsenden Vorlauf).
- Regel (Monatsende t): VRP_t = (VIX_t/100)² − 252·Mittel(r²) der letzten 21 SPY-Log-Tagesrenditen bis einschließlich t. Long SPY 100 %, wenn VRP_t > Median aller VRP-Monatsendwerte bis einschließlich t (mindestens 36), sonst Cash. Handel Eröffnung t+1.
- Varianten (fest): `pos` long, wenn VRP_t > 0 (keine geschätzte Schwelle); `half` 50 % statt Cash unter dem Median.
- Benchmark: SPY Buy&Hold, beta-gematchter Mix, Zufalls-Einstiege.
- Erwartung: Sharpe etwa SPY, Alpha-t unter 2. BTZ warnen selbst, dass die Wirkung an modellfreier IV und Hochfrequenz-RV hängt; der Tagesdaten-Proxy ist schwächer.

### H28 — Gleicher-Kalendermonat-Saisonalität der Branchen (Keloharju/Linnainmaa/Nyberg 2016, Heston/Sadka 2008)
- Idee: Branchen, die in einem Kalendermonat über 20 Jahre im Mittel stark waren, sind in diesem Monat wieder stark.
- Mechanismus: wiederkehrende Nachfrage- und Cashflow-Muster (Steuer-, Dividenden-, Bilanztermine, saisonales Geschäft) erzeugen saisonale erwartete Renditen. Keloharju et al.: in vielen Anlageklassen, aber 2003–2011 schwächer (Composite t 1,75). Querschnitt, kein Markt-Timing.
- Daten: Ken French 17 Branchen, täglich, value-weighted, ab 1926-07 (nicht handelbar, Forschungsfassung). Erstes Signal nach 20 Jahren Vorlauf (Mitte 1946), Test bis 2022.
- Regel (Monatsende t, Zielmonat m = Folgemonat): S_i = Mittel der Renditen von Branche i in den 20 vorigen Kalendermonaten m (k = 1..20 Jahre zurück, alle 20 müssen da sein). Long die 2 besten (je +0,5), Short die 2 schlechtesten (je −0,5). Handel Schluss t+1 (French-Daten haben keine Eröffnung). Leihgebühr Engine-Standard 0,5 % p. a.
- Varianten (fest): `long_only` Top 2 je 0,5 (Vergleich 1/N über 17); `n4` Top 4 / Bottom 4 je ±0,25.
- Benchmark: Null (Long-Short), Markt über Alpha-t; Long-only gegen 1/N (`sharpe_1n`).
- Erwartung: vor 1990 positiv, danach schwach; nach Kosten (fast 100 % Monatsumschlag) Alpha-t eher unter 2.

### H29 — Absorptionsquote: Anstieg der Branchen-Gleichläufigkeit als Fragilitätswarnung (Kritzman/Li/Page/Rigobon 2011)
- Idee: Erklären wenige Hauptkomponenten plötzlich viel mehr der Branchenvarianz, ist der Markt eng gekoppelt und anfällig; Aktien reduzieren. Fällt die Kopplung, aufstocken.
- Mechanismus: Bei hoher Kopplung breiten sich Schocks schneller und breiter aus (Kritzman et al., J. Portfolio Mgmt 37(4): vor den meisten großen Rückgängen stieg die Absorptionsquote). Strukturmaß aus der Kovarianz, kein Kurstrend.
- Daten: Ken French 30 Branchen täglich ab 1926-07 und Gesamtmarkt (Mkt−RF+RF). Test ab dem ersten vollen Signal (ca. 1929) bis 2022.
- Regel (täglich): Kovarianz der 30 Branchen über die letzten 500 Tage, exponentiell gewichtet (Halbwertszeit 250 Tage). AR = Anteil der Varianz in den 6 größten Eigenwerten (1/5 der Branchen). ΔAR = (Mittel AR der letzten 15 Tage − Mittel AR der letzten 252 Tage) / Std AR der letzten 252 Tage. Gewicht Markt: 1,0 bei ΔAR ≤ −1, 0,0 bei ΔAR ≥ +1, sonst 0,5. Zeilen nur bei Zustandswechsel. Handel Schluss t+1. (Paper: 50/50 Aktien/Anleihen als Mitte; hier Cash statt Anleihen, weil keine lange Anleihenreihe täglich vorliegt.)
- Varianten (fest): `binary` 1,0 außer bei ΔAR ≥ +1 (dann 0); `bands15` Schwellen ±1,5 statt ±1.
- Benchmark: konstanter Mix mit gleicher mittlerer Quote (beta-gematchter Mix), Zufalls-Einstiege, Markt.
- Erwartung: kleinerer Drawdown als der Markt, Alpha-t eher unter 2.

### H30 — Hohe mittlere Korrelation sagt höhere Marktrendite voraus (Pollet/Wilson 2010)
- Idee: Gegenthese zu H29 auf demselben Datensatz. Pollet/Wilson (JFE 97(3)) zeigen: die mittlere Korrelation der Aktien ist ein positiver Prädiktor der künftigen Marktrendite, weil sie das nicht beobachtbare aggregierte Risiko misst; die Varianz einzelner Titel nicht.
- Mechanismus: Steigt das systematische Risiko, steigt die geforderte Rendite. Hohe Korrelation = mehr Risiko = höhere Prämie (Level, nicht Veränderung wie in H29).
- Daten: Ken French 30 Branchen täglich und Gesamtmarkt ab 1926-07 (Proxy: Branchen statt Einzelaktien, im Paper größte 500 Aktien). Test ab 120 Monatsenden Vorlauf (ca. 1937) bis 2022.
- Regel (Monatsende t): ρ̄_t = Mittel aller paarweisen Korrelationen der 30 Branchen-Tagesrenditen der letzten 63 Handelstage. Long Markt 100 %, wenn ρ̄_t > Median aller ρ̄-Monatsendwerte bis t (mindestens 120), sonst Cash. Handel Schluss t+1.
- Varianten (fest): `half` 50 % statt Cash; `w21` Fenster 21 Tage (Paper-nah: innerhalb des Monats).
- Benchmark: wie H29.
- Erwartung: Alpha-t unter 2; mit Branchen statt Aktien ist das Signal verwässert. Bestehen H29 **und** H30, ist das ein Warnsignal für Überanpassung, keine Bestätigung.

### H31 — Branchen führen den Markt: Kombinationsprognose (Hong/Torous/Valkanov 2007, Rapach/Strauss/Zhou 2010)
- Idee: Einige Branchen nehmen Nachrichten über die Wirtschaft früher auf; ihre Vormonatsrendite sagt die Marktrendite voraus. Viele schwache Einzelprognosen werden gemittelt (Kombination statt Auswahl, gegen Data-Snooping).
- Mechanismus: langsame Informationsdiffusion zwischen Märkten mit begrenzter Aufmerksamkeit (HTV, JFE 83(2)); Mittelwert-Kombination ist out-of-sample robuster als jede Einzelregression (RSZ 2010, RFS 23(2)). Kritik: Tse 2015 findet nur 1–7 von 48 Branchen signifikant.
- Daten: Ken French 30 Branchen täglich (zu Monatsrenditen verkettet), Markt, RF, ab 1926-07. Erstes Signal nach 240 Monaten (ca. 1946), Test bis 2022.
- Regel (Monatsende t): je Branche j OLS über alle bisherigen Monate s (s+1 ≤ t): Markt-Überrendite(s+1) = a_j + b_j · Branchen-Überrendite_j(s). Prognose f_j = a_j + b_j · Überrendite_j(t). F = Mittel über alle 30 f_j. Gewicht w = F / (3 · σ²), σ² = Varianz der monatlichen Markt-Überrendite der letzten 60 Monate, begrenzt auf [0, 1] (Rapach-Standard γ = 3, ohne Hebel). Handel Schluss t+1.
- Varianten (fest): `sign` 100 % wenn F > 0, sonst Cash; `above_hm` 100 % wenn F > historischer Mittelwert der Markt-Überrendite (gleiche Stichprobe), sonst Cash (prüft, ob die Branchen über den Durchschnitt hinaus informieren).
- Benchmark: beta-gematchter Mix, Markt, Zufalls-Einstiege (Varianten).
- Erwartung: Gewicht fast immer nahe 1 (Prämie positiv), deshalb Basis ≈ Markt; `above_hm` zeigt die eigentliche Information. Alpha-t eher unter 2.

### Ergebnis H27–H31 (2026-11-30, Auswahlzeitraum bis 2022-12-31, Holdout nicht geöffnet)
Läufe: `results/SUMMARY_h27_h31.md` (Kosten ×1, 60 Zufalls-Einstiege), `results/SUMMARY_h27_h31_cost2.md` (Kosten ×2), Hälften und MA12-Korrelation `results/H27_H31_checks.csv` (`scripts/check_h27_h31.py`). Versuchs-Register jetzt 128 Einträge (+15). Kausalitätstest alle 15 Läufe bestanden. French-Panels haben keine Eröffnung, deshalb ist dort `sharpe_other_exec` = Basis.

| Basis | ab | CAGR | Sharpe | Markt-Sharpe | MaxDD (Markt) | DSR | Alpha-t | Alpha-t Kosten ×2 | Hälften Δ vs Mix | p_random | Urteil |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H27 vrp_timing_btz | 1996 | 6,0 % | 0,33 | 0,43 | −39 % (−55 %) | 0,20 | 0,08 | −0,06 | −0,06 / −0,16 | 0,45 | **verworfen** (1, 2, 3, 4, 5) |
| H28 industry_seasonality_klm (L/S) | 1946 | 6,2 % | 0,24 | 0,50 | −84 % (−55 %) | 0,01 | 1,95 | 0,73 | +0,07 / +0,57* | – | **verworfen** (1, 2, 4) |
| H29 absorption_ratio_kritzman | 1929 | 6,4 % | 0,34 | 0,42 | −71 % (−84 %) | 0,05 | 0,36 | 0,27 | −0,08 / −0,06 | 0,75 | **verworfen** (1, 2, 3, 4, 5) |
| H30 avg_correlation_pollet_wilson | 1936 | 8,5 % | 0,45 | 0,50 | −50 % (−55 %) | 0,29 | 0,52 | 0,41 | −0,07 / −0,05 | 0,12 | **verworfen** (1, 2, 3, 4, 5) |
| H31 industry_lead_combo_htv (mv) | 1946 | 10,1 % | 0,57 | 0,51 | −35 % (−55 %) | 0,72 | 2,12 | 1,97 | +0,17 / −0,02 | 0,00 | **verworfen** (1, 3) |

*H28 zweite Hälfte: Beta negativ, der beta-gematchte Mix hat dann negativen Sharpe; maßgeblich ist dort Alpha-t der Hälfte (0,53).

Varianten (nur berichtet, nicht ausgewählt): H31 `sign` 0,55 / `above_hm` 0,54; H28 `long_only` 0,55 (1/N 0,53) / `n4` 0,31; H30 `half` 0,50 / `w21` 0,36; H27 `pos` 0,43 / `half` 0,41; H29 `binary` 0,34 / `bands15` 0,27. PBO über die 15 Läufe (Fenster ab 2004): 0,79.

Lesart:
- **H31** kommt am nächsten: Alpha-t 2,1, Zufalls-Einstiege geschlagen (p < 1/60), MaxDD −35 % statt −55 %. Der Vorteil liegt aber ganz in 1946–1984 (Alpha-t 2,55); 1984–2022 Alpha-t 0,73 und Sharpe knapp unter dem Mix. DSR 0,72 < 0,95. Nach Steuer 8,7 % gegen 10,5 % Markt. Wirkt wie ein weiterer Drawdown-Schutz (Korrelation der Quote mit MA12: 0,38), nicht wie ein heutiger Renditevorteil. Passt zu Tse 2015.
- **H28** zeigt die Saisonalität vor 1985 (Alpha-t 2,7), danach nicht mehr; als Long-Short mit 84 % MaxDD und fast 100 % Monatsumschlag unbrauchbar. Long-only ≈ 1/N.
- **H29 und H30** (gegensätzliche Korrelations-Thesen): beide verlieren gegen den Mix gleicher Quote. Branchen-Korrelation trägt hier keine verwertbare Information.
- **H27**: unter SPY in beiden Hälften; der Tagesdaten-Proxy der VRP liefert kein Timing.
- Status: H27–H31 **verworfen**. Holdout bleibt zu (keiner hat das Auswahl-Tor bestanden).

## Anti-Algorithmus-Batterie H-AA1–H-AA7 (2026-11-30, VOR jedem Lauf eingetragen)
Volle Vorab-Festlegung mit Regeln, Kriterien K1–K5, Kosten, Konkurrenten und Erwartungen: `results/PREREG_aa_anti_algo_2026-11-30.md`. Eigene IDs (AA statt H), weil ein paralleler Thread H22–H26 belegt. Holdout ab 2023 bleibt zu. 15 neue Varianten, Deflated Sharpe mit 164 Versuchen.

Gemeinsames Kriterium (Hauptvariante, alle fünf): K1 Alpha-t (Newey-West) ≥ 2,0 nach Kosten; K2 p_random ≤ 0,05 (200 Zufalls-Timings); K3 Alpha > 0 in ≥ 2 von 3 Teilzeiträumen; K4 Deflated Sharpe ≥ 0,95; K5 nach Steuer besser als Buy&Hold (Überlagerungen) bzw. Nach-Steuer-Rendite über Cash > 0 (Ereignisregeln). Alle = bestanden; K1+K2 = Hinweis; sonst widerlegt.

### H-AA1 — Front-Running des Monatsend-Rebalancings von Pensions-/Mischfonds
- Datum eingetragen: 2026-11-30 (VOR dem Test). Signal G = Monatsrendite SPY − VUSTX bis 5 Handelstage vor Monatsende; letzte 5 Tage SPY −1 bei G > 0, +1 bei G ≤ 0 (H-AA1-LS, Haupt); H-AA1-LC: Cash statt short. Mechanismus: Harvey/Mazzoleni/Melone 2025. Erwartung ca. 10 %.
- Ergebnis (2026-11-30, `results/AA_battery.csv`, 1993–2022, nach Kosten): LS CAGR 3,4 %, Sharpe 0,18 gegen 0,46 SPY, Alpha-t 0,79 (K1 verfehlt), p_random 0,00 (Marktzeit nur 24 %), DSR 0,00. LC Alpha-t −0,46. Rohbefund (nicht registriert): SPY-Fenster nach G > 0 −0,00 %, nach G ≤ 0 +0,91 %; Short-Seite verdient nichts → H-AA8.
- Status: **widerlegt** (K1 verfehlt, Hauptvariante nach Vorab-Kriterium; Deflated Sharpe bei 164 Versuchen ≈ 0)

### H-AA2 — Woche nach dem monatlichen Optionsverfall (Gamma-Entpinnung)
- Datum eingetragen: 2026-11-30 (VOR dem Test). SPY long, 5 Handelstage nach dem dritten Freitag Cash (H-AA2-M, Haupt); H-AA2-Q nur Quartalsverfall. Erwartung ca. 5 %.
- Ergebnis: M CAGR 5,3 % gegen 9,4 % SPY, Alpha-t −1,70; Q Alpha-t −0,39. Kein Effekt der Woche nach dem Verfall.
- Status: **widerlegt** (K1 verfehlt, Hauptvariante nach Vorab-Kriterium; Deflated Sharpe bei 164 Versuchen ≈ 0)

### H-AA3 — CTA-Crowding-Umkehr
- Datum eingetragen: 2026-11-30 (VOR dem Test). CTA-Proxy = Mittel der Vorzeichen der 21/63/126/252-Tage-Renditen; fällt er um ≥ 0,5, 10 Tage long (H-AA3-L, Haupt, 17 Korb-Märkte, je 1/17); H-AA3-LS zusätzlich short nach Anstieg ≥ 0,5. Erwartung ca. 10 %.
- Ergebnis: L (17 Märkte) CAGR 3,5 %, Alpha-t −0,70, p_random 0,83; LS CAGR −4,6 %, Alpha-t −7,6 (Short nach Kaufauslöser verliert: Trend setzt sich fort).
- Status: **widerlegt** (K1 verfehlt, Hauptvariante nach Vorab-Kriterium; Deflated Sharpe bei 164 Versuchen ≈ 0)

### H-AA4 — Stop-Hunt-Fade (falscher Bruch des 20-Tage-Tiefs)
- Datum eingetragen: 2026-11-30 (VOR dem Test). Low unter 20-Tage-Tief, Schluss wieder darüber → 5 Tage long (H-AA4-L, Haupt, 25 ETFs, je 1/25); H-AA4-LS zusätzlich Spiegelbild short. Erwartung ca. 15 %.
- Ergebnis: L CAGR 2,9 %, Alpha-t −1,13, p_random 0,015 (Marktzeit 13 %); brutto +0,18 % je 5-Tage-Fenster über unbedingt (t 3,6), 10 bp je Seite fressen es (Break-even ca. 9 bp). LS Alpha-t −2,36.
- Status: **widerlegt** (K1 verfehlt, Hauptvariante nach Vorab-Kriterium; Deflated Sharpe bei 164 Versuchen ≈ 0)

### H-AA5 — Front-Running der Volatilitäts-Ziel-Fonds
- Datum eingetragen: 2026-11-30 (VOR dem Test). E = min(1,5; 10 %/σ21), F = ΔE; bei |F| ≥ 0,10 zwei Tage SPY in Richtung F (H-AA5-LS, Haupt); H-AA5-LC: zwei Tage Cash nach F ≤ −0,10. Erwartung ca. 10 %.
- Ergebnis: LS CAGR −1,3 %, Alpha-t −3,18, p_random 0,80; LC Alpha-t −2,17. Vol-Target-Flüsse lassen sich so nicht traden.
- Status: **widerlegt** (K1 verfehlt, Hauptvariante nach Vorab-Kriterium; Deflated Sharpe bei 164 Versuchen ≈ 0)

### H-AA6 — Nacht-Halter (Aktien verdienen nachts)
- Datum eingetragen: 2026-11-30 (VOR dem Test). SPY Schlussauktion kaufen, Eröffnung verkaufen (H-AA6-N, Haupt, Kriterium bei 2 bp je Seite, berichtet 1/5/10 bp); H-AA6-D Gegenprobe tagsüber; H-AA6-M über SPY/QQQ/DIA/IWM. Erwartung ca. 15 %.
- Ergebnis: N bei 2 bp CAGR −0,8 %, Alpha-t −3,4; brutto (0 bp) CAGR 9,7 %, Sharpe 0,72, Alpha-t 3,1, bei 1 bp 4,4 % / Alpha-t −0,1, bei 5 bp −14,7 %. Tagsüber halten (D) −0,2 % brutto. M (SPY/QQQ/DIA/IWM) CAGR 1,4 %. `results/AA6_kosten_sensitivitaet.csv`.
- Status: **widerlegt** (K1 verfehlt, Hauptvariante nach Vorab-Kriterium; Deflated Sharpe bei 164 Versuchen ≈ 0)

### H-AA7 — Mondphasen (Kuriosum, Negativ-Kontrolle)
- Datum eingetragen: 2026-11-30 (VOR dem Test). SPY long ±7 Kalendertage um Neumond (Meeus), sonst Cash (H-AA7-S, Haupt); H-AA7-M auf 17 Korb-Märkten. Erwartung unter 5 %.
- Ergebnis: S CAGR 5,4 %, Alpha-t 0,09 (Negativ-Kontrolle bestanden: kein Mondeffekt); M Alpha-t 0,78, p_random 0,025, K3/K4/K5 verfehlt.
- Status: **widerlegt** (K1 verfehlt, Hauptvariante nach Vorab-Kriterium; Deflated Sharpe bei 164 Versuchen ≈ 0)

### H-AA8 — Pensions-Rebalancing nur Kauf-Seite (nachgereicht nach H-AA1, Test nur auf frischen Daten)
- Datum eingetragen: 2026-11-30, NACH dem H-AA1-Lauf, VOR jeder Rechnung auf den Testdaten. Herkunft und volle Regeln: `results/PREREG_aa_anti_algo_2026-11-30.md`, Abschnitt H-AA8.
- Regel: G ≤ 0 (Aktien im Monat schwächer als Anleihen) → letzte 5 Handelstage long, sonst Cash.
- Entscheidender Test A: 1986-06 bis 1993-02 mit VFINX/VUSTX (von keinem AA-Lauf berührt). A1 Spread G≤0 minus G>0 > 0 mit Welch einseitig p ≤ 0,10; A2 Überrendite über Cash nach 10 bp > 0. Beides = auf Vorperiode bestätigt (Holdout 2023+ nur mit Nicks Freigabe), sonst widerlegt. 1993–2022 nur beschreibend.
- Ergebnis Test A (2026-12-01, `scripts/check_haa8_vorperiode.py`, `results/H-AA8_vorperiode.csv`, VFINX/VUSTX 1986-06 bis 1993-02, close_next, 10 bp): A1 n = 31 Fenster nach G ≤ 0, Mittel +1,49 %, n = 49 nach G > 0, Mittel +0,65 %, Spread +0,84 Pp, Welch t 1,49, p einseitig 0,072 (≤ 0,10 erfüllt, knapp); A2 CAGR Regel 11,8 % gegen Cash 5,9 % und Buy&Hold VFINX 11,1 % bei 9 % Marktzeit, Sharpe 1,02 gegen 0,36, MaxDD −6,5 % (erfüllt). Beschreibend 1993–2022 SPY: CAGR 4,9 %, Sharpe 0,40 (SPY 0,46), Alpha-t 1,41, p_random 0,005. Einordnung: Der Spread der Vorperiode (+0,84 Pp) entspricht dem der Entdeckungsperiode (+0,8 bis +1,0 Pp), aber wenige Fenster, A2 ist ein schwaches Kriterium (Cash plus irgendein Gewinn), und K1 (Alpha-t ≥ 2) wird auf 1993–2022 nicht erreicht. 
- Ergebnis Test B (Holdout, 2026-12-02, einmalig geöffnet nach Freigabe von Evelin, Vorab-Festlegung in `results/PREREG_aa_anti_algo_2026-11-30.md`, `scripts/check_haa8_holdout.py`, `results/H-AA8_holdout.csv`, Eintrag #2 in `results/holdout_log.json`): SPY/VUSTX 2023-01 bis 2026-11, `open`, 10 bp. B1 46 Fenster, nach G ≤ 0 (n = 14) Mittel +0,77 %, nach G > 0 (n = 32) +0,21 %, Spread +0,56 Pp, Welch t 0,94, p einseitig 0,18 (Grenze 0,10 verfehlt). B2 CAGR Regel 6,8 % gegen Cash 4,7 % (Buy&Hold SPY 19,7 %), Sharpe 0,53, MaxDD −4,3 %, Marktzeit 7,6 %, Alpha-t 0,66 (erfüllt). Die Richtung stimmt in allen drei Zeiträumen (+0,8 bis +1,0 / +0,84 / +0,56 Pp), die Streuung ist aber so groß, dass der Effekt im Holdout nicht signifikant wird (nur 14 Kauf-Fenster).
- Status: **im Holdout nicht bestätigt** (B1 verfehlt). Kein Beleg für einen Vorteil; Regel nicht anpassen, nicht erneut auf dem Holdout testen. Als Beobachtung gleiche Richtung wie in Entdeckungs- und Vorperiode, Teststärke gering.

## Block H-MA (2026-11-30, VOR jedem Lauf eingetragen): Makro-Regime-Allokation mit genetischer Optimierung
Auftrag von Evelin: langfristige Mehrsymbol-Strategie, die wie Apex Capital auch andere Daten als Kurse nutzt, alle Faktoren per genetischer Optimierung anpassen, alles testen. Saubere Version: deterministischer Code, keine LLM-Zahlen.

### H-MA1 — Bringen freie Makrodaten etwas über den reinen Trendfilter hinaus?
- Datum eingetragen: 2026-11-30, 22:20 MEZ (VOR dem Lauf; Code für Strategie und GA wird erst danach geschrieben)
- Idee: Monatliche Allokation über 8 ETFs (SPY, QQQ, EFA, EEM, DBC = Risiko; IEF, TLT, GLD = Schutz; sonst Cash). Ein Risiko-Score aus 7 Merkmalen entscheidet Risiko-an / Mischzone / Schutz: Zinskurve (^TNX − ^IRX), VIX-Laufzeitstruktur (^VIX3M/^VIX), VIX-Niveau, Kreditspanne (LQD/IEF gegen 6-Monats-Schnitt), Dollar (DX-Y.NYB, steigend = schlecht), Kupfer/Gold (HG=F/GC=F), Aktientrend (SPY gegen SMA L). Im Risiko-Modus: Top-k Risiko-ETFs nach Momentum, optional nur über eigenem SMA. Im Schutz-Modus: Schutz-ETFs über eigenem SMA, optional Anleihen raus bei steigenden Zinsen; nichts im Aufwärtstrend = Cash (NO TRADE).
- Mechanismus: Makro-Stress (inverse Kurve, VIX-Backwardation, weitende Kreditspannen, starker Dollar, fallendes Kupfer/Gold) läuft Aktien-Drawdowns oft voraus oder begleitet sie; ein reiner Preis-Trendfilter reagiert erst nach Kursverlusten. Gegenargument: Makro-Timing ist in der Literatur schwach und instabil (Goyal & Welch 2008).
- Daten: Yahoo (angepasst), Signale 2003-2022, gehandelt 2007-01 bis 2022-12 (Entwicklungszeit). Holdout ab 2023-01-01 bleibt zu (siehe H-MA3). FRED/CFTC aus der Cloud gesperrt, daher Yahoo-Ersatzreihen.
- Kosten: 5 bp je Seite, Handel zur Eröffnung des nächsten Tages (Engine), Cash mit Fama-French-RF verzinst; Abgeltungsteuer im Endvergleich.
- Verfahren: genetischer Algorithmus (Population 40, 15 Generationen, fester Seed) NUR im Trainingsfenster; Walk-forward verankert, 4 Testfenster à 2 Jahre (2015-16, 17-18, 19-20, 21-22). Dasselbe Verfahren für drei Modelle: A = Makro + Trend (alle 7 Gewichte frei), B = nur Trend (Makrogewichte fest 0), C = nur Makro (Trendgewicht fest 0).
- Konkurrenten: B (nur Trend), fester Trendfilter ohne Optimierung (L=10, θ=0, alle Risiko-ETFs mit Einzelfilter), SPY Buy&Hold, 60/40 SPY/IEF, gleichgewichtete 8 ETFs, 200 Zufallsportfolios mit gleicher Investitionsquote (random_exposure_matched).
- Kriterium H-MA1 bestanden, wenn: OOS-Sharpe(A) > OOS-Sharpe(B) UND Bootstrap-p (A minus B) < 0,05. Sonst: „Makrodaten bringen nichts Belegbares über den Trend hinaus."

### H-MA2 — Hilft die genetische Optimierung gegenüber festen Parametern?
- Kriterium bestanden, wenn: OOS-Sharpe(A) > Sharpe des festen Trendfilters UND mittlerer Test-Rang der GA-Wahl in der Endpopulation > 0,5 in mindestens 3 von 4 Fenstern. Sonst: „GA passt nur Rauschen an."

### H-MA3 — Belegter Vorteil (Erfolgsfall 1) oder sicheres Portfolio (Erfolgsfall 2)?
- Erfolgsfall 1 (Edge): Deflated Sharpe ≥ 0,95 auf der zusammengesetzten OOS-Reihe von A, mit n_trials = alle verschieden bewerteten Genome aller GA-Läufe (ehrlich, wird groß) und Streuung aus diesen Genomen; PBO (CSCV, 16 Blöcke) über eine Stichprobe von 50 Genomen der Entwicklungszeit < 0,3; OOS-Sharpe nach Steuer > SPY Buy&Hold nach Steuer.
- Erfolgsfall 2 (sicher): OOS-MaxDD höchstens 60 % des SPY-MaxDD, Sharpe nicht mehr als 0,1 unter SPY, Bootstrap-p95-MaxDD (10 Jahre) < 25 %.
- Holdout ab 2023 wird NUR geöffnet, wenn Erfolgsfall 1 oder 2 erfüllt ist, und dann einmal, mit Eintrag in results/holdout_log.json.
- Abbruchkriterium: keiner der beiden Fälle erfüllt → kein MT5-Export, Ergebnis „widerlegt" eintragen.
- Anzahl Varianten: 3 Modelle × 4 Folds × GA-Genome (genaue Zahl wird nach dem Lauf eingetragen) + 1 fester Trendfilter.

### H-MA4 — Seed-Stabilität des GA-Verfahrens (beschreibend, eingetragen 2026-11-30 22:45 MEZ nach dem ersten Lauf, VOR den Wiederholungen)
- Anlass: Erster Lauf (Seed 20261130) ergab A nach Steuer Sharpe 0,49 vs. B 0,16. Frage: Ist das Verfahren stabil oder hängt es am Zufall des GA?
- Vorgehen: Exakt dasselbe Skript mit 4 weiteren Seeds (Offset 1..4). Keine Auswahl unter Seeds; berichtet werden Median und Spannweite aller 5 Läufe.
- Kriterium: Liegt der Median-Sharpe von A nach Steuer über alle 5 Seeds unter dem von SPY, oder streut A über die Seeds um mehr als 0,3 Sharpe, gilt das Ergebnis des ersten Laufs als Zufallstreffer des GA.
- Zählt als 5 × 13 GA-Läufe für die Versuchszahl.

- **Ergebnis H-MA1–4 (2026-11-30, nach dem Lauf ergänzt):** Details `results/SUMMARY_h-ma_macro_regime.md`.
  H-MA1 widerlegt (A−B p = 0,11, in 2 von 5 Seeds B besser). H-MA2 nur im ersten Seed bestanden, 2 von 5 Seeds. H-MA3 Edge widerlegt
  (DSR 0,36–0,66, p_random bis 0,70), H-MA3 sicher widerlegt (MaxDD −23 % > −20 %, Bootstrap-p95 32–40 %). H-MA4: Median-Sharpe A 0,49 ≈ SPY 0,48.
  Versuche: 5 Seeds × ~7 860 Genome = ~39 300 bewertete Genome; Ledger enthält 61 Zeilen (GA-Sieger je Fold/Modell/Seed + fester Trendfilter).
  Holdout NICHT geöffnet. Status: **widerlegt**.

## Block H-MS (2026-11-30, VOR jeder Rechnung eingetragen): langfristige Multi-Symbol-Strategie, genetisch optimiert

Auftrag Evelin/Nick 2026-11-30: langfristige MT5-Strategie über viele Symbole (Indizes, FX, Rohstoffe, Metalle, Anleihen), dazu eine Variante, die auch außerhalb von MT5 läuft (ETF-Depot/Alpaca wie Apex-Capital). Alle Parameter per genetischer Optimierung, aber nur im Trainingsfenster. Vorab-Datei mit allen Details: `results/PREREG_hms_2026-11-30.md`. Holdout ab 2023-01-01 bleibt zu (Daten werden beim Laden hart auf 2022-12-31 gekürzt).

### H-MS1 — Trend-Mix (Zeitreihen- + Querschnitts-Momentum, Vol-Target, Risikoparität je Klasse) als MT5-CFD-Korb, long/short
- Datum eingetragen: 2026-11-30, vor dem ersten Lauf.
- Idee: Je Symbol Zeitreihen-Momentum aus zwei Rückblicken, gemischt mit Querschnitts-Rang innerhalb der Anlageklasse; Größe = Risikobudget / eigene Volatilität; Klassen bekommen gleiches Risiko; Portfolio auf Ziel-Volatilität skaliert, Hebel gedeckelt.
- Mechanismus: Trend-Prämie über Anlageklassen (Moskowitz/Ooi/Pedersen 2012, Hurst/Ooi/Pedersen 2017); Diversifikation über unkorrelierte Klassen ist das eigentliche Argument, nicht der einzelne Trend.
- Daten: Yahoo, 27 Symbole (10 Indizes, 7 FX-Paare, 2 Anleihen-ETFs, 7 Rohstoff-ETFs), Einstieg je Symbol nach 1 Jahr Historie; Entwicklungsfenster 2000-01-01 bis 2022-12-31.
- Kosten: Spread je Seite Indizes 3 bp, FX 2 bp, Anleihen 3 bp, Rohstoffe 5 bp; CFD-Finanzierungsaufschlag 2 % p. a. auf den Bruttonominalwert; Aktienindizes + 2 % p. a. Dividende für Long, − 2 % für Short; Konto ohne Zins (MT5 zahlt keinen); Entscheidung zum Schluss t, Ausführung Schluss t+1.
- Optimierung: genetischer Algorithmus (fester Seed, Population 40, 25 Generationen, Fitness = Trainings-Sharpe geglättet über 2 Nachbarn → Plateau statt Spitze). Walk-forward verankert: Training 2000–2010 → Test 2011–2014, 2000–2014 → 2015–2018, 2000–2018 → 2019–2022. Endparameter für den EA: gleicher GA auf 2000–2022.
- Pflichtvergleich: Lehrbuch-Default ohne Optimierung (12 Monate, 10 % Ziel-Vol, monatlich), Zufallsvorzeichen (200 Seeds), Long-only-Risikoparität mit gleicher Ziel-Vol, S&P 500 Buy&Hold.
- Bestanden nur, wenn ALLE gelten (auf den verketteten Testfenstern 2011–2022): K1 Sharpe ≥ 0,30; K2 Sharpe über dem 95-%-Perzentil der Zufallsvorzeichen; K3 DSR ≥ 0,95 (Versuchszahl = alle GA-Auswertungen + 144 frühere Versuche); K4 PBO ≤ 0,30 (CSCV, 16 Scheiben, 100 GA-Individuen); K5 Bootstrap-p95-MaxDD (10 Jahre) < 25 %. Schlägt der GA den Lehrbuch-Default im Test nicht, gilt der Default (einfacher gewinnt) und wird mit denselben Kriterien bewertet.
- Abbruch: Fällt K1, K2 oder K3, ist H-MS1 verworfen; der EA bleibt Forschungswerkzeug für das Demokonto, keine Freigabe.
- Nachtrag 2026-11-30, nach dem H-MS1-Lauf, VOR dem folgenden Lauf: rein beschreibende Kostenempfindlichkeit (CFD-Aufschlag 0 / 0,5 / 1 / 2 % p. a.) und EA-Universum (21 Symbole ohne IEF, TLT, DBA, DBB, DBC) für Default und GA-Endparameter, Skript `scripts/check_hms_sensitivity.py`. Keine Auswahl, kein neuer Kandidat, ändert das Urteil nicht.
- Ergebnis (2026-11-30, `results/HMS_ms1_result.json`, Log `results/HMS_run.log`): GA schlägt den Default im Test nicht (Sharpe 0,07 vs 0,23), daher wird der Default bewertet. Testfenster 2011–2022: CAGR 1,8 %, Vol 9,3 %, Sharpe 0,23, MaxDD −29 %. K1 nein (0,23 < 0,30), K2 ja (Zufall p95 −0,33), K3 nein (DSR 0,25 bei 4 196 Versuchen), K4 nein (PBO 0,57), K5 nein (Bootstrap-p95-MaxDD 43 %). Vergleich: 60/40 Sharpe 0,78, S&P 500 0,68. Korrektur: Universum hat 26 Symbole, nicht 27. Beschreibend (`results/HMS_ms1_sensitivity.csv`): ohne CFD-Aufschlag Default-Sharpe 0,63 (2011–2022), mit 2 % nur 0,23; im EA-Universum (21 Symbole) mit 2 % ≈ 0. Hauptbremse ist die CFD-Finanzierung.
- Status: **verworfen**. EA `deploy/mt5/TrendMix_MS.mq5` nur als Demo-Forschungswerkzeug, keine Freigabe.

### H-MS2 — derselbe Trend-Mix als ETF-Depot, nur long, ohne Hebel (läuft auch außerhalb von MT5)
- Datum eingetragen: 2026-11-30, vor dem ersten Lauf.
- Unterschied zu H-MS1: keine Shorts (negatives Signal = Cash), Brutto ≤ 1, Cash zum US-Geldmarktzins, 5 bp je Seite, 0,3 % p. a. Fondskosten, Dividenden über angepasste Kurse (Indizes nur als Preisindex + 2 % p. a.).
- Pflichtvergleich: 60/40 (S&P 500 / IEF) monatlich, gleichgewichteter Buy&Hold-Korb, Zufallsvorzeichen (long/cash) 200 Seeds, `base1x`-Logik (MA12) auf demselben Korb.
- Bestanden nur, wenn alle gelten (Testfenster 2011–2022): K1 Sharpe ≥ 60/40-Sharpe; K2 über 95-%-Perzentil Zufall; K3 DSR ≥ 0,95; K4 PBO ≤ 0,30; K5 Bootstrap-p95-MaxDD < 25 %. Zusätzlich berichtet: Rendite nach Abgeltungsteuer (26,375 %, Verlustvortrag).
- Ergebnis (2026-12-01, `results/HMS_ms2_result.json`, Log `results/HMS_ms2_run.log`): GA schlägt den Default im Test nicht (Sharpe 0,55 vs 0,57), daher wird der Default bewertet. Testfenster 2011–2022: CAGR 4,2 %, Vol 6,6 %, Sharpe 0,57, MaxDD −11,5 %; nach Abgeltungsteuer CAGR 3,1 % (60/40: 5,7 %). K1 nein (0,57 < 60/40 0,78), K2 ja (Zufall p95 0,49), K3 nein (DSR 0,68 bei 1 969 Versuchen), K4 nein (PBO 0,48), K5 ja (Bootstrap-p95-MaxDD 20,8 %). Gleichgewichteter Buy&Hold-Korb Sharpe 0,33, MA12-Korb 0,30: der Trend-Mix schlägt beide, aber nicht 60/40 und nicht den S&P 500 (Sharpe 0,68, CAGR 11,6 %).
- Status: **verworfen** (K1, K3, K4 verfehlt). Als „Geld sicher halten“ taugt er (kleiner Verlust, aber Rendite unter 60/40); Renditevorteil nicht belegt.


### P6 — Prop-Tauglichkeit der Intraday-EAs: FTMO 2-Step und Topstep 50K (Monte-Carlo, beschreibend)
- Datum eingetragen: 2026-11-30, VOR jeder Rechnung. Kein Strategietest, keine neue Variante, keine Auswahl. Werkzeug: `qlab/prop.py`, Lauf `scripts/check_p6_prop_mc.py`.
- Frage: Wie oft besteht ein EA mit dem Profil von IG v5/v6 (CRV 2, höchstens 3 Trades am Tag, Schluss nach 2 Verlusten) eine FTMO-2-Step-Challenge bzw. eine Topstep-50K-Combine, und wie oft scheitert er (Ruin)?
- Regeln (Stand R7, 2026-11-06, vor Kauf gegenprüfen): FTMO 2-Step 100K: Phase 1 Ziel 10 %, Phase 2 Ziel 5 %, Tageslimit 5 % vom Start (hart, gegen Tagesbeginn-Saldo), Max-Verlust 10 % statisch, 4 Mindesttage je Phase. Topstep 50K Combine: Ziel 3.000 $, MLL 2.000 $ EOD-trailing mit Lock beim Startsaldo, Prüfung in Echtzeit, DLL 1.000 $ weich (Pause), Konsistenz bester Tag < 55 % vom Gewinn, 2 Mindesttage. Zeitdeckel der Simulation: 120 Handelstage je Phase (FTMO hat keins; Topstep kostet je Monat).
- Feste Eingaben: Vorteil je Trade (netto) −0,054 R (H-ID3 OOS-Basis), 0, +0,064 R (H-ID2c USDJPY), +0,10 R (Schwelle). Risiko je Trade FTMO 0,25/0,5/1,0/2,0 % vom Start, Topstep 125/250/500/1.000 $. Je Tag 3 Gelegenheiten mit je 35 % Signalwahrscheinlichkeit (≈ 1 Trade/Tag wie USDJPY 2022–2026). Trade-Ergebnis +2 R oder −1 R mit p = (1 + Vorteil)/3. Zwei Risikomodelle: festes Risiko und EA-Deckel (Risiko ≤ Puffer/(2+1), ≤ Tagesrest, eigener Tagesstopp 1 %/500 $). 20.000 Pfade, Startwert 1.
- Selbsttest vor der Auswertung: symmetrische ±1-R-Trades ohne Tageslimit und ohne Zeitdeckel müssen Ziel 10 % gegen Verlust 10 % in 50 % ± 1,5 Pp. der Pfade bestehen (Spielerruin).
- Erwartung: Bei Vorteil ≤ 0 liegt das Bestehen beider FTMO-Phasen für jedes Risiko unter 30 % und das Scheitern darüber. Nur bei +0,10 R und 0,5–1 % Risiko über 40 %. Topstep bei Vorteil ≤ 0 unter 35 %.
- Lesart (kein Freigabe-Tor): Liegt das Bestehen beim gemessenen Vorteil (−0,054 R) unter 30 %, ist eine bezahlte Challenge mit IG v5/v6 nicht zu empfehlen. Ein gutes Ergebnis bei +0,10 R ist kein Beleg, dass der EA diesen Vorteil hat.
- Status: offen

## Prüfblock KR — Langfristige Krypto-Regeln (2026-11-30, VOR jedem Lauf eingetragen)
Auftrag: Abteilung Krypto (Evelin/Koordinator, 2026-11-30). Neue, langfristige Ansätze für BTC/ETH und einen Top-10-Korb, nur freie Daten. Der Holdout ab 2023-01-01 bleibt zu: das Skript schneidet alle Daten hart bei 2022-12-31 ab.

Gemeinsame Regeln für H-KR1 bis H-KR5:
- Daten: Coin Metrics Community-CSV (`github.com/coinmetrics/data`, Abruf 2026-11-30): `PriceUSD` (Referenzkurs Tagesende UTC), `CapMVRVCur`, `CapMrktCurUSD`. Binance-Funding, CoinGecko usw. sind in der Cloud gesperrt; Funding ist zudem erst ab 2019-09 da (zu kurz) und in `research/families/crypto.md` 4.6 schon beschrieben. Daher kein Funding-Test.
- Ausführung: Signal mit dem Kurs von Tag t, Handel zum Kurs von Tag t+1 (Engine `close_next`, Panel mit open = close). On-Chain-Werte zusätzlich um einen Tag verzögert (Veröffentlichungslag).
- Kosten 20 bp je Seite, Stress 50 bp. Cash zum Fama-French-RF, auf Kalendertage umgerechnet (Audit-Befund 5 zum 7-Tage-Index berücksichtigt).
- Fenster A (BTC/ETH): 2016-06-01 bis 2022-12-31. Fenster B (nur BTC, lang): 2011-06-01 bis 2022-12-31.
- Messlatten: (R1) Buy&Hold desselben Universums; (R2) das bestehende Trend-Ensemble SMA(20,50,100,200) Long/Flat auf denselben Coins (`crypto_trend_ens_btc_eth`, hier auf denselben Daten nachgebaut). Eine neue Regel zählt nur, wenn sie R2 schlägt, sonst bringt sie nichts Neues.
- Bestanden nur, wenn ALLE gelten: (1) Netto-Sharpe (20 bp) ≥ R2 + 0,10 und > R1; (2) Bootstrap-p (Sharpe-Differenz gegen R2, Block 21) < 0,10; (3) MaxDD mindestens 20 Pp kleiner als R1; (4) bei 50 bp Sharpe weiter > R1; (5) schlägt ≥ 90 von 100 Zufalls-Kontrollen mit gleicher Investitionsquote (`random_exposure_matched`); (6) Deflated Sharpe ≥ 0,90 mit der Versuchszahl des Registers. Sonst **verworfen**. Erfüllt eine Regel (1)–(5), aber nicht (6): **beobachten**, kein Pine/MQL5.
- Jede Variante wird mit Präfix H-KR in `results/trials_ledger.csv` gezählt. Robustheits-Zeilen werden nur berichtet, nicht ausgewählt.

### H-KR1 — On-Chain-Bewertung (MVRV) als Ausstiegssignal für BTC
- Idee: MVRV = Marktwert / realisierter Wert (Kaufkurs aller Coins). Sehr hohe Werte zeigen eine Überhitzung (viele Halter weit im Gewinn). Die Regel nutzt nur die eigene Vergangenheit, keine aus dem Chart abgelesenen Schwellen.
- Regel a (`mvrv_gate`): 100 % BTC; raus in Cash, wenn MVRV ≥ 95-%-Perzentil seiner gesamten bisherigen Historie (expandierend, mindestens 730 Tage); wieder rein, wenn MVRV ≤ Median dieser Historie. Regel b (`ens_x_mvrv`): Ensemble-Gewicht (R2) × (0 solange Regel a „raus“ meldet, sonst 1).
- Erwartung: weniger Drawdown als B&H, aber späte Wiedereinstiege. Sharpe etwa gleich R2. Ich erwarte **verworfen** (nur 4 Spitzen 2011–2021).
- Fenster B (BTC 2011–2022) und Fenster A.

### H-KR2 — Halving-Zyklus als Kalender-Regime für BTC
- Idee: Angebotsschock alle ca. 4 Jahre. Halving-Termine sind Monate vorher aus der Blockhöhe bekannt (kein Blick in die Zukunft): 2012-11-28, 2016-07-09, 2020-05-11, nächster ca. 2024-04.
- Regel a (`halving_window`): BTC 100 % von 365 Tagen vor bis 540 Tage nach einem Halving, sonst Cash. Regel b (`ens_x_halving`): Ensemble-Gewicht × Halving-Fenster.
- Ehrlicher Hinweis vorab: Die Fenster-Längen stammen aus einer öffentlichen Erzählung, die genau an diesen drei Zyklen abgelesen wurde. Ein gutes Ergebnis in-sample ist deshalb kein Beleg. H-KR2 kann höchstens **beobachten** erreichen, nie „bestanden“.
- Erwartung: in-sample hübsch, aber nur 3 Zyklen. Fenster B.

### H-KR3 — Trend mit Volatilitäts-Ziel (BTC/ETH)
- Regel (`ens_voltarget`): je Coin Gewicht = 0,5 × Ensemble-Signal × min(1, 40 % / σ30), σ30 = annualisierte Vol der letzten 30 Tage (Kalendertage, √365). BTC-Variante (`ens_voltarget_btc`): 1,0 × Signal × min(1, 40 %/σ30) auf Fenster B.
- Erwartung: Sharpe +0,05 bis +0,15 gegen R2, kleinerer MaxDD, weniger Rendite. Vorab-Vermutung: **verworfen**, weil H11/H22 im ETF-Korb zeigten, dass Vol-Skalierung kaum mehr bringt als einfaches Skalieren.

### H-KR4 — Rotation BTC / ETH / Cash (Dual Momentum, wöchentlich)
- Regel (`rot60`): jeden Sonntag (Kurs Sonntag, Handel Montag) die 60-Tage-Rendite von BTC und ETH; 100 % in den Stärkeren, wenn dessen 60-Tage-Rendite > 0, sonst Cash. Robustheit (nur berichtet): 30, 90, 120 Tage.
- Erwartung: mehr Rendite in ETH-Phasen (2017, 2021), aber mehr Drawdown als R2 durch volle Konzentration. **verworfen** erwartet.

### H-KR5 — Top-10-Korb zeitpunktgenau mit Trendfilter
- Universum: alle Nicht-Stablecoins der Coin-Metrics-Community-Liste mit Marktkapitalisierung (btc, eth, xrp, ltc, bch, ada, xlm, neo, xem, dash, eos, etc, xmr, trx, bnb, doge, link). Monatsende: die 10 größten nach `CapMrktCurUSD` mit mindestens 90 Tagen Kurs. Restliche Verzerrung: die Liste enthält nur Coins, die Coin Metrics heute noch führt (z. B. fehlt IOTA); das begünstigt den Korb.
- Regel (`top10_trend`): je Coin 1/10 × Ensemble-Signal (SMA 20/50/100/200), Gewichte jeden Sonntag neu, Korb jedes Monatsende neu. R1 hier: Top-10 gleichgewichtet ohne Filter (monatlich). Zusätzlich Pflicht: muss auch R2 auf BTC/ETH schlagen (sonst lohnt die Breite nicht).
- Erwartung: Filter senkt den Drawdown des Korbs stark, aber Altcoins haben höhere Vol und tiefere Crashs als BTC/ETH: Sharpe unter R2 → **verworfen**.
- Fenster A.

Nicht geprüft (bewusst): Funding-Regime (Daten gesperrt, zu kurz), Fear&Greed (gesperrt, erst ab 2018), Steuer nach §23 EStG (Haltefrist) — als nächste Idee notiert, falls etwas besteht.
- Status Prüfblock KR (2026-12-01, Lauf vollständig): H-KR1, H-KR4, H-KR5 und H-KR3 BTC/ETH **verworfen**; H-KR2 (Ensemble × Halving) **beobachten**; H-KR3 BTC-only (`ens_voltarget_btc`) **bestanden** nach allen sechs Kriterien (2011–2022), mit Einschränkungen im Logbuch (2020–22 schlechter als Ensemble, Frühphase, Holdout offen).

### H-RK — Risikosteuerung des MA12-Korbs: Fractional Kelly, CVaR-Budget, Cluster-Limit, Drawdown-Bremse (2026-11-30)
- Datum eingetragen: 2026-11-30, vor jeder Rechnung. Volle Vorab-Festlegung: `results/PREREG_hrk_risk_portfolio_2026-11-30.md`.
- Frage: Schlägt eine der 5 Varianten (`rk_kelly`, `rk_cvar`, `rk_cluster`, `rk_dd`, `rk_alle`) die einfache Skalierung Gewicht 0,7 bei gleichem mittleren Investitionsgrad (0,70 auf 1991–2006 kalibriert, bewertet 2007–2022)?
- Regeln (alle): p95-MaxDD H2 ≥ 1 Pp besser als `scale70`, CAGR H2 ≥ `scale70` − 0,3 Pp, Sharpe H2 ≥ `scale70`, p95-MaxDD gesamt < 25 %, Sharpe H2 über 95-%-Perzentil von 200 Zufallsportfolios.
- Abbruch: keine Variante erfüllt alles → verworfen, Gewicht 0,7 bleibt. Holdout ab 2023 bleibt zu.
- Erwartung: eher Ablehnung (Chance ca. 20 %).

- Ergebnis (2026-12-01, voller Lauf, Nachtrag `results/PREREG_hrk_risk_portfolio_2026-12-01_nachtrag.md`, Details `results/SUMMARY_hrk_risk_portfolio.md`): Bewertung 2007–2022, p95 = Bootstrap-MaxDD über 10 Jahre.

  | Variante | CAGR H2 % | Sharpe H2 | MaxDD H2 hist. % | p95 H2 % | Regeln a/b/c/d/e |
  |---|---|---|---|---|---|
  | scale70 (Referenz) | 3,41 | 0,61 | 10,3 | 20,3 | – |
  | rk_kelly | 2,16 | 0,35 | 14,2 | 27,1 | nein/nein/nein/nein/nein |
  | rk_cvar | 3,45 | 0,62 | 10,4 | 20,1 | nein/ja/ja/ja/nein |
  | rk_cluster | 3,07 | 0,75 | 8,3 | 12,8 | ja/nein/ja/ja/ja |
  | rk_dd | 3,42 | 0,61 | 10,2 | 18,4 | ja/ja/nein/ja/nein |
  | rk_alle | 4,10 | 0,67 | 15,6 | 17,3 | ja/ja/ja/ja/ja |

  Zufalls-Konkurrent: Sharpe H2 p95 = 0,63. Nur `rk_alle` erfüllt alle fünf Regeln. Vorbehalte: (1) 5 Varianten auf denselben Daten, Zufallstreffer möglich; (2) die Einzelbausteine `rk_kelly` (schlecht) und `rk_cluster` (bricht Regel b, weil nur 0,49 investiert) tragen den Erfolg nicht allein, die Kombination ist ein Wechselwirkungseffekt; (3) der historische MaxDD H2 von `rk_alle` (15,6 %) ist schlechter als bei `scale70` (10,3 %), nur das Bootstrap-p95 ist besser; (4) Sharpe-Vorsprung klein (0,67 gegen 0,61).
- Status: **Hinweis, nicht bestätigt**. Gewicht 0,7 bleibt. `rk_alle` braucht einen Vorwärtstest (Papierhandel) oder frische Daten ab 2023 (Holdout nur nach ausdrücklicher Freigabe von Nick/Evelin), bevor es Gewicht 0,7 ersetzt. Cluster-Limit allein ist die einfachste Idee mit dem niedrigsten p95 (12,8 %), kostet aber 0,3 Pp CAGR mehr als erlaubt.

### H-KR3-HO — Holdout-Test der Regel `ens_voltarget_btc` (Evelin 2026-12-01 „ja, mach das mal“; VOR dem Lauf eingetragen)
- Test: genau eine Regel, unverändert wie in H-KR3 (SMA 20/50/100/200 × Vol-Ziel 40 %, 30-Tage-Vol, BTC, Long/Flat, Handel zum Kurs t+1, 20 bp, Cash zum French-RF auf Kalendertage). Keine Parameter, keine Varianten. Daten: Coin Metrics `PriceUSD` neu geladen, Fenster 2023-01-01 bis letzter verfügbarer Tag; die Kurse davor dienen nur als SMA-/Vol-Vorlauf. Einmalig, Öffnung wird in `results/holdout_log.json` protokolliert.
- Vergleich: R1 BTC Buy&Hold (monatlich neu, ein Coin = Halten), R2 Ensemble ohne Vol-Ziel.
- Bestanden nur, wenn alle drei gelten: (1) MaxDD mindestens 20 Pp kleiner als R1; (2) Netto-Sharpe ≥ Sharpe von R2; (3) Sharpe bei 50 bp > Sharpe von R1. Sonst: als Vorteil **verworfen**. Ist nur (1) erfüllt, bleibt die Regel höchstens ein beschreibender Risiko-Dämpfer (Sharpe ≤ R2), kein Beleg für einen Vorteil.
- Erwartung: Sharpe unter R2 (2020–22 war schon schlechter), MaxDD-Vorteil bleibt. Also eher (1) ja, (2) nein.
- Status: **verworfen als Vorteil** (Lauf 2026-12-01, Fenster 2023-01-01 bis 2026-05-23, Datenende Coin Metrics). (1) MaxDD −23,5 % gegen −49,1 % B&H (+25,7 Pp): erfüllt. (2) Sharpe 1,05 gegen R2 1,02: erfüllt (knapp). (3) bei 50 bp Sharpe 0,81 gegen B&H 1,08: **nicht erfüllt**. Sharpe ist im Holdout nicht besser als B&H (1,05 vs 1,09), CAGR 36 % gegen 57 %. Bleibt ein Risiko-Dämpfer (halber Drawdown für weniger Rendite), kein belegter Vorteil. Skript `scripts/check_crypto_kr_holdout.py`, Zahlen `results/HKR3_holdout.csv`.

### H-ID5 — Cloud-Papierlauf: Variante B gegen Hauptlinie A (Vorwärtstest ab 2026-12-11, Gold, EURUSD, USDJPY)
- Datum eingetragen: 2026-12-10, **vor** dem ersten Lauf von Variante B. Es wurde keine Variante auf den 60 Tagen Yahoo-Daten (03.12.–10.12.) gewählt oder getestet.
- Anlass: Evelin will die Strategie "besser" machen. Alle Backtests 2015–2026 (H-ID1 bis H-ID4) sind verworfen; ein Cloud-Backtest hätte nur 60 Tage 5-min-Daten (Yahoo) und würde nur Überanpassung erzeugen. Darum nur ein reiner Vorwärtstest.
- Hauptlinie A (`Cloud-Full`, `Cloud-Lite`): Indikator v5.2 unverändert. Bleibt unverändert, solange H-ID5 läuft.
- Variante B (`Cloud-Full-B`, Start 2026-12-11): Näherung an den Kandidaten aus H-ID1-OPT2 mit den Stellschrauben, die der Cloud-Nachbau hat: Opening Range 15 min, Stop 2,0 ATR, CRV 1,5, höchstens 2 Signale je Tag, Zeitstopp 360 min. Nicht nachgebaut (daher nur Näherung): Tagesrichtung EMA, Bias-Sperre, "weiter Stop" aus ATR und Swing.
- Erwartung: **kein Vorteil** (frühere Tests verworfen).
- Auswertung: erst ab 60 abgeschlossenen Trades je Konto, alle drei Symbole zusammen, nach Kosten (Spread pauschal, 5 USD je Lot). Variante B gilt als **bestanden** nur wenn (a) R/Trade von B ≥ +0,10, (b) B minus A ≥ +0,10 R je Trade mit t ≥ 2 (gepaart nach Tag), (c) B in beiden Hälften der Laufzeit nicht negativ ist. Sonst **verworfen**. Bestanden hieße nur: für diesen Zeitraum; Hauptlinie ändert sich erst nach Evelins Ja.
- Mehrfachtest: genau eine Variante. Weitere Varianten brauchen eine neue Eintragung (H-ID6) vor ihrem Start.
- Auswertung als Skript fest hinterlegt (2026-12-10, vor dem ersten B-Trade, Kriterien unverändert): `scripts/auswertung_h_id5.py` (R = Netto-PnL / 50 USD Risiko, Paarung nach Berliner Handelstag, Hälften nach Kalendermitte der B-Trades), 4 Tests. Vor 60 Trades gibt es nur „noch keine Aussage“.
- Status: läuft.
### H-NS — 50 neue Ideen (Technik, Makro, News/Ereignis, Wellen/Muster); Vorab-Test von 6 (2026-12-02, VOR jeder Rechnung)
- Auftrag Evelin 2026-12-02. 50 Ideen H-NS1–50 mit Regeln, Erwartung und Abbruchkriterium stehen in `research/neue_strategien/ideen_*.md`, Bewertung 1–5 in `research/neue_strategien/BEWERTUNG.md` (Reviewer-Urteil vor dem Test). Nur die 6 Top-Kandidaten werden jetzt gerechnet: H-NS3, H-NS19, H-NS25, H-NS34, H-NS39, H-NS45. Die übrigen 44 sind **ungetestet**, nicht widerlegt.
- Regeln so wie in den Ideen-Dateien festgeschrieben, **keine Parameteranpassung** und keine nachträglichen Varianten. Je Idee nur die dort genannten Varianten (H-NS34: 5 und 20 Tage = 2 Trials). Alle Läufe zählen im Register (`results/trials_ledger.csv`, Präfix H-NS).
- Daten nur bis 2022-12-31 (Holdout zu). Ausführung Eröffnung t+1, 5 bp je Seite, Cash zum RF. Steuer (Abgeltung) wird in diesem Vorab-Test noch **nicht** eingerechnet; nur Kandidaten, die brutto-vor-Steuer bestehen, kämen überhaupt weiter.
- Pflicht-Vergleiche: Buy&Hold des Handelsinstruments, `random_exposure_matched` (100 Läufe), bei Overlays (H-NS45) das reine MA12 auf demselben Markt, bei H-NS25 SPY/BIL 50/50 und MA12-Korb, Bootstrap der Sharpe-Differenz (p), Deflated Sharpe mit der Versuchszahl des Registers.
- Bestanden nur, wenn ALLE gelten: (1) Netto-Sharpe (nach Kosten) > Buy&Hold-Sharpe oder (Drawdown-Ideen H-NS19/H-NS45) MaxDD ≥ 10 Pp kleiner bei CAGR-Verlust ≤ 1,5 Pp; (2) Bootstrap-p < 0,10; (3) schlägt ≥ 90 von 100 Zufalls-Kontrollen; (4) Deflated Sharpe ≥ 0,90; (5) Ergebnis hängt nicht an einer Teilperiode (beide Hälften ≥ B&H-Niveau bzw. Leave-one-cluster-out bei H-NS34). Erfüllt (1)–(3), aber nicht (4)/(5): **beobachten**. Sonst **verworfen**. H-NS39 ist als **Zufallskontrolle** angelegt und kann höchstens „beobachten“ erreichen.
- Erwartung: Chance, dass eine davon besteht, ca. 10 %. Wahrscheinlichstes Ergebnis: alle verworfen (H-NS3 und H-NS34 nur kleine Marktzeit, H-NS19/H-NS45 ähneln schon Widerlegtem).
- Ergebnis H-NS (2026-12-02, `results/SUMMARY_hns_vortest.md`): **alle 6 verworfen** (H-NS3, H-NS19, H-NS25, H-NS34, H-NS39, H-NS45). Kein Kandidat über DSR 0,02. Elliott-Kontrolle H-NS39: Fibonacci-Fenster nicht besser als Zufallsfenster. 44 Ideen bleiben ungetestet. Holdout blieb zu.

### H-NS Runde 2 — drei weitere Ideen aus der Liste (2026-12-10, VOR jeder Rechnung; Thread „Strategien und Cloud-Lauf autonom verbessern“)
- Auftrag Evelin 2026-12-10: „teste neue Strategien“, autonom. Aus den 44 ungetesteten H-NS-Ideen nur drei, bewusst wenige (jeder Versuch erhöht die Deflated-Sharpe-Hürde; Register 277 vor dieser Runde): **H-NS20** (Dollar-Zyklus EEM/SPY), **H-NS17** (TIP/IEF-Realzins-Proxy, Growth gegen Value), **H-NS38** (Pre-Holiday-Effekt, US). Regeln so, wie in `research/neue_strategien/ideen_*.md` festgeschrieben. Ausgelassen: H-NS9 (laut Idee < 60 Trades, Abbruch vorab sicher), H-NS14/20-Doppel (Trendfilter im Kostüm), alles mit EDGAR/FOMC-Terminen (Daten gesperrt).
- Lesarten (vor dem Lauf festgelegt, danach nicht geändert): **NS20** Monatsende, Dollar (DX-Y.NYB) Schluss < Mittel der letzten 12 Monatsend-Schlüsse (inkl. heute) = „schwach“ → 100 % EEM, sonst 100 % SPY; Variante B nur Test: schwach → 50 % EEM + 50 % DBC (DBC ab 2006). **NS17** Monatsende, TIP/IEF-Verhältnis: Monatsend-Wert / Wert vor 6 Monatsenden − 1 < 0 → 100 % IWD, sonst 100 % IWF. **NS38** nur SPY (DAX-Teil entfällt, 1 Trial): „Pre-Holiday-Tag“ = Handelstag d, dessen nächster Wochentag kein Handelstag ist (NYSE-Feiertag, aus dem Kalender vorab bekannt; ungeplante Schließungen 1994-04-27, 2001-09-11…14, 2004-06-11, 2007-01-02, 2012-10-29/30, 2018-12-05 ausgenommen, weil nicht vorab bekannt); Einstieg Eröffnung d, Ausstieg Schluss des nächsten Handelstags p; 5 bp je Seite; sonst Cash (RF).
- Daten bis 2022-12-31, Holdout ab 2023 bleibt zu. Ausführung Eröffnung t+1 (NS20/NS17), 5 bp je Seite, vor Steuer.
- Pflicht-Vergleiche NS20: 50/50 EEM/SPY (monatlich zurückgestellt) UND MA12 auf EEM allein (Cash sonst); NS17: 50/50 IWD/IWF; Kontrollen: zirkuläre Verschiebung der Monats-Zustandsreihe um zufällige Versatzwerte (gleicher Anteil und gleiche Abschnittslängen, 100 Läufe). NS38: 100 Placebo-Läufe (je Ereignis ein zufälliger Handelstag desselben Wochentags im selben Jahr, kein Pre-Holiday-Tag) und Bootstrap über Ereignisse.
- Bestanden nur, wenn alle Kriterien wie im Block H-NS gelten (Sharpe > beide Vergleiche, Bootstrap-p < 0,10, ≥ 90/100 Kontrollen geschlagen, Deflated Sharpe ≥ 0,90, beide Hälften ≥ Vergleich). NS38 zusätzlich: Mittelrendite je Ereignis nach Kosten ≥ 0,10 %, ≥ 95/100 Placebo-Mittel geschlagen, Bootstrap-Band der Differenz zum Placebo-Mittel schließt 0 aus.
- Erwartung: **alle drei verworfen** (NS20: Dollar-Trend = Trendfilter; NS17: 2–3 Zyklen, instabil; NS38: Effekt nach den 1990ern weg). Chance auf Bestehen unter 5 %. Mehrfachtest: 4 Trials NS20/NS17 (NS20 A/B, NS17 ein Korb, plus Kontrollen zählen nicht), 1 Trial NS38.
- Ergebnis H-NS Runde 2 (2026-12-10, `results/SUMMARY_hns_r2.md`): **alle drei verworfen.** NS20 A: Sharpe 0,48 gegen 0,45 (50/50), p 0,34, 75/100 Kontrollen, DSR 0,007; NS20 B: 96/100 Kontrollen, aber p 0,12, erste Hälfte unter Vergleich, DSR 0,007; NS17: Sharpe 0,38 gegen 0,47, p 0,97; NS38: brutto +0,10 %, netto +0,001 % je Ereignis, Placebo 78/100, Band schließt 0 ein. Register 281 Versuche (4 neue: NS20 A/B, NS17, NS38). Holdout blieb zu. 41 der 50 H-NS-Ideen sind weiter ungetestet.

## Block H-NF (2026-12-12, VOR jeder Rechnung): nicht-technische Signale — Makro-Zinskurve (lange Historie) und Faktor-Momentum
Auftrag Evelin 2026-12-12: „neue Strategien, auch nicht nur technische“. Nur lokal gearbeitet (kein Push). Daten bis 2022-12-31, Holdout ab 2023 bleibt zu. Mehrfachtest: 3 Trials (H-NF1 lang, H-NF1 SPY/IEF, H-NF2). Positionierung (CFTC), FRED und Shiller sind aus der Cloud gesperrt, darum keine Idee mit COT/CAPE/Kreditspread-Langreihe.

### H-NF1 — Zinskurven-Alarm (10J − 3M) als Aktien-Risikopuffer, 1963–2022 (aus H-NS15, aber mit langer Historie)
- Mechanismus: invertierte Kurve = Markt erwartet Zinssenkungen wegen Rezession (Estrella/Mishkin 1996); Banken vergeben weniger Kredit. Verlierer: Anleger, die Kurve und Wachstum nicht zusammen denken.
- Regel (wie H-NS15, nichts angepasst): Monatsende-Schlüsse ^TNX − ^IRX (Yahoo, %-Punkte). Alarm beginnt, wenn der Abstand an 3 aufeinanderfolgenden Monatsenden < 0 ist, und endet, wenn er an 3 aufeinanderfolgenden Monatsenden > 0,5 ist. Alarm: 50 % Aktien / 50 % Cash (RF). Sonst 100 % Aktien. Aktien = US-Gesamtmarkt (Ken French Mkt-RF + RF, täglich), Cash = RF. Wirkung ab der Rendite des **übernächsten** Handelstags nach dem Signal (konservativ, Open-Preise gibt es für French nicht). Kosten 5 bp je Seite auf die umgeschichtete Gewichtsänderung.
- Zeitraum 1963-07 bis 2022-12. Nebenzeile (zweiter Trade): wörtlich H-NS15 mit SPY/IEF (ab 2002), nur beschreibend, zählt als Trial.
- Pflicht-Vergleiche: Aktien-Buy&Hold (US-Markt); zirkuläre Verschiebung der Alarm-Zustandsreihe (100 Läufe, gleicher Anteil und gleiche Abschnittslängen); 50/50-Aktien/Cash dauerhaft (Beta-gleiche Mischung).
- Drawdown-Idee. Bestanden nur, wenn alle gelten: (1) MaxDD ≥ 10 Pp kleiner als Buy&Hold bei CAGR-Verlust ≤ 1,5 Pp (oder Sharpe > B&H); (2) Bootstrap-p der Sharpe-Differenz < 0,10 ODER MaxDD-Verbesserung schlägt ≥ 90/100 Zufallsverschiebungen; (3) schlägt ≥ 90/100 Zufallsverschiebungen im Sharpe; (4) Deflated Sharpe ≥ 0,90; (5) beide Hälften erfüllen (1). Erfüllt (1) und (3), aber nicht (4)/(5): **beobachten**. Sonst **verworfen**.
- Erwartung: ca. 8 Episoden (1966–70, 1973, 1978–80, 1989, 1998, 2000, 2006–07, 2019, 2022). Wahrscheinlich kleinerer Drawdown, aber DSR unter der Hürde; Chance auf Bestehen unter 10 %. Abbruch: MaxDD nicht kleiner oder CAGR-Verlust > 1,5 Pp.

### H-NF2 — Faktor-Momentum (Zeitreihen-Variante, Gupta/Kelly 2019; Ehsani/Linnainmaa 2022)
- Mechanismus: Faktorrenditen sind positiv autokorreliert (langsame Kapitalflüsse in Faktorstile, Verhaltens-Unterreaktion). Verlierer: Anleger, die nach schlechten Faktorjahren aussteigen und zu spät wiederkommen.
- Faktoren (Ken French, täglich, 1963-07 bis 2022-12): Mkt-RF, SMB, HML, RMW, CMA (5-Faktor-Datei 2x3) und Mom.
- Regel: Am Monatsende je Faktor Vorzeichen s = +1, wenn die Summe der letzten 252 Tagesrenditen > 0, sonst −1. Gewicht je Faktor w = s × 0,10 / σ, σ = annualisierte Standardabweichung der letzten 252 Tage, Obergrenze |w| ≤ 3, gleich gewichteter Mittelwert über die 6 Faktoren. Rendite = RF + Σ w·Faktor/6 (selbstfinanzierend, Cash als Sicherheit). Wirkung ab dem übernächsten Handelstag. Kosten 10 bp je Seite auf jede Gewichtsänderung eines Faktors (Faktoren sind Long/Short-Portfolios; mit 5 bp wäre es zu günstig).
- Vergleiche: (a) gleiche Faktoren immer long (s = +1, gleiche Vol-Skalierung, gleiche Kosten), (b) US-Markt. Kontrolle: Vorzeichenreihe je Faktor zirkulär verschoben (100 Läufe). Zusatz beschreibend: Alpha-t (Newey-West) gegen (a).
- Bestanden nur, wenn: (1) Sharpe > Sharpe von (a); (2) Bootstrap-p < 0,10; (3) schlägt ≥ 90/100 Kontrollen; (4) Deflated Sharpe ≥ 0,90; (5) beide Hälften Sharpe ≥ (a). Erfüllt (1)–(3): **beobachten**, sonst **verworfen**.
- Erwartung: schlägt die Zufallskontrolle, weil Momentum-Faktoren trendartig sind, aber der Sharpe-Vorsprung vor „immer long“ ist klein und die Kosten fressen einen Teil; wahrscheinlich **beobachten** oder verworfen. Selbst bei Bestehen nur ein Hinweis: Long/Short-Faktorportfolios sind für Privatanleger nicht handelbar. Abbruch: Sharpe nicht über (a).
- Ergebnis H-NF (2026-12-12, `results/SUMMARY_hnf.md`): **H-NF1 beobachten** (Sharpe 0,46 gegen 0,41, p 0,084, 94/100 Kontrollen, beide Hälften ok, aber MaxDD nur 0,9 Pp besser, Deflated Sharpe 0,000, 8 Episoden). **H-NF2 verworfen** (Sharpe 0,92 gegen 1,61 für „Faktoren immer long“). Register 287. Holdout zu.

### H-FR1 — Kreditspread-Alarm (Moody's Baa − Aaa) als Aktien-Risikopuffer, 1927–2022 (Freigabe FRED durch Evelin 2026-12-12; vor jeder Rechnung eingetragen)
- Mechanismus: Ausweitende Risikoaufschläge am Anleihemarkt zeigen steigende Ausfallangst vor und in Rezessionen (Gilchrist/Zakrajšek 2012); Anleihe- und Kreditgeber reagieren früher als Aktienanleger. H-NS19 (HYG/IEF, ab 2007, 75/100) war zu kurz; hier die lange Historie.
- Daten: FRED `BAA` und `AAA` (Moody's Monatsdurchschnitte, 1919–), Aktien = Ken French Gesamtmarkt täglich (Mkt-RF + RF), Cash = French-RF. Moody's-Renditen werden nicht revidiert. Der Wert für Monat M gilt als bekannt erst am Ende von Monat M+1 (volle Monatsverzögerung).
- Regel (eine Variante, nichts anzupassen): Spread s = BAA − AAA. Am Monatsende von Monat M: Alarm, wenn s(M−1) − s(M−4) > 0 UND s(M−1) > Mittel von s(M−12 … M−1). Alarm = 50 % Aktien / 50 % Cash, sonst 100 % Aktien. Prüfung monatlich ohne Verzögerungsfenster. Wirkung ab der Rendite des übernächsten Handelstags, Kosten 5 bp je Seite auf die Gewichtsänderung. Zeitraum 1927-09 bis 2022-12.
- Vergleiche: Aktien-Buy&Hold, dauerhaft 50/50, zirkuläre Verschiebung der Alarm-Zustandsreihe (100 Läufe).
- Kriterien wie H-NF1 (Drawdown-Idee): (1) MaxDD ≥ 10 Pp kleiner bei CAGR-Verlust ≤ 1,5 Pp oder Sharpe > B&H; (2) Bootstrap-p < 0,10 oder MaxDD-Verbesserung schlägt ≥ 90/100 Verschiebungen; (3) Sharpe schlägt ≥ 90/100 Verschiebungen; (4) Deflated Sharpe ≥ 0,90; (5) beide Hälften (1927–1974, 1975–2022) erfüllen (1). (1)–(3) ohne (4)/(5): **beobachten**.
- Erwartung: größerer Drawdown-Schutz als die Zinskurve (1929–32, 1973–74, 2008), aber viele Fehlalarme; Chance auf „bestanden“ unter 10 %, auf „beobachten“ ca. 40 %. Abbruch: MaxDD nicht ≥ 10 Pp kleiner und Sharpe nicht über Buy&Hold.
- Mehrfachtest: 1 Trial. Holdout ab 2023 bleibt zu.
- Ergebnis H-FR1 (2026-12-12, `results/SUMMARY_hnf.md`): **verworfen**. Sharpe 0,440 gegen 0,436, p 0,45, 73/100 Kontrollen, DSR 0,000; MaxDD −72,7 % gegen −84,1 % bei 96 Alarm-Episoden (34 % der Monate). Register 288. Holdout zu.

## Block H-GA (2026-12-21, VOR jeder Rechnung): genetische Optimierung der Intraday-Guide-Familie, Walk-forward + Vorwärtstest-Varianten
- Auftrag Evelin 2026-12-21: "mehr solche Tests mit genetic optimizing, die alles checken und verbessern"; Varianten sollen später als zusätzliche Cloud-Papierkonten live laufen (Updates zeigen nur die 3 Hauptkonten plus die 2 besten Varianten). Vorher nur lokal, kein Push, laufende Konten unverändert.
- **H-GA1**: Ein genetischer Algorithmus findet auf Trainingsdaten Parameter der Guide-Familie (Gold, EURUSD, USDJPY, Opening-Range-Ausbruch/Rücksetzer), die im anschließenden Testfenster nach Kosten einen Vorteil zeigen, der über Zufalls-Parameter und gleich großes Zufalls-Suchen hinausgeht.
- Daten/Motor: Yahoo 1h (GC=F, EURUSD=X, JPY=X), 2024-12-23 bis 2026-12-21, letzte (unfertige) Stunde verworfen. Motor = `deploy/papier-ig/igpaper/engine.py` unverändert, nur mit 60-min-Kerzen (`core_min=chart_min=60`). Folgen: Opening Range ab 60 min (Full-B mit 15 min ist **nicht** nachbaubar), Stop/Ziel innerhalb einer Stunde: Stopp zuerst (konservativ). Kosten pro Trade wie im Cloud-Konto: Spread pauschal je Symbol (config.json) plus 5 USD je Lot, Risiko 50 USD je Trade; Ergebnis in R = Netto-PnL / 50.
- **Holdout (versiegelt):** Einstiege ab 2026-08-21 werden für Auswahl und Bericht nicht benutzt. Öffnung nur einmal und nur, wenn alle Kriterien unten bestanden sind; Eintrag in `results/holdout_log.json`.
- Walk-forward (rollierend, Training 9 Monate, Test 3 Monate): F1 Train 2025-01-06..2025-10-05 / Test 2025-10-06..2026-01-05; F2 2025-04-06..2026-01-05 / 2026-01-06..2026-04-05; F3 2025-07-06..2026-04-05 / 2026-04-06..2026-07-05; F4 2025-10-06..2026-07-05 / 2026-07-06..2026-08-20. Die Trades eines Genoms werden einmal über die ganze Reihe gerechnet und nach Einstiegszeit geschnitten (Tageszähler setzen sich je Session zurück, nichts läuft über Nacht, daher gleichwertig).
- Suchraum (Gene, Raster): or_min {60,120}; atr_mult {1,1.25,1.5,2,2.5,3}; rr {1,1.5,2,2.5,3}; max_sig {1,2,3}; max_loss {1,2,3}; max_hold {120,180,240,360,480}; bo_fresh {60,120,180}; max_ext {1,1.5,2,3}; htf_len {20,50,100}; min_left {60,120,180}; atr_len {10,14,20}. Alle Symbole teilen ein Genom (keine Symbol-Anpassung). Variante Full (Zählung beim Einstieg), London-Session fest.
- Fitness (nur Training): mittleres Netto-R minus 1 Standardfehler, alle drei Symbole gepoolt; weniger als 120 Trades im Training = ungültig. GA: Population 40, 20 Generationen, 5 Seeds je Fold (`qlab/genetic.py`); Auswahl je Fold = bestes Training-Fitness über die 5 Seeds. **Ein** Auswahlverfahren, keine nachträgliche Alternative.
- Kontrollen: (K1) Standard-Parameter des Guides (A) auf 1h; (K2) Full-B-nah auf 1h (atr 2,0, rr 1,5, max_sig 2, max_hold 360, or 60); (K3) 200 zufällige Genome je Fold, ungewählt, gepoolter Testfenster-Mittelwert (Verteilung); (K4) gleich großes Zufalls-Suchen: gleiche Zahl Genome wie die GA je Fold, bestes nach derselben Training-Fitness, im Test gemessen (5 Seeds); (K5) PBO (CSCV) über die 64 besten Genome nach Training-Fitness aus allen GA-Läufen (Tages-R-Reihen, nur Zeit vor Holdout).
- **Bestanden** (GA-Auswahl, gepoolte Testfenster F1–F4) nur, wenn ALLE gelten: (1) Netto-R je Trade ≥ +0,10 und t ≥ 2; (2) in mindestens 3 von 4 Folds Netto-R > 0; (3) GA-Testwert ≥ 95. Perzentil der Zufalls-Genome (K3) UND besser als Median des gleich großen Zufalls-Suchens (K4) ; (4) mit doppeltem Spread Netto-R > 0; (5) Deflated Sharpe ≥ 0,90 mit n_trials = Register + alle bewertbaren Genome; (6) PBO (K5) ≤ 0,30. (1)–(3) ohne (4)–(6): **beobachten**. Sonst **verworfen**. Die GA gilt nur dann als "besser als Zufall", wenn sie K4 schlägt.
- Erwartung: **verworfen** (H-ID1–4, H-TR1, H-MA zeigen: Parameter-Suche auf wenigen Jahren überanpasst). Chance auf "bestanden" unter 5 %, auf "beobachten" ca. 15 %. Abbruch: Kriterium (1) oder (3) nicht erfüllt.
- Mehrfachtest: jedes bewertete Genom zählt (Größenordnung 10^3) in n_trials des Deflated Sharpe; ins Register (`trials_ledger.csv`) kommen die 4 Fold-Auswahlen, K1, K2 und eine Sammelzeile "GA-Suchraum" mit der Genom-Zahl.
- **H-GA2 (Vorwärtstest-Varianten, nur Entwurf, nichts läuft):** Für die Live-Papierkonten werden Varianten aus (a) der GA über die gesamte Zeit vor dem Holdout (Plateau-Auswahl: Genom mit bestem Mittel seiner Nachbarn im Raster) und (b) wenigen einfachen Gegenpolen zu A gebildet. Auswahl hier nur zum Ableiten von Kandidaten; **ihr Wert wird allein im Vorwärtstest gemessen** (gleiche Kriterien wie H-ID5 je Variante, Rangliste mit unterer Vertrauensgrenze, erst ab 20 Trades gerankt, erst ab 60 bewertet). Keine Variante ändert die Hauptkonten ohne Evelins Ja.
- **Ergebnis H-GA1 (2026-12-21, `results/ga/SUMMARY_hga1.md`): verworfen.** GA-Auswahl gepoolt im Test: 323 Trades, Mittel-R +0,008 (t 0,20), doppelter Spread −0,011; 3 von 4 Folds > 0, aber nur +0,01 bis +0,12 R, F3 −0,045. Zufalls-Genome: Median +0,018, GA liegt beim 41. Perzentil. Gleich großes Zufalls-Suchen (K4): Median +0,030, also **nicht schlechter als die GA** (die GA findet im Training bessere Werte, im Test bringt das nichts). DSR 0,002 bei 23 965 Versuchen (23 677 Genome), PBO 0,47 (32 Genome, weniger als die vorab genannten 64, weil die GA-Läufe wenige verschiedene Endgenome liefern). Die vier gewählten Genome sind sehr verschieden (Ziel 1,0 bis 3,0 R, Stop 1,25 bis 2,5): keine stabile Parameterregion. Holdout blieb zu. Register 295.
- Einschränkung (ehrlich): Auf 1h-Kerzen ist ATR etwa doppelt so groß wie auf 15 min (gemessen 1,95 bis 2,08), `atr_mult` des Rasters ist also nicht dasselbe wie im Live-Konto (Standard 1,5 auf 15 min = 0,75 auf 1h, nicht im Raster). K1/K2 sind darum nur "Guide-artig", nicht die Live-Konten. Ein Test mit 5-min-Kerzen braucht längere Historie (MT5-Export, wartet auf Evelins MT5-Start).

### H-GA2 (= H-ID6) — 13 Varianten-Konten und 2 Münzwurf-Konten im Cloud-Papierlauf (Vorwärtstest ab 2026-12-22, festgelegt 2026-12-21, VOR dem ersten Variantenlauf)
- Auftrag Evelin 2026-12-21: "so viele wie möglich, die aber auch gut sind, und als Vergleich immer der Münzwurf". Hauptkonten (`Cloud-Full`, `Cloud-Lite`, `Cloud-Full-B`) bleiben unverändert. Die Parameter unten sind **fest** und werden während des Tests nicht geändert (neue Idee = neue Eintragung).
- Auswahl der Varianten **nicht** nach Gewinn: V01–V10 sind je eine Idee gegen eine bekannte Schwäche (reales R/R 1,3–1,4 statt 2,0, Zeitstopp schneidet Gewinner ab, Signale zu spät/zu weit vom VWAP, Trendfilter zu langsam/zu schnell). V11–V13: Plateau-Auswahl der GA aus H-GA1 über die ganze Zeit vor dem Holdout (Genom mit dem besten Mittel seiner Nachbarn im Raster), umgerechnet auf die 15-min-Kerzen des Live-Laufs (ATR auf 1h ≈ 2 × ATR auf 15 min, `atr_mult` ×2, gedeckelt bei 4,0 wie im Motor); V12/V13 sind Nachbarn von V11 (die GA liefert nur einen Cluster). Die GA war im Walk-forward **nicht besser als Zufalls-Suchen** (H-GA1 verworfen); V11–V13 haben deshalb keinen Vertrauensvorschuss.
- Konten und Parameter (alle sonst wie Guide Full): V01 rr 1,0 · V02 atr_mult 2,5, max_hold 480 · V03 max_sig 1 · V04 or_min 15, atr 2,0, rr 2,0, max_sig 2, max_hold 360 · V05 or_min 15, atr 2,0, rr 1,5, max_sig 1, max_hold 240 · V06 or_min 60 · V07 max_ext 1,0, max_loss 1, max_sig 2 · V08 bo_fresh 30 · V09 htf_len 100 · V10 htf_len 20 · V11 or_min 60, atr 4,0, rr 2,0, max_sig 2, max_loss 2, max_hold 480, bo_fresh 120, max_ext 1,5, htf_len 100, min_left 180 · V12 wie V11 mit max_sig 3, max_loss 1, max_hold 360 · V13 wie V11 mit max_sig 1, max_loss 3, bo_fresh 60. Münzwurf-1/-2: Zufalls-Einstiege (Wahrscheinlichkeit 0,04 je 15-min-Kerze im Handelsfenster, Richtung per Münzwurf, Seed 1 bzw. 2), Stop 1,5 ATR, Ziel 2 R, Zeitstopp 240, max. 3 Signale und 2 Verlust-Trades je Tag wie Hauptlinie A.
- Anzeige/Rangliste (mit Evelin vereinbart): Updates zeigen die 3 Hauptkonten, die aktuellen **Top 2** und den Münzwurf. Rang nach unterer Vertrauensgrenze (Mittel-R − 1 Standardfehler, R = Netto-PnL / 50 USD). Top 2 erst ab **30 abgeschlossenen Trades** je Variante; Wechsel der Top 2 **höchstens einmal je 7 Tage**. Die Rangliste ist nur eine Anzeige, **keine Bewertung**.
- **Bewertung** (nicht die Rangliste): erst ab 60 abgeschlossenen Trades einer Variante. Bestanden nur, wenn (a) Mittel-R ≥ +0,10, (b) einseitiger p-Wert ≤ 0,05/13 (Bonferroni über die 13 Varianten, t etwa ≥ 2,8), (c) Differenz zu Hauptlinie A (gepaart nach Handelstag) ≥ +0,10 R und über dem Mittel der beiden Münzwurf-Konten, (d) beide Hälften der Laufzeit nicht negativ. Sonst **verworfen**; zwischen 30 und 60 Trades: "noch keine Aussage". Mit 13 Varianten + 2 Münzwürfen liegt allein durch Zufall eine vorn: ein Platz in den Top 2 ist **kein** Beleg.
- Erwartung: **keine Variante besteht** (H-ID1–4, H-TR1, H-GA1: kein Vorteil nach Kosten). Der Münzwurf verliert voraussichtlich etwa 0,1–0,25 R je Trade an Kosten (Nachrechnung Okt–Dez zur Plausibilität: −0,17 und −0,26 R), die Hauptlinie liegt nahe 0. Chance, dass eine Variante (c) UND (b) erfüllt: unter 5 %.
- Mehrfachtest: 13 Varianten (Bonferroni in (b)). Laufzeit: bis die meisten Varianten 60 Trades haben (ca. 2–3 Monate bei ca. 0,3 Trades je Tag und Konto, Hauptkonten ca. 3 je Woche je Symbol).
- Status: Konfiguration in `deploy/papier-ig/config.json` (Draft-PR), läuft erst nach Merge auf main (wie alle Cloud-Läufe).

### H-GA3 — 5-min-Backtest der Live-Konten auf MT5-Historie 2019–2024 (festgelegt 2026-12-30, VOR dem Export und jeder Rechnung)
- Anlass: Evelin fragt (2026-12-30), ob man nicht schon jetzt per MT5-Backtest schließen kann, statt bis Frühjahr 2027 auf Live-Trades zu warten. Die 1h-Tests (H-GA1) bilden die Live-Engine nicht genau ab (ATR-Skala, 15-min-Opening-Range).
- Daten: MetaQuotes-Demo (MT5 auf Evelins PC), M5 für XAUUSD, EURUSD, USDJPY ab 2019-01-01, Export lesend per Python-Paket. Server-Zeit wird in UTC umgerechnet; Zeitversatz und Gold-Basis gegen Yahoo 1h geprüft (nur Ausrichtung, keine Strategiezahl). Forex-Volumen wird auf 0 gesetzt (VWAP zeitgewichtet wie im Live-Lauf mit Yahoo); Gold nutzt Tick-Volumen.
- **Auswertungszeitraum: 2019-01-01 bis 2024-12-21** (Vorperiode, vor allen Live-Daten und vor dem Yahoo-1h-Fenster der GA aus H-GA1; V11–V13 haben diese Daten nie gesehen). Ausnahme, offen genannt: Full-B/V04/V05 stammen konzeptionell aus H-ID1-OPT2, das auf MT5-Daten 2015–2026 optimiert wurde; für diese Konten ist der Zeitraum **nicht** unberührt, ein Erfolg zählt dort nur eingeschränkt. 2024-12-22 bis heute wird nur beschreibend berichtet; der echte Vorwärtstest bleibt der Live-Lauf ab 2026-12-22.
- Motor: `deploy/papier-ig/igpaper/engine.py` unverändert (5-min-Kern, 15-min-Chart). Konten: Cloud-Full (A), Cloud-Lite, Cloud-Full-B, V01–V13 mit den festen Parametern aus `config.json`/H-GA2. Kosten wie im Papierkonto: Spread pauschal je Symbol (config.json) plus 5 USD je Lot, Risiko 50 USD je Trade, R = Netto-PnL / 50. Kontoregeln (FTMO-Grenzen, Tagesbudget) werden **nicht** nachgebildet: Messgröße ist das Netto-R je Signal-Trade (alle Signale, die der Motor erzeugt), gepoolt über die drei Symbole.
- Zufallskontrolle: Münzwurf-Konto (coin_prob 0,04, Stop/Ziel/Zeit wie A) mit **100 Seeds** über denselben Zeitraum und dieselben Daten; Verteilung des gepoolten Mittel-R.
- **Ein Konto zeigt im Backtest einen Vorteil** nur, wenn ALLE gelten: (1) mindestens 300 Trades und Mittel-R ≥ +0,10; (2) Block-Bootstrap über Kalenderwochen, einseitiger p ≤ 0,05/16 (16 geprüfte Konten: A, Lite, B, V01–V13); (3) Mittel-R über dem 95. Perzentil der 100 Münzwurf-Seeds; (4) mit doppeltem Spread Mittel-R > 0; (5) in mindestens 4 von 6 Kalenderjahren Mittel-R > 0; (6) Mittel-R der ersten und der zweiten Hälfte des Zeitraums beide > 0. Sonst **kein Vorteil belegt**. Zwischenstufe "beobachten": (1), (3), (4) erfüllt, aber nicht (2)/(5)/(6).
- Zusätzlich beschreibend (kein Kriterium): Mittel-R je Symbol und Jahr, Trefferquote, Differenz A minus Münzwurf, Empfindlichkeit gegen die in MT5 gemessenen Spreads (Median je Jahr).
- Erwartung: **kein Konto besteht** (H-ID1–4 auf derselben Art Daten verworfen, H-GA1 verworfen). Der Münzwurf verliert Kosten (ca. −0,2 R), A liegt nahe 0. Chance, dass ein Konto alle sechs Kriterien erfüllt: unter 5 %. Abbruch/Urteil: erfüllt kein Konto (1)+(3), ist "kein Vorteil" der Befund, und der Live-Test dient nur noch als Bestätigung.
- Mehrfachtest: 16 Konten (Bonferroni in (2)), Münzwurf-Seeds zählen nicht als Versuche. Keine Parameter werden nach dem Ergebnis geändert; neue Ideen brauchen einen neuen Eintrag.
- Statistische Kraft (ehrlich): Live nach 60 Trades ist die Standardabweichung des Mittel-R etwa 0,14, ein Vorteil von +0,10 R ist dort nicht erkennbar (dafür etwa 400 bis 500 Trades). Der Backtest liefert mehrere tausend Trades je Konto und ist darum der schnellere Weg, einen Vorteil auszuschließen oder zu finden; er ersetzt den Live-Lauf nicht (Datenqualität, Ausführung, Regimewechsel).
- **Ergebnis H-GA3 (2026-12-30, `results/ga3/SUMMARY_hga3.md`): kein Vorteil bei allen 16 Konten.** 5-min-Backtest 2019-01-07 bis 2024-12-22 auf MT5-Kerzen (Zeitachse gegen Yahoo 1h geprüft, Shift 0 h). Hauptlinie 4333 Trades, Mittel-R −0,101 (0 von 6 Jahren > 0); Full-B 4049 Trades, −0,101; V01–V10 −0,06 bis −0,12; V11–V13 −0,03 bis −0,035 (p 0,92 bis 0,94). Münzwurf (100 Seeds) Median −0,120, 95. Perzentil −0,093. Kein Konto erfüllt Kriterium 1, 2, 4, 5 oder 6; Kriterium 3 (über 95. Perzentil des Münzwurfs) erfüllen V02, V04, V05, V09, V11–V13 bei negativem R. Folge: Signale sind etwa +0,02 R besser als Zufalls-Einstiege, die Kosten (ca. −0,12 R je Trade) überwiegen. Einschränkung: Kosten pauschal (Spread aus config.json plus 5 USD je Lot), MT5-Demo-Spreads waren 2021–2023 oft niedriger; keine Kontoregeln nachgebildet. Der Live-Lauf (H-GA2) bleibt als Bestätigung.

### H-GA4 — Breite genetische Optimierung der Guide-Logik auf MT5-5-min-Historie + USDJPY-Check (festgelegt 2026-12-30, VOR jeder Rechnung)
- Auftrag Evelin 2026-12-30: "optimier die alle bis aufs niedrigste runter, nicht nur auf die Daten, sondern gesamt". Gelesen als: alle Stellschrauben **und** Logik-Schalter gemeinsam suchen, über alle drei Symbole und alle Jahre, mit ungesehenem Holdout und Zufallsvergleich. Ein Genom gilt für alle drei Symbole (keine Symbol-Anpassung).
- Daten und Motor: MT5 M5 (MetaQuotes-Demo) 2019-01-02 bis 2026-12-30, Live-Engine (`igpaper/engine.py`, 15-min-Chart, 5-min-Kern), Kosten wie Papierkonto (Spread pauschal je Symbol plus 5 USD je Lot, R = Netto-PnL/50). Motor um Logik-Schalter erweitert, **Standard unverändert** (`tests/test_logic_switches.py`).
- **Genom (16 Gene):** or_min {15,30,45,60}; atr_mult {1,1.5,2,2.5,3,4}; rr {1,1.5,2,3}; max_sig {1,2,3}; max_loss {1,2,3}; max_hold {120,240,360,480}; bo_fresh {30,60,120}; max_ext {1,2,3}; htf_len {20,50,100}; min_left {120,180,240}; atr_len {10,14,20}; Filter einzeln an/aus: Stunden-EMA-Trend, Tagesrichtung, VWAP-Seite; Auslöser {beide, nur Ausbruch, nur Rücksetzer}; Session {London 08:00–16:30, New York 09:30–16:00}. Keine Richtungs-Gene (nur long/nur short), um keine Marktdrift zu lernen.
- **Holdout (versiegelt):** Einstiege ab 2024-12-22 (zwei Jahre Daten, die kein Genom dieser Suche sieht; der Code wirft `HoldoutError`). Geöffnet wird nur einmal, nur wenn alle Kriterien unten bestanden sind; Eintrag in `results/holdout_log.json`.
- **Walk-forward (Training 3 Jahre, Test 1 Jahr, rollierend):** F1 Train 2019-01-07..2021-12-31 / Test 2022; F2 Train 2020..2022 / Test 2023; F3 Train 2021..2023 / Test 2024-01-01..2024-12-21.
- **Fitness (nur Training):** Mittel-R minus 1 Standardfehler, gepoolt über die drei Symbole; unter 400 Trades im Training = ungültig. GA: Population 20, 10 Generationen, 3 Seeds je Fold (`qlab/genetic.py`); Auswahl je Fold = bestes Training-Fitness über die 3 Seeds. Ein Auswahlverfahren, keine nachträgliche Alternative.
- **Kontrollen:** (K1) Guide-Standard (A) auf denselben Testfenstern; (K2) Münzwurf: 100 Seeds aus H-GA3 (gleiche Daten, `hga3-out\cache`), gleiche Testfenster; (K3) 60 zufällige Genome (ungewählt) über die ganze Zeit vor dem Holdout, Testfenster-Mittel; (K4) Zufalls-Suche mit gleicher Genom-Zahl wie die GA je Fold, 3 Wiederholungen, bestes nach derselben Training-Fitness; (K5) Zeitversatz-Kontrolle entfällt (Münzwurf deckt sie ab).
- **Bestanden** (gepoolte Testfenster F1–F3, GA-Auswahl) nur, wenn ALLE gelten: (1) mindestens 300 Trades, Mittel-R ≥ +0,05 und Wochen-Bootstrap einseitig p ≤ 0,01; (2) in mindestens 2 von 3 Testjahren Mittel-R > 0; (3) Mittel-R über dem 95. Perzentil der 100 Münzwurf-Seeds (gleiche Fenster), über dem 90. Perzentil von K3 und über dem Median von K4; (4) mit doppeltem Spread Mittel-R > 0; (5) kein Symbol gepoolt unter −0,05 R und mindestens 2 von 3 Symbolen > 0; (6) Deflated Sharpe ≥ 0,90 mit n_trials = Register + alle bewerteten Genome. Sonst **verworfen**; (1)–(3) ohne (4)–(6): **beobachten**.
- **Abschluss-Suche (nur Kandidat, kein Beleg):** zusätzlich eine GA (3 Seeds) über die ganze Zeit 2019-01-07 bis 2024-12-21; das beste Genom nach Plateau-Auswahl (Mittel der Nachbarn im Raster) wird als Kandidat für einen weiteren Vorwärtstest-Konto vorgeschlagen, mit der ehrlichen Kennzeichnung "im Training gewählt". Holdout bleibt dabei zu, außer alle Kriterien oben sind bestanden.
- Erwartung: **verworfen**. Gründe: H-GA1 (GA nicht besser als Zufalls-Suche), H-GA3 (Signal brutto ≈ 0, Kosten ≈ −0,11 R je Trade; Konten mit weniger Trades und weiteren Stops verlieren weniger, bleiben aber negativ). Chance auf "bestanden" unter 5 %, auf "beobachten" ca. 10 %. Abbruch: Kriterium (1) oder (3) nicht erfüllt.
- Mehrfachtest: jedes bewertete Genom (Größenordnung 10³) zählt in n_trials; ins Register kommen die 3 Fold-Auswahlen, K1 und eine Sammelzeile "Suchraum".
- **H-GA4b (USDJPY-Check, getrennt):** Anlass: H-GA3 zeigte nur beschreibend USDJPY brutto +0,066 R (Münzwurf +0,005); früherer Hinweis H-ID2c +0,064 R. Feste Regel, keine Optimierung: Cloud-Full (Standard) nur auf USDJPY. Test **nur auf der Nachperiode** 2024-12-22 bis 2026-12-30 (für diese Idee bisher nur im Gesamtwert über alle Symbole gesehen, nicht je Symbol). Aus dem H-GA3-Cache (Cloud-Full USDJPY und 100 Münzwurf-Seeds USDJPY). Bestanden (**brutto**, Signal-Vorteil) nur, wenn: n ≥ 150, Mittel-R brutto ≥ +0,05, Wochen-Bootstrap einseitig p ≤ 0,05, brutto über dem 95. Perzentil der 100 USDJPY-Münzwurf-Seeds (gleiche Fenster) und in beiden Hälften der Nachperiode brutto > 0. Zusätzlich berichtet: Netto-R (Papierkosten) und Netto-R bei halbem Spread. Netto-Vorteil bräuchte > +0,11 R brutto; erwartet wird **kein** Vorteil (Chance brutto unter 15 %, netto unter 3 %). 1 Versuch.
