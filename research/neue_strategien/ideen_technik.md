# Neue Strategie-Ideen — Researcher "Technik" (H-NS1 bis H-NS14)

Stand 2026-12-02. Rein preisbasiert/technisch. Nicht gedoppelt: MA12-Korb, SMA-Ensemble, Vol-Targeting, Quartals-Rebalancing, Stops (Ratsche/Swing-Low/FVG), H-AA1–8, Trendmix, BTC-Zyklus, Makro-GA, VRP, Branchen-Saison, Absorptionsquote, Intraday Guide v5.
Gemeinsame Pflichtregeln für alle: Signal am Schluss t, Ausführung Eröffnung t+1, Kosten/Spread/Abgeltungssteuer, Zufalls-Einstieg (gleiche Marktzeit) + Buy&Hold als Vergleich, Walk-forward, Mehrfachtest-Korrektur (DSR/PBO). Eintrag in `docs/HYPOTHESEN.md` VOR dem Backtest. Keine Bewertung hier (macht der Reviewer).

### H-NS1 — Squeeze-Breakout (Bollinger in Keltner, "TTM Squeeze")
- Familie: Technik/Volatilität-Kompression
- Idee/Mechanismus: Niedrige Vol clustert und löst sich in Richtungsbewegung auf (Vol-Mean-Reversion). Wer in der Ruhe Short-Vol/Range-Handel fährt, wird beim Ausbruch ausgestoppt und treibt die Bewegung mit.
- Regel: Squeeze an, wenn BB(20,2.0) komplett innerhalb KC(20, 1.5×ATR20) für ≥6 Tage. Auslösung am ersten Tag t, an dem Squeeze endet UND Close > SMA20 UND Momentum (Close − Mittel(Donchian-Mitte, SMA20), linear regress 20) > 0 → Long zur Eröffnung t+1. Exit: Close < SMA20 oder 15 Tage Zeitstopp. Nur long.
- Daten: Yahoo-Tagesdaten ja (OHLC), Universum: 30–50 liquide ETFs/Large Caps.
- Erwartung & Abbruch: Erwartung gering positiv, Trefferquote ~45–50 %, wenige Signale/Jahr. Abbruch: Net-Sharpe nach Kosten < Zufalls-Einstieg + 1 Std.abw. oder OOS-Fenster 0 von 3 positiv.
- Hauptrisiko: Parameterwahl (6 Tage, 1.5 ATR); klassisches Einzelchart-Rezept, viele Fehlausbrüche.

### H-NS2 — NR7 / Inside-Day Range-Kontraktion mit Stop-Order-Einstieg
- Familie: Technik/Volatilität-Kompression (Crabel)
- Idee/Mechanismus: Engste Tagesspanne der letzten 7 Tage kündigt Expansion an; Kurs bricht aus eng gewordener Spanne, Stop-Orders anderer Teilnehmer beschleunigen.
- Regel: Tag t ist NR7 (High−Low kleinster der letzten 7) UND Inside-Day (High<High[t−1], Low>Low[t−1]). Am Folgetag t+1: Kauf-Stop bei High[t] (nur wenn Close[t] > SMA50). Mit Tagesdaten nur gefüllt, wenn High[t+1] > High[t]; Fill = max(Open[t+1], High[t]) + 1 Tick Slippage. Exit Close t+1 (oder t+3). Short-Spiegel optional unter SMA50.
- Daten: Tagesdaten reichen (Fill-Annahme konservativ modelliert); Intraday nur zur Prüfung der Fill-Reihenfolge.
- Erwartung & Abbruch: Kleiner, kurzlebiger Vorteil, bei Kosten wahrscheinlich null. Abbruch: Brutto-Erwartung/Trade < 2× Kosten.
- Hauptrisiko: Intraday-Reihenfolge (Stop und Gegenbewegung am selben Tag) im Tagesbacktest unsichtbar; Bias zu optimistisch.

