# R4 - Was sagt die Wissenschaft zur Intraday-Vorhersagbarkeit?

Stand: 2026-11-05. Recherche per Websuche. Alle Zahlen stammen aus den genannten Quellen; wo eine Zahl nicht verifiziert werden konnte, steht "nicht verifiziert" oder sie fehlt.

**Kennzeichnung:**
- [NETTO-JA] = Zahl wird in der Quelle nach Kosten ausgewiesen
- [BRUTTO] = nur vor Kosten oder Kosten unklar
- [NICHT GEPRUEFT] = nur aus Abstract/Sekundaerquelle, Volltext nicht gelesen

---

## 1. Opening-Range-Breakout (ORB)

### 1a. Zarattini & Aziz (2023), "Can Day Trading Really Be Profitable?"
- **Quelle:** SSRN 4416622, https://papers.ssrn.com/abstract=4416622 (April 2023)
- **Daten/Zeitraum:** QQQ und TQQQ, 01.01.2016 bis 17.02.2023 (5-Minuten-Daten)
- **Regel:** 5-Minuten-Opening-Range-Ausbruch; Positionsgroesse bis 4x Hebel; Kosten nur Kommission 0,0005 USD/Aktie, kein Spread, kein Slippage
- **Zahlen:** Die Quellen widersprechen sich. Eine Sekundaerquelle nennt fuer TQQQ 1.484 % Gesamtrendite gegenueber 169 % fuer QQQ, eine andere beschreibt 169 % als annualisiert. Beides nicht verifiziert. Trefferquote und Sharpe konnten nicht gefunden werden und werden hier nicht angegeben.
- **Ergebnis nach Kosten:** [BRUTTO] Die Autoren selbst testen ohne Spread/Slippage. Der Befund "deutlich besser als passiv" gilt nur fuer diese Kostenannahme.
- **Kritik/Grenzen:** Beide Autoren vermarkten Trading-Ausbildung und Strategien (Interessenkonflikt). Die Periode enthaelt zwei Baerenmaerkte und Phasen erhoehter Volatilitaet. Keine Out-of-Sample-Periode.

### 1b. Replikation der ORB-Regel auf fuenf Indizes (Blog, kein Peer-Review)
- **Quelle:** https://www.mql5.com/en/blogs/post/776235 (Einzelautor, Index-CFDs, nicht QQQ)
- **Daten:** NQ, SPX, Dow, DAX, FTSE; Januar 2015 bis Juni 2026; ca. 2.900 Handelstage je Markt; Regel unveraendert, keine Parametersuche
- **Brutto (vor Spread/Slippage):** NQ +0,131 R (t 2,9), SPX +0,119 R (t 2,4), DAX +0,116 R (t 2,4), Dow +0,048 R (t 1,1), FTSE +0,050 R (t 1,1). Trefferquote ca. 20-23 %.
- **Netto:** NQ +0,002 R (t 0,0); SPX -0,081 R (t -1,6); Dow -0,081 R (t -1,9); DAX -0,038 R (t -0,8); FTSE -0,079 R (t -1,8). Zitat des Autors: "Net of costs no market is distinguishable from zero and four of five are negative."
- **Zeitabschnitte:** 2015-2017 negativ in allen Maerkten; out of sample 2021-2026 bestenfalls +0,06 R (NQ).
- **Kritik/Grenzen:** Ein Replikator, CFDs statt ETF/Future, Kosten als Anteil des Initialrisikos. Kein Peer-Review. Futures mit reiner Kommission wurden nicht getestet.

---

## 2. Intraday-Momentum (Erste Halbe Stunde -> Letzte Halbe Stunde)

### 2a. Gao, Han, Li & Zhou (2018), "Market Intraday Momentum"
- **Quelle:** Journal of Financial Economics 129(2), 2018, S. 394-414. https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
- **Daten/Zeitraum:** Hochfrequenz-Daten eines S&P-500-ETF (SPY), 02.02.1993 bis 31.12.2013 laut Arbeitsversion (eine aeltere Version nennt 1999-2012; Abweichung nicht geklaert)
- **Regel:** Rendite der ersten halben Stunde (ab Vortagesschluss) sagt Rendite der letzten halben Stunde vorher; Long/Short-Positionierung in der letzten halben Stunde je nach Vorzeichen
- **Zahlen:** Vorhersage-R2 = 1,6 %. Die Staerke steigt mit Volatilitaet und Volumen. Die Autoren berichten, das Muster bleibe nach "angemessenen" Transaktionskosten bestehen und gelte auch fuer zehn weitere aktiv gehandelte US-ETFs. Eine aeltere Entwurfsversion nennt fuer SPY (1999-2012) eine Brutto-Annualrendite von 6,3 % (Halte-Strategie in letzter halber Stunde bei positivem Ruecklauf) gegenueber -0,5 % fuer Halten in allen letzten halben Stunden. Sharpe-Werte konnten nicht verifiziert werden.
- **Replikation:** Eine QuantConnect-Replikation findet im Backtest und in der Erholung nach dem Crash 2020 einen niedrigeren Sharpe als der S&P-500-Benchmark.
- **Kritik/Grenzen:** Der Effekt ist statistisch vorhanden, aber klein (R2 1,6 %). Ob er nach realistischen Kosten fuer 3-4-Stunden-Haltedauer Gewinn bringt, berichtet das Papier nur in Teilen. Der Zeitraum endet 2013.

