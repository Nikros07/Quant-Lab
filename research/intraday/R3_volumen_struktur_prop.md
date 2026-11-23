# R3 – Volumen- und Marktstruktur-Werkzeuge für Intraday sowie Prop-Firm-Regeln

Stand der Recherche: 2026-11-05. Quellen wurden per Websuche und Abruf geprüft. Die Ergebnisse sind teils dünn: Viele Treffer sind Broker-, Vendor- und Blog-Seiten, nicht unabhängige Studien. Wo nichts Belastbares gefunden wurde, steht das ausdrücklich dabei.

Bewertungsskala: **[Beleg]** = akademische Studie oder unabhängig nachprüfbarer Test; **[Herstellerangabe]** = Aussage des Anbieters/Autors, nicht unabhängig geprüft; **[unbelegt]** = keine Quelle gefunden.

---

## Teil A – Volumen- und Marktstruktur-Werkzeuge (Intraday, 5–15 min, NAS100/US500/DAX/Gold)

### A0. Vorab: Tick-Volumen bei CFDs und Forex
- Spot-Forex und viele CFDs haben kein zentrales Volumen. Das angezeigte "Volumen" ist meist **Tick-Volumen** (Anzahl der Kursänderungen pro Bar), nicht gehandeltes Volumen. Ein 100-Dollar-Trade und ein 10-Mio-Trade zählen gleich viel.
- Folgen für VWAP: Der VWAP wird dann ein gewichteter Durchschnitt über Kursänderungen, nicht über Umsatz. Er ist broker- und feedspezifisch und nicht reproduzierbar gegenüber anderen Anbietern. Für Forex gibt es keinen kanonischen VWAP.
- Abhilfe: Bei DAX, NAS100 und US500 ggf. den VWAP des Futures (CME/Eurex, echtes Volumen) als Referenz nehmen, und den CFD-Kurs nur für die Ausführung. Für Gold: COMEX-Future-Volumen als Referenz.
- Quelle: [cTrader Volume-Indikatoren](https://ctrader.com/products/2524) (Beschreibung Tick-Volumen); [Eliteforextrading, Volume in Forex](https://eliteforextrading.pages.dev/volume-in-forex/) (Blog, [Herstellerangabe/Meinung]); [MQL5-Forum, Do you need volumes in Forex?](https://www.mql5.com/en/forum/406507/34400153) (Forum, anekdotisch, gegenteilige Meinung). Einig ist sich die Quellenlage nur darin, dass Tick-Volumen Aktivität grob abbildet, aber keinen Umsatz.

### A1. Session-VWAP und VWAP-Bänder (Standardabweichung)
- **Formel:** VWAP_t = Σ(Typischer Preis × Volumen) / Σ(Volumen), typischer Preis = (H+L+C)/3, kumulativ ab Session-Start. Bänder: VWAP ± k·σ, σ = gewichtete Standardabweichung des typischen Preises um den VWAP.
- **Nutzen intraday:** Referenzlevel für "fair" vs. "teuer/billig" und für die Ausführung großer Orders (Benchmark).
- **Belege:**
  - Berkowitz, Logue, Noser (1988), "The Total Cost of Transactions on the NYSE", *Journal of Finance* 43(1), S. 97–112, [Link](https://doi.org/10.1111/j.1540-6261.1988.tb02591.x). Die Studie nutzt den VWAP als Kosten-Benchmark für Ausführungen, nicht als Handelssignal. Quelle: [Wikipedia-Übersicht VWAP](https://en.wikipedia.org/wiki/Volume-weighted_average_price). (Hinweis: Eine Zuschreibung an "Berkowitz, Logue, Sitting" im Journal of Portfolio Management konnte ich nicht bestätigen; korrekt scheint Noser.)
  - Zarattini & Aziz (2023), "Volume Weighted Average Price (VWAP) – The Holy Grail for Day Trading Systems", SSRN 4631351. Regel: Long über VWAP, Short unter VWAP, QQQ 2018–09/2023. Autorenangabe: 671 % (QQQ), Sharpe 2,1, Max-DD 9,4 %. **[Herstellerangabe]**: Die Autoren nennen die Arbeit selbst explorativ. Ein Reproduktionsversuch (QuantConnect) setzt Slippage und Spread auf null; ein TradingView-Skript zum verwandten SPY-Papier fand deutlich kleinere Renditen und sehr niedrige Sharpe. Quellen: [Concretum-Übersicht](https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/), [Bearbull-Zusammenfassung](https://bearbulltraders.com/?p=2606339). Die SSRN-Version sollte vor Zitaten direkt geprüft werden.
- **Bänder:** Kein unabhängiger Beleg gefunden, dass ±1σ/±2σ-Bänder eine Mean-Reversion- oder Trend-Prognose liefern. **[unbelegt]**
- **Typische Fehler:**
  - Look-ahead: Bänder mit Schlusskurs der laufenden Bar berechnen oder Session-Reset falsch setzen (CME-Globex vs. RTH, DAX-Eröffnung 09:00 MEZ/08:00 CET etc.).
  - Bei CFDs mit Tick-Volumen (siehe A0) als "echtem" VWAP rechnen.
  - Bei Gewinnen am ersten Tagesdrittel Session-VWAP ohne Mindestdatenlänge bewerten (VWAP ist in der ersten Stunde instabil).
  - Ohne Spread/Slippage backtesten (genau der Fehler des Zarattini-Reproduktionsversuchs).

### A2. Anchored VWAP
- **Formel:** wie A1, aber Summation startet an einem festen Anker (z. B. Wochenhoch, Earnings, Vortages-Schluss, Session-Hoch).
- **Nutzen intraday:** Nach einem Ankerereignis Kostenbasis der Marktteilnehmer als Referenz.
- **Belege:** Keine unabhängige Studie gefunden. **[unbelegt]** Die Behauptung "Anchored VWAP zeigt die Kostenbasis" ist eine Plausibilitätsargumentation aus der Marktmikrostruktur, nicht getestet.
- **Typische Fehler:** Zu viele Anker auswählen, bis einer passt (Datenschnooping). Anker erst nach dem Ereignis wählen (Hindsight).

### A3. Volume Profile (POC, Value Area)
- **Definition:** POC = Preis mit dem meisten Volumen im Zeitraum; Value Area = Preisband um den POC mit 70 % des Volumens (Standardwert). Quellen: [Schwab](https://www.schwab.com/learn/story/richer-technical-view-analyzing-volume-by-price), [CQG Primer 2026](https://news.cqg.com/workspaces/2026/07/cqg-one-primer-volume-profile-study).
- **Nutzen intraday:** Support/Resistance-Level und "fair value"-Zone; Ausbruch aus der Value Area als Signal.
- **Belege:** Keine peer-reviewed Studie zu intraday-POC oder Value-Area-Verhalten gefunden. Die Suche ergab nur Broker-Doku und Indikator-Skripte. **[unbelegt]**. Die Market-Profile-Literatur (CBOT, Dalton) ist praxisbezogen, nicht getestet.
- **Typische Fehler:** Zeitraum/Bin-Größe nachträglich wählen, bis das Profil "passt"; Tick-Volumen als echtes Volumen behandeln (A0); POC als Magnet verkaufen, obwohl es nur eine Beschreibung ist.

### A4. Opening Range (15/30/60 Minuten)
- **Definition:** High/Low der ersten N Minuten nach Eröffnung; Ausbruch darüber/darunter als Signal.
- **Belege (stärkste Quelle im Bereich):**
  - Zarattini & Aziz (2023), "Can Day Trading Really Be Profitable?", SSRN 4416622 (Stand 10.04.2023). ORB 5-Minuten auf QQQ, 2016–2023. Angegeben: annualisiertes Alpha ~33 % nach Kommission. **[Herstellerangabe]** – Aziz betreibt eine Trading-Firma und einen Newsletter (Interessenkonflikt).
  - Zarattini, Barbon, Aziz (2024), "A Profitable Day Trading Strategy For The U.S. Equity Market", Swiss Finance Institute RP 24-98, SSRN 4729284. Aktien mit ungewöhnlich hohem Volumen ("Stocks in Play"), 2016–2023. **[Herstellerangabe]**, nur Zusammenfassung gelesen.
  - Zarattini, Barbon, Aziz (2024), "Beat the Market" (SPY), SSRN 4824172: Intraday-Momentum-Portfolio, Angabe 19,6 % p.a. netto, Sharpe 1,33, 2007–2024. **[Herstellerangabe]**
  - **Unabhängige Gegenprobe:** Ein MQL5-Blogbeitrag repliziert die ORB-Idee auf fünf Index-CFDs (NQ, SPX, Dow, DAX, FTSE), Zeitraum 2015–2026: Brutto reproduzierbar, netto nahe null. Nicht peer-reviewed, aber ein direkter Hinweis, dass die Kosten entscheiden. [MQL5-Blog](https://www.mql5.com/en/blogs/post/776235)
  - Eine QuantConnect-Replikation des Aktien-Papers gibt Sharpe 2,4 an; die Reproduktion wurde nicht gegen das Original geprüft. [QuantConnect](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/)
- **Nutzen intraday:** Die Idee ist die am besten dokumentierte der hier genannten; der Edge hängt an Kosten und Auswahl der Märkte/Aktien.
- **Typische Fehler:**
  - Opening-Range-Länge nach dem Backtest wählen (die Autoren selbst nennen 5 Minuten als bestes Ergebnis in einer Folgestudie – das ist Mehrfachtest-Gefahr).
  - Eröffnung in der falschen Zeitzone (US-Index-Future vs. Kassa-Eröffnung; DAX 09:00 CET vs. Xetra 09:00).
  - Ausbrüche ohne Kosten/Spread im Backtest (Gegenprobe oben).
  - Bei Gold/DAX: Eröffnung ist teilweise Lückenhandel; Gap-Bias sauber trennen.

### A5. Vortageshoch/-tief und Vortagesschluss (Prior Day H/L/C)
- **Definition:** Hoch, Tief, Schluss des letzten vollständigen Handelstages (bei Futures oft RTH-Schluss vs. Globex-Schluss – Definition festlegen!).
- **Belege:** Keine unabhängige Studie zu intraday-Reaktionen auf Vortagesniveaus gefunden. **[unbelegt]** Häufig als Support/Resistance genannt, Wirkung ist ungetestet.
- **Typische Fehler:** Uneinheitliche Sessiondefinition (RTH vs. 24h); Verwechslung von Tages-Schluss und Kerzenschluss der letzten 5-Min-Bar.

### A6. Pivot Points (Floor-Trader-Pivots)
- **Formel (Standard):** P = (H+L+C)/3; R1 = 2P−L; S1 = 2P−H; R2 = P+(H−L); S2 = P−(H−L) (Vortagesdaten).
- **Belege:**
  - Keine peer-reviewed Studie gefunden, die Vorhersagekraft auf S&P-Futures zeigt. [LuxAlgo Konzeptseite](https://www.luxalgo.com/library/concept/pivot-points.md) sagt, es gebe keine verlässliche öffentliche Evidenz für stabile Vorhersagekraft.
  - Ein Benzinga-Artikel: Trendfolge-Pivot-System auf Mini-S&P 15-min, Nettogewinn ~92 k$ bei ~13 k$ Max-DD. Einzel-Backtest, keine Out-of-Sample-Prüfung. [Benzinga](https://benzinga.com/z/36198959) **[Herstellerangabe/anekdotisch]**
  - Liberated Stock Trader testete Standard-Pivots auf Aktien (IBM, Amgen) und fand schwache Ergebnisse. [Liberated Stock Trader](https://www.liberatedstocktrader.com/pivot-points-in-stocks/) **[Blog, Einzelfall]**
- **Typische Fehler:** Pivot-Variante wechseln, bis das Ergebnis passt; Pivots als Signal statt als Referenzlevel behandeln; ohne Zufalls-Levels (gleiche Abstände um den Kurs) vergleichen.

### A7. Fair Value Gaps (FVG) und Order Blocks (ICT/Smart Money)
- **Definition (uneinheitlich):** FVG = 3-Kerzen-Lücke, bei der das Hoch der ersten Kerze unter dem Tief der dritten liegt (bullish) bzw. umgekehrt. Order Block = letzte Gegenkerze vor einem starken Impuls. Die Definitionen unterscheiden sich je nach Autor (z. B. "Imbalance", "Price Inefficiency").
- **Belege:** Keine peer-reviewed Studie gefunden. Die Suchergebnisse sind fast durchweg Vendor- und Blog-Seiten, die Backtests als Verkaufsargument nutzen. Ein Dev.to-Beispiel nennt 50 Iterationen und keine Out-of-Sample-Statistik. **[unbelegt]**
- **Hinweis:** Die Begriffe sind nicht standardisiert. Ob ein FVG "mitigiert" ist, hängt vom Autor ab. Ergebnisse sind daher nicht reproduzierbar, solange die Regeln nicht exakt festgelegt sind.
- **Typische Fehler:** Subjektive Definitionen (Mindestgröße, Mitigation), Überanpassung über viele Varianten, Verwechslung von Zeichnen im Nachhinein (Repainting) mit echtem Signal.

### A8. Session-Zeiten (London, New York, Mittagsflaute)
- **Zeiten (allgemeines Wissen, nicht quellengeprüft):** London-Eröffnung ca. 08:00 Londoner Zeit; US-Kassa 09:30 ET (=15:30 MEZ, Winterzeit: 15:30 MEZ, Sommerzeit 15:30 MESZ entspricht 09:30 ET nur bei gleicher Umstellung – beide Länder stellen nicht gleichzeitig um); CME-Futures-RTH 08:30–15:15 CT. Vor Gebrauch in der Plattform (Broker-Zeit) prüfen.
- **Belege:** Die ORB-Studien (A4) nutzen die US-Eröffnung als Anker; die Wirkung der Mittagsflaute ist nicht gesondert belegt gefunden. **[unbelegt]** als Wirkungsaussage.
- **Typische Fehler:** Feste UTC-Zeiten ohne Sommerzeit-Umstellung (2 Wochen/Jahr falsch, da USA und EU nicht gleichzeitig umstellen); Broker-Server-Zeit für Kerzen verwechseln.

### A-Fazit Teil A
- Stärkste Quelle: ORB (A4), aber mit deutlichem Interessenkonflikt der Autoren und einer negativen unabhängigen Replikation nach Kosten.
- VWAP (A1) hat einen Benchmark-Beleg (Kosten-Messung), keinen belegten Signal-Edge.
- Alles weitere (Volume Profile, Pivots, FVG/OB, Vortageslevels, Anchored VWAP): **kein unabhängiger Beleg gefunden**.
- Für Quant-Lab: Jedes Werkzeug vor Backtest als Hypothese in `docs/HYPOTHESEN.md` mit Kosten, Zufalls-Levels als Vergleich und Out-of-Sample-Fenster festlegen.

---

## Teil B – Prop-Firm-Regeln (Stand 2026-11-05, Quellen mit Datum)

**Vorbemerkung:** Die offiziellen Seiten waren nur teilweise abrufbar. Viele Angaben stammen aus Drittseiten, die sich widersprechen. Vor jeder Zahlung die Originalregeln prüfen. Unten steht pro Punkt, woher die Angabe stammt.

### B1. FTMO – offiziell geprüft (ftmo.com/en/trading-objectives/, Seite zuletzt aktualisiert laut Metadaten 2026-11-02)

| Regel | FTMO 1-Step | FTMO 2-Step | FTMO Instant |
|---|---|---|---|
| Max. Tagesverlust | 3 % | 5 % | 3 % |
| Max. Gesamtverlust | 10 % | 10 % | 10 % |
| Art des Gesamtverlusts | trailing (auf Basis höchstem EOD-Saldo, nie fallend), Update 00:00 CE(S)T | **statisch** (Startkapital −10 %) | trailing intraday (bei neuem Saldo-Hoch, nie fallend) |
| Gewinnziel | 10 % (nur Challenge) | 10 % Challenge, 5 % Verifizierung | nicht angegeben |
| Mindesthandelstage | nicht angegeben | 4 Tage je Phase | nicht angegeben |
| Konsistenz | bester Tag ≤ 50 % des Gesamtgewinns (Konten ab 12.10.2026); ältere: Best-Day-Regel ≤ 50 % der Gewinntage | nicht angegeben | bester Tag ≤ 30 % |

- Quelle: [FTMO Trading Objectives](https://ftmo.com/en/trading-objectives/) (abgerufen 2026-11-05).
- Tageslimit-Basis: 00:00 CE(S)T, Vortagssaldo. Ein Handelstag zählt, wenn mindestens eine Position eröffnet wurde.
- Wochenende/Overnight und News: **Diese Seite regelt es nicht.** Die [FTMO-FAQ](https://ftmo.com/en/faq/) (metadaten 2026-11-03) listet die Fragen, aber die Antworten waren im Abruf nicht enthalten. Drittquellen widersprechen sich (manche: Wochenendhalt erlaubt; andere: häufiger Disqualifikationsgrund). **Offen, muss direkt im FAQ geprüft werden.**
- News: Laut Drittquellen erlaubt; auf der offiziellen Seite nur Empfehlung zum Puffer bei High-Impact-News. [FTMO-Seite](https://ftmo.com/en/trading-objectives/)

### B2. Topstep – teils geprüft
- **Maximum Loss Limit (Combine/XFA):** trailing, auf Basis End-of-Day-Saldo; monitoring in Echtzeit (Realized + Unrealized, Liquidation bei Berührung). Stoppt beim Startsaldo ("locks permanently"). Quelle: [Topstep-Hilfeseite zum Max Loss Limit](https://help.topstep.com/en/articles/8284204-what-is-the-maximum-loss-limit) (Seite zeigt 2026-09-18; Abruf erfolgreich, aber nur der MLL-Teil geprüft). Zusatzquellen (Drittseiten): [Topstep-Übersicht bei Backtrex](https://backtrex.com/en/prop-firms/topstep).
- **Höhen laut Drittquellen:** MLL $2.000 (50K), $3.000 (100K), $4.500 (150K); Gewinnziel $3.000 / $6.000 / $9.000. Quelle: [Trader's Post Topstep-Guide](https://blog.traderspost.io/article/topstep-review).
- **Konsistenz:** Bester Tag ≤ 50 % des Gewinnziels (Drittquellen); eine Quelle nennt 55 %. [Proptradingvibes](https://proptradingvibes.com/blog/topstep-consistency-rule)
- **Tagesverlustlimit:** Quellen widersprechen (optional / keines im Combine / $1k–$3k). **Nicht verlässlich.**
- **Kontraktlimits (Drittquellen):** 5 Minis/50 Micros (50K), 10/100 (100K), 15/150 (150K). Ob die Limits mit dem Scaling-Plan steigen, widersprüchlich.
- **Wochenende/Nacht/News:** nicht geklärt (in den gefundenen Quellen nicht sauber belegt).

### B3. Apex Trader Funding – schwach belegt
- **Trailing-Drawdown:** Zwei Varianten: EOD (Schwelle einmal täglich um 16:59 ET aus EOD-Saldo) und Intraday (folgt unrealisierten Gewinnen). Apex-Aussage (über Drittseite zitiert): EOD-Schwelle wird einmal pro Handelstag am Schluss berechnet. Quellen: [Proptradingvibes EOD vs. Intraday](https://proptradingvibes.com/blog/apex-trader-funding-eod-vs-intraday), [Propfirm-Escape-Pod 2026](https://propfirm-escape-pod.pages.dev/blog/apex-trader-funding-review-2026). Die offizielle Hilfeseite war nicht abrufbar (403).
- **Konsistenz:** Meist 30 % (Auszahlungsphase); ob in der Evaluierung gilt, unklar.
- **Wochenende:** In allen gefundenen Quellen verboten. **Overnight:** je nach Kontotyp unterschiedlich widersprüchlich; mindestens ein Performance-Account-Guide sagt: Positionen bis 16:59 ET schließen.
- **EA/Automatisierung:** In einer Quelle untersagt. **Unklar, direkt prüfen.**
- Datum: Mehrere Quellen aus 2026 (Regelwerk "4.0" ab 01.03.2026 laut Drittquelle).

### B4. The5ers und FundedNext – nur Drittquellen, widersprüchlich
- **The5ers (Stand Quellen 2026):** Hyper Growth: 3 % Tages-/6 % Gesamt; High Stakes: 5 %/10 %; Bootcamp: 5 % Gesamt (Stufen). Wochenende und Overnight laut Drittquellen erlaubt; News erlaubt, aber kein Order-Eingriff von 2 min vor bis 2 min nach High-Impact-News. Quellen: [TradingFinder](https://tradingfinder.com/props/the-5ers/rules), [Lunefi](https://lunefi.com/blog/the5ers-rules).
- **FundedNext (Stand 2026):** Tageslimit 3–5 %, Max-DD 6–10 % je Modell; ein Konto 50K: 5 % täglich, 5 % statisch. News erlaubt. Konsistenz widersprüchlich. Quelle: [TradingAudit FundedNext 50K](https://tradingaudit.pages.dev/rules/fundednext/50k) (Aggregator, nicht offiziell).

### B5. Was folgt für Positionsgröße und Risiko pro Trade?
Aus den harten Zahlen (FTMO-Seite offiziell, Rest Drittquellen):
- **Tagesverlust 3 % (FTMO 1-Step/Instant):** Bei einem Risiko von 1 % pro Trade reichen 3 Fehltrades. Mit 0,5 % sind 6 nötig, bevor das Tageslimit greift. Ein Verlust von 0,25 % pro Trade lässt Raum für Slippage, Gebühren und Gaps.
- **Gesamt-Drawdown 10 %, trailing (FTMO 1-Step/Instant):** Bei 1 % pro Trade sind 10 verlierende Trades in Folge der Totalverlust. Der trailing Floor bewegt sich bei Gewinnen nach oben, was bei einem Gewinnrückschlag den Puffer schrumpfen lässt.
- **Statischer 10 % (FTMO 2-Step):** Der Puffer bleibt konstant, aber das Ziel 10 %/5 % muss in der Verifizierung erreicht werden.
- **Konsistenzregeln (30 %/50 %):** Erzwingen, dass Gewinne auf viele Tage verteilt sind. Ein einzelner starker Tag darf nicht zu viel des Gesamtgewinns sein. Das begrenzt das Risiko pro Tag, verlangsamt aber die Auszahlung.
- **Overnight/Wochenende:** Gaps (Index-Gaps am Montag, News über Nacht) können das Tageslimit ohne Stop-Ausführung sprengen. Solange die Wochenend-Regel nicht klar ist, keine Positionen über Nacht.
- **Empfehlung für Quant-Lab (nur als Rechenbeispiel, keine Anlageberatung):** Risiko 0,25–0,5 % pro Trade bei Intraday, Tagesstopp bei 1 % (Puffer zu 3 %), keine Positionen über Nacht/Wochenende, Gesamt-Drawdown-Puffer ständig berechnen (Floor-Abstand in %). Die genaue Grenze muss pro Firmenregel neu gerechnet werden.

---

## Die 3 wichtigsten Quellen
1. Zarattini, Barbon, Aziz (2024), "A Profitable Day Trading Strategy For The U.S. Equity Market", SSRN 4729284 – [Concretum-Übersicht](https://concretumgroup.com/a-profitable-day-trading-strategy-for-the-u-s-equity-market/) (Herstellerangabe, Original nicht gelesen).
2. Berkowitz, Logue, Noser (1988), "The Total Cost of Transactions on the NYSE", Journal of Finance 43(1) – [DOI](https://doi.org/10.1111/j.1540-6261.1988.tb02591.x).
3. FTMO, Trading Objectives (Stand 2026-11-02 laut Seite) – [ftmo.com/en/trading-objectives](https://ftmo.com/en/trading-objectives/).

## Offene Punkte
- FTMO-Wochenend-/News-/EA-Regeln direkt in der FAQ prüfen.
- Apex- und Topstep-Hilfeseiten konnten nicht vollständig abgerufen werden.
- ORB-Originalpapiere (SSRN) nicht im Volltext gelesen.
- Session-Zeiten vor Verwendung gegen die Broker-Zeitzone prüfen.
- Keine Entscheidung getroffen: Die Ergebnisse sind Recherche, kein Freigabe-Tor nach `docs/ROADMAP.md`.