### H-NS3 — Connors RSI(2) Mean-Reversion mit Cumulative-RSI und 200-Tage-Filter
- Familie: Technik/Mean-Reversion
- Idee/Mechanismus: Kurzfristige Überreaktion (Liquiditätsabfluss, Panik-Verkäufer) kehrt in Aufwärtstrends binnen Tagen zurück; Liquiditätsgeber werden entlohnt.
- Regel: Close > SMA200 UND Cum-RSI2 (RSI(2)[t]+RSI(2)[t−1]) < 35 → Long Eröffnung t+1. Exit: Close > SMA5 oder nach 10 Tagen. Kein Short. Universum: SPY, QQQ, IWM, EFA, DAX-ETF, Gold.
- Daten: Yahoo-Tagesdaten ja.
- Erwartung & Abbruch: Historisch (Connors) stark, aber nach 2015 stark erodiert, Markt-in-Markt-Zeit ~15 %. Erwartung: Sharpe pro Marktzeit gut, absolut kleine Rendite < Buy&Hold. Abbruch: OOS-Rendite pro Jahr < Cash-Zins + Kosten oder Ergebnis hängt an 2020/2022.
- Hauptrisiko: Sehr bekannt (Edge wegarbitriert); 2008/2020-Crashs erzeugen Klumpen-Verluste ohne Stop.

### H-NS4 — Gap-Fill: Abwärts-Gap in intaktem Trend (Open→Close)
- Familie: Technik/Mean-Reversion (Gap)
- Idee/Mechanismus: Übernacht-Gaps nach unten in Indizes entstehen durch dünnen Handel/Panikorders; Gap-Fill-Intraday-Rückläufer. Verlierer: Panik-Verkäufer zur Eröffnung.
- Regel: Gap% = Open[t+1]/Close[t] − 1 (Entscheidung erst bei Eröffnung, daher Handel zur Eröffnung t+1 zulässig, da Gap erst dort bekannt – Signal darf nur Open[t+1] nutzen, nichts später). Bedingung: Close[t] > SMA100 UND −1.5 % < Gap < −0.4 %·(ATR14/Close). Kauf zur Eröffnung, Verkauf zum Schluss t+1. Variante B: Exit bei Gap-Fill (Intraday).
- Daten: Tagesdaten für Open→Close ja; Gap-Fill-Variante braucht High (ja).
- Erwartung & Abbruch: Erwartung gering; Index-Gaps füllen oft, aber Kosten/Slippage zur Eröffnung fressen vieles. Abbruch: Netto-Erwartung/Trade < 0 oder < Zufalls-Open→Close-Trade.
- Hauptrisiko: Eröffnungskurs ist schlecht handelbar (Slippage); Look-ahead-Falle beim Gap-Vorzeichen (nur Open[t+1], nie High/Low t+1 im Signal).

### H-NS5 — IBS (Internal Bar Strength) + Bollinger-Unterband
- Familie: Technik/Mean-Reversion
- Idee/Mechanismus: Schluss nahe Tagestief (IBS = (C−L)/(H−L) < 0.2) in Aktien-ETFs prallt kurzfristig zurück (Short-Term-Reversal, Liquiditätsprämie).
- Regel: IBS[t] < 0.2 UND Close[t] < BB-Unterband(20,2) UND Close > SMA200 → Long Eröffnung t+1; Exit bei IBS > 0.7 oder 5 Tage. Kein Hebel, ≤1 Position je ETF.
- Daten: Tagesdaten ja.
- Erwartung & Abbruch: Mini-Edge für Index-ETFs, schwächer bei Einzelaktien. Abbruch: DSR < 0.95 über alle probierten Schwellen (0.1/0.2/0.3).
- Hauptrisiko: Schwellenmining; kaum Unterschied zu H-NS3 (Korrelation prüfen, nur als eigenständig werten, wenn Korrelation < 0.6).

### H-NS6 — Donchian-Breakout nur mit Volumen- und Kompressionsbestätigung
- Familie: Technik/Breakout
- Idee/Mechanismus: Echte Ausbrüche brauchen Teilnahme (Volumen) und vorherige Enge; Fehlausbrüche ohne Volumen sind Falle für Momentum-Jäger.
- Regel: Close[t] > höchster Close der letzten 55 Tage UND Volumen[t] > 1.5×Ø60 UND ATR14/ATR100 < 0.9 (kurz vor Ausbruch ruhig) → Long Eröffnung t+1. Exit: Close < tiefster Close 20 Tage. Positionsgröße 1 %-Risiko an ATR (nur Backtest-Sizing).
- Daten: Yahoo-Tagesdaten inkl. Volumen ja (nur Aktien/ETFs, kein FX).
- Erwartung & Abbruch: Trendfolge-Charakter, Gewinn aus wenigen großen Trades; Erwartung wie Turtle: positiv aber nach Steuer ≤ Buy&Hold. Abbruch: Kein Gewinn vs. Variante OHNE Volumen/Kompressionsfilter (dann Filter wertlos) oder Top-3-Trades > 60 % des Gewinns.
- Hauptrisiko: Überlappung mit schon widerlegten Trend-Ensembles; Filter-Kombinatorik (Mehrfachtest).