### 2b. Zarattini, Aziz & Barbon (2024), "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)"
- **Quelle:** SSRN 4824172; SFI Research Paper 24-97, https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy
- **Daten/Zeitraum:** SPY, 2007 bis Anfang 2024 (In-Sample)
- **Regel:** Trend-Einstieg bei Anzeichen von Nachfrage-/Angebotsungleichgewicht im Intraday-Kurs, dynamische Trailing-Stops, Ausrichtung an VWAP laut Sekundaerquelle (nicht im Abstract verifiziert)
- **Zahlen (laut Abstract/Arbeitspapier):** 1.985 % Gesamtrendite NETTO, 19,6 % annualisiert, Sharpe 1,33. [NETTO-JA laut Abstract, NICHT GEPRUEFT am Volltext]
- **Sekundaerquelle CXO Advisory:** Max. Drawdown -25 % (Mai 2007 bis Apr 2024, angenommene Friktionen). Nicht verifiziert.
- **Kritik/Grenzen:** Autoren betreiben Trading-Ausbildung (Interessenkonflikt). In-Sample-Backtest. Ein TradingView-Skript, das die Regel nachbauen will, berichtet deutlich schlechtere Ergebnisse als das Papier (kleinere Renditen, sehr niedriger Sharpe); nicht unabhaengig geprueft.

---

## 3. Tageszeit-Effekte (U-Form)

- **Quelle (Ueberblick):** Literatur zur U-foermigen Volatilitaet und Volumen, z. B. arXiv:1009.4785 "Individual and collective stock dynamics: intra-day seasonalities", https://arxiv.org/pdf/1009.4785
- **Befund:** Volatilitaet und Volumen sind nach Eroeffnung hoch, fallen bis zur Mittagszeit und steigen zum Schluss wieder. Maerkte mit Mittagspause zeigen doppelte U-Form (Hongkong, Malaysia laut Sekundaerquellen).
- **Ausnahmen:** Fuer den deutschen Blue-Chip-Index (DAX) fand eine Studie beim Volumen eine L-Form und bei der Volatilitaet zwei Buckel um 14:30 und 15:30 CET (Quelle nicht vollstaendig gelesen). Zentral- und Osteuropa: Volatilitaet eher L-foermig.
- **Relevanz fuer 3-4-h-Haltedauer:** Die U-Form ist deskriptiv. Sie sagt Volatilitaet voraus, nicht die Richtung. Keine Sharpe- oder Kostenzahlen gefunden.

---

## 4. VWAP-basierte Strategien

- **Befund:** Keine peer-reviewte Studie gefunden, die VWAP-Strategien auf S&P-500-Futures (ES) mit Kosten testet.
- **Zarattini/Aziz/Barbon (VWAP-Arbeit, QQQ/TQQQ, 2018-2023):** Long ueber VWAP, Short unter VWAP. Sekundaerquelle nennt 25.000 USD -> 192.656 USD, netto nach Kommission (nicht verifiziert). Test auf Nasdaq-100-ETFs, nicht auf Futures.
- **Praxis:** Ein Broker-Leitfaden nennt VWAP als gaengige Referenz fuer ES/MES, ohne Studie. VWAP gilt in illiquiden Maerkten als weniger zuverlaessig.
- **Ausfuehrungs-VWAP** (Benchmark fuer Algorithmen) wurde nicht untersucht.

---

## 5. Profitabilitaet von Daytradern (Empirie)

### 5a. Barber, Lee, Liu & Odean (2014), Taiwan
- **Quelle:** "The Cross-section of Speculator Skill: Evidence from Day Trading", Journal of Financial Markets 18 (2014), S. 1-24. https://econpapers.repec.org/RePEc:eee:finmar:v:18:y:2014:i:c:p:1-24
- **Daten:** Taiwan, 1992-2006, vollstaendige Transaktionsdaten
- **Zahlen:** Top-500-Trader (nach Vorjahresrendite) erzielen im Folgejahr taeglich 61,3 bp brutto bzw. 37,9 bp NETTO. Bottom-Gruppe: -11,5 bp brutto, -28,9 bp netto. Weniger als 1 % der Daytrader erzielen verlaesslich positive Netto-Alpha. [NETTO-JA]
- **Hinweis:** Eine Arbeitsversion nennt niedrigere Netto-Werte fuer die Top-Gruppe (28,1 bp); Ursache nicht geklaert. Vor Zitierung das Journal-Paper pruefen.