### H-NS7 — Opening-Range-Breakout (30 Min) mit Tageszeit-Exit
- Familie: Technik/Breakout/Tageszeit
- Idee/Mechanismus: Erste 30 Minuten setzen Tagesrahmen; Ausbruch zeigt Richtung institutioneller Orders (Zeitzonen-Überlappung, Eröffnungs-Imbalance). Verlierer: Gegenpositionierte Dip-Käufer.
- Regel: OR = High/Low 09:30–10:00 ET. Erster 5-Min-Close über OR-High (nur wenn Gap-Richtung ≥ 0 und OR-Breite < 0.6×ATR14) → Long zur nächsten 5-Min-Eröffnung; Stop an OR-Low, Ziel 1.5×OR-Breite, spätestens Exit 15:55 ET. Short-Spiegel. Max 1 Trade/Tag.
- Daten: Intraday ja nötig (5-Min SPY/QQQ; Yahoo nur 60 Tage → Alpaca Free/Polygon-Free o. ä. prüfen, sonst nicht prüfbar).
- Erwartung & Abbruch: Studien (Zarattini 2024) berichten Vorteil in QQQ/SPY, vor Kosten; bei 5-Min-Fills und Spread eher dünn. Abbruch: Netto-Erwartung/Trade ≤ 0 bei realistischem Spread 1 Cent + Slippage, oder Ergebnis schlechter als zufällige Tageszeit-Einstiege.
- Hauptrisiko: Datenbasis kurz; Intraday-Backtest-Fantasie (Fills im Gap); Nähe zu Intraday Guide v5 (hier bewusst ohne dessen Regeln).

### H-NS8 — Anchored VWAP vom Swing-Tief: Pullback-Kauf im Aufwärtstrend
- Familie: Technik/Volumen/VWAP
- Idee/Mechanismus: VWAP seit einem Wendepunkt = durchschnittlicher Einstand aller Käufer seit dem Tief; Rücksetzer dorthin trifft auf Break-even-Käufer und Nachkäufer (Kostenbasis-Magnet).
- Regel: Anker = Tag des tiefsten Close der letzten 60 Tage (Rolling, nur mit Daten ≤ t). AVWAP[t] = Σ(TP·V)/ΣV seit Anker (TP=(H+L+C)/3). Long Eröffnung t+1, wenn Close[t] > AVWAP, Low[t] ≤ AVWAP×1.005 und Close[t] > Open[t] (Berührung + Bestätigung). Exit: Close < AVWAP×0.98 oder 20 Tage.
- Daten: Tagesdaten + Volumen ja (Näherung, echter VWAP intraday besser).
- Erwartung & Abbruch: Skeptisch; Wirkung läuft wohl über Trend, nicht über AVWAP. Abbruch: Kein Mehrwert gegenüber "Kauf bei Berührung SMA50" mit gleichem Haltezeitraum.
- Hauptrisiko: Anker-Definition ist flexibel (Überanpassung); Tages-OHLC verzerrt VWAP.

### H-NS9 — Volumen-Kapitulation (Climax-Umkehr)
- Familie: Technik/Volumen/Candlestick
- Idee/Mechanismus: Extremes Volumen bei breiter Abwärts-Kerze mit Schluss weit weg vom Tief = Zwangsverkäufe (Margin-Calls, Panik) erschöpft; Liquiditätsgeber erhalten Prämie.
- Regel: Volumen[t] > 3×Ø50 UND (High−Low)[t] > 2×ATR14 UND Close[t] < Close[t−1] UND Close[t] liegt im obersten 40 % der Kerze (Rejektions-Docht) UND Close > 0.8×SMA200 → Long Eröffnung t+1, Exit nach 5 Tagen oder Close > SMA10.
- Daten: Tagesdaten + Volumen ja; Universum große ETFs/Large Caps (S&P-Mitglieder).
- Erwartung & Abbruch: Wenige Signale (<5/Jahr/Markt) → statistisch dünn. Abbruch: < 60 Trades gesamt oder Konfidenzintervall der Mittelrendite enthält 0 (Bootstrap über Ereignisse).
- Hauptrisiko: Stichprobe winzig; Cluster in Krisen (2008/2020/2022) = faktisch 3 Ereignisse.

### H-NS10 — Key-Reversal / Outside-Day an 20-Tage-Tief (Candlestick-Struktur)
- Familie: Technik/Candlestick
- Idee/Mechanismus: Outside-Day mit neuem 20-Tage-Tief und Schluss über Vortags-Hoch = Verkäufer wurden vollständig absorbiert (Stopps unterhalb gezogen, Käufer-Überschuss).
- Regel: Low[t] < min(Low[t−20…t−1]) UND Close[t] > High[t−1] UND Close[t] > Open[t] → Long Eröffnung t+1; Stop: Low[t]−0.1×ATR14 (Schlusskurs-Basis, Exit Eröffnung); Ziel 3 Tage oder Close > SMA10.
- Daten: Tagesdaten ja.
- Erwartung & Abbruch: Verwandt mit schon widerlegtem H-AA4 (Stop-Hunt-Fade, aber dort anders getriggert); Erwartung ≈ 0. Abbruch: Korrelation der Signale mit H-AA4-Ereignissen > 0.5 → verwerfen als Doppel; sonst Netto ≤ Zufall.
- Hauptrisiko: Pattern-Mining-Falle (hunderte Candlestick-Muster, Gewinner = Zufall); nur dieses eine Muster vorab registriert.

### H-NS11 — Multi-Timeframe: Wochen-Supertrend-Filter + Tages-Pullback
- Familie: Technik/Multi-Timeframe/Supertrend
- Idee/Mechanismus: Höherer Zeitrahmen definiert Richtung, niedriger den Einstieg; Käufer von Rücksetzern im Wochentrend zahlen niedrigeren Preis als Ausbruchsjäger.
- Regel: Wochenkerzen (Freitag-Close). Supertrend(10, 3×ATR) auf Wochenbasis = long, ab Folgewoche gültig (nur abgeschlossene Wochen!). Tages-Einstieg: Close[t] < tiefster Close der letzten 5 Tage (5d-Tief) UND Wochen-Supertrend long → Long Eröffnung t+1. Exit: Close > höchster Close 5 Tage oder Wochen-Supertrend dreht (am Freitag-Close).
- Daten: Tagesdaten ja; Wochen aus Tagen aggregiert (kein Look-ahead: aktuelle unfertige Woche nicht verwenden).
- Erwartung & Abbruch: Erwartung ähnlich H-NS3, geringe Zusatz-Info. Abbruch: Kein Vorteil gegenüber "5d-Tief + SMA200-Filter".
- Hauptrisiko: Wochen-Aggregation mit unfertigem Wochenwert = Look-ahead-Klassiker (Kausalitätstest zwingend); Supertrend-Parameter.

### H-NS12 — Intermarket: Kredit führt Aktien (HYG/IEF-Verhältnis)
- Familie: Technik/Intermarket (Lead/Lag)
- Idee/Mechanismus: Kreditmarkt (High Yield) reagiert auf Risikoappetit früher/informierter als Aktien (Informationsverarbeitung in Anleihen); Divergenz Credit schwach / Aktien stark ist Warnung.
- Regel: Ratio R = HYG/IEF (Adj Close). Signal an Tag t: Close_SPY > SMA50_SPY UND R < SMA50_R × 0.99 UND R[t] < min(R[t−20…t−1]) → Risiko aus (Cash/kurzlaufende Anleihe ab Eröffnung t+1); zurück zu SPY, wenn R > SMA20_R ODER 30 Tage. Sonst SPY halten.
- Daten: Yahoo-Tagesdaten ja (HYG ab 2007, IEF ab 2002); Zeitraum nur ~19 Jahre.
- Erwartung & Abbruch: Mögliche Drawdown-Reduktion, Rendite eher ≤ Buy&Hold (dann nur Erfolgsfall 2). Abbruch: MaxDD-Reduktion < 30 % rel. oder Rendite-Verlust > 1.5 Pp./Jahr nach Steuer; dann kein Nutzen vs. MA12-Korb.
- Hauptrisiko: Wenig unabhängige Ereignisse (2008 vor HYG-Beginn, 2011/2015/2018/2020/2022); Dividendenzahlung der ETFs → Adj Close nutzen.