### 5b. Barber, Lee, Liu & Odean (Arbeitsversion, spaeter Zhang als Co-Autor: "Learning, Fast or Slow", RAPS 2020)
- **Quelle:** https://faculty.haas.berkeley.edu/odean/papers/day%20traders/day%20trading%20and%20learning%20110217.pdf ; RAPS 10(1), 2020, S. 61-93
- **Befund:** Aggregierte Daytrader-Performance negativ; 74 % des Daytrading-Volumens stammt von Tradern mit Verlusthistorie. Unprofitable Trader verlassen den Markt eher, aber langsam. Keine Evidenz fuer rationales Lernen.
- **Grenzen:** Volltext nicht gelesen; genaue Zahlen gegen Veroeffentlichung pruefen.

### 5c. Chague, De-Losso & Giovannetti (2019), "Day Trading for a Living?"
- **Quelle:** SSRN 3423101; FGV EESP TD 525; USP WP 2019_47. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3423101 (Volltext-PDF bei USP lieferte 403, nicht gelesen)
- **Daten:** Brasilien, Regulierungsdaten CVM; 19.646 Personen, die erstmals 2013-2015 Mini-Ibovespa-Futures daytraden
- **Zahlen (Anteil mit positivem Nettogewinn nach Aktivitaetsdauer):** 1 Tag: 29,8 %; 2-50 Tage: 15,5 %; 51-100: 8,9 %; 101-200: 6,8 %; 201-300: 5,4 %; >300 Tage: 3,0 %. Von den Dauer-Tradern (>300 Tage) verlieren 97 %. Nur 1,1 % verdienen mehr als den brasilianischen Mindestlohn. [NETTO-JA, da Nettogewinn]
- **Grenzen:** Arbeitspapier; Kursbewegungs-Vorhersage wird nicht getestet, nur Teilnehmer-Ergebnisse.

---

## 6. Kosten und Slippage

- **Befund:** Der staerkste Kritikpunkt in allen Quellen oben. Die ORB-Replikation (1b) zeigt: Brutto +0,12 bis +0,13 R, netto um null bis negativ, wobei Spread und Slippage als Anteil des Initialrisikos angesetzt wurden.
- **Zarattini/Aziz 2023 (1a)** rechnet ohne Spread und Slippage. Die Brutto-Ergebnisse sind daher fuer einen Kosten-Vergleich nicht belastbar.
- **Gao et al. (2a)** behaupten Robustheit nach "angemessenen" Kosten, ohne im Abstract konkrete Zahlen zu nennen.
- **Barber et al. (5a)** zeigen die Spanne brutto/netto: Gebuehren allein kosten beim Taiwan-Sample etwa 23 bp taeglich (61,3 -> 37,9 bp). Das ist fuer eine Haltedauer von Stunden relevant.

---

## Fazit (aus den Quellen, keine Handelsempfehlung)

1. Der Intraday-Momentum-Effekt (Gao et al.) ist statistisch nachweisbar, aber klein.
2. Die ORB-Ergebnisse von Zarattini/Aziz sind in der einzigen unabhaengigen Replikation netto nicht von null unterscheidbar.
3. Die Daten zu Daytradern (Taiwan, Brasilien) zeigen: nur sehr wenige Trader sind netto profitabel; Verluste sind die Regel.
4. Fuer 3-4-Stunden-Haltedauer fehlen Studien mit Netto-Zahlen auf S&P-500-Futures. Eine Studie mit genau dieser Konfiguration wurde nicht gefunden.
5. Die Arbeiten der Zarattini-Gruppe stammen von Anbietern von Trading-Kursen; ihre Zahlen sind In-Sample-Backtests.

## Hauptquellen (Top 3)
1. Gao, Han, Li & Zhou (2018), JFE 129(2): https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
2. Replikation ORB auf fuenf Indizes, netto: https://www.mql5.com/en/blogs/post/776235
3. Chague, De-Losso & Giovannetti (2019), "Day Trading for a Living?": https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3423101

## Weitere Quellen
- Zarattini & Aziz (2023), SSRN 4416622: https://papers.ssrn.com/abstract=4416622
- Zarattini, Aziz & Barbon (2024), SFI 24-97: https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy
- Barber, Lee, Liu & Odean (2014), JFM 18: https://econpapers.repec.org/RePEc:eee:finmar:v:18:y:2014:i:c:p:1-24
- Barber et al. / Zhang (2020), RAPS 10(1): https://faculty.haas.berkeley.edu/odean/papers/day%20traders/day%20trading%20and%20learning%20110217.pdf
- arXiv:1009.4785 (Intraday-Saisonalitaet): https://arxiv.org/pdf/1009.4785

## Offene Punkte
- Volltext-PDFs (SSRN, JFE) nicht gelesen; Sharpe- und Trefferquoten der ORB-Arbeit (1a) und von Gao et al. nicht verifiziert.
- Kein Paper zu VWAP auf ES-Futures mit Kosten gefunden.