### H-NS13 — Market Profile: 80%-Value-Area-Regel
- Familie: Technik/Market-Profile
- Idee/Mechanismus: Öffnet der Kurs außerhalb der Value Area (70 % des Volumens) des Vortags und kehrt hinein zurück (2 aufeinanderfolgende 30-Min-Perioden), erreicht er mit hoher Wahrscheinlichkeit die gegenüberliegende Kante (Dalton). Mechanismus: Auktion wird von Neuentdeckungsprozess abgelehnt, Fehlausbruch-Händler erzwingen Rückweg.
- Regel: VA der Vortagssitzung aus 30-Min-Bars (TPO/Volumen, 70 %). Kurs eröffnet < VAL (oder > VAH); 2 aufeinanderfolgende 30-Min-Closes innerhalb der VA → Einstieg zur nächsten Bar-Eröffnung Richtung Gegenkante; Stop 1 Tick außerhalb des Tageslimits; Ziel Gegenkante, Exit spätestens Sitzungsende.
- Daten: Intraday nötig (30-Min oder feiner, S&P-500-ETF/ES). Mit reinen Tagesdaten nicht prüfbar.
- Erwartung & Abbruch: Behauptete Trefferquote ~70–80 % ist ohne Backtest unglaubwürdig; wahrscheinlich Kosten/Asymmetrie-Problem. Abbruch: Trefferquote < 60 % oder Netto-Erwartung ≤ 0, oder nicht reproduzierbar auf frischem Zeitraum.
- Hauptrisiko: Definition (TPO vs. Volumen-Profil, 70 %-Berechnung) uneinheitlich; Datenbeschaffung gratis schwierig.

### H-NS14 — Ichimoku-Kumo-Breakout mit Chikou-Bestätigung (Tages- und Wochenbasis)
- Familie: Technik/Ichimoku
- Idee/Mechanismus: Ichimoku bündelt Trend + Gleichgewichtsmarken in einem Regelwerk (9/26/52); Kumo-Ausbruch nach langer Seitwärtsphase markiert Trendwechsel; Verlierer: Mean-Reversion-Spieler in der Wolke.
- Regel: Tenkan=(H9+L9)/2, Kijun=(H26+L26)/2, SpanA=(Tenkan+Kijun)/2 um 26 Tage nach VORNE verschoben (in t nur die Werte nutzen, die in t bereits bekannt sind, d.h. die Wolke über t = Berechnung aus t−26), SpanB=(H52+L52)/2 analog, Chikou = Close[t] verglichen mit Close[t−26]. Long Eröffnung t+1: Close[t] > Wolken-Oberkante(t) (zuvor ≤) UND Tenkan > Kijun UND Close[t] > Close[t−26]. Exit: Close < Kijun oder Wolken-Unterkante.
- Daten: Tagesdaten ja; Wochenvariante ebenfalls.
- Erwartung & Abbruch: Wohl ≈ langsamer Trendfilter, kein Zusatznutzen gegenüber MA12 (Gefahr: Doppel der Trend-Ensemble-Befunde). Abbruch: Entscheidungskorrelation zum MA12-Korb > 0.8 oder kein DSR-signifikanter Zugewinn.
- Hauptrisiko: Shift-Fehler (Vorlauf der Wolke = Look-ahead-Klassiker); Parameter 9/26/52 für FX/Japan-Wochenmärkte gewachsen, nicht für 5-Tage-Börse.

## Fazit
Fast alle 14 sind bekannte Retail-Muster mit geschwundenem oder fehlendem Edge; realistischer Ertrag ist Negativbefund plus ggf. Mean-Reversion (NS3/NS5) als geringer Marktzeit-Baustein und NS12 als Drawdown-Schutz (Erfolgsfall 2).
Priorität für saubere Tests: erst Tagesdaten-fähige (NS1–6, 8–12, 14), Intraday-Ideen (NS7, NS13) nur bei verfügbarer gratis Datenquelle; Look-ahead-Fallen (NS4, NS11, NS14) mit Kausalitätstest absichern.
