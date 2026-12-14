# Freigabe-Checkliste: Trendfilter MA12 vor echtem Geld (Phase 7)

**Nick entscheidet über echtes Geld. Claude gibt keine Freigabe und keine Anlageberatung.** Diese Liste zeigt nur, was belegt ist und was fehlt.

Stand 2026-11-24. Gilt für den Korb `base1x` (17 Märkte, Monats-MA12, ohne Hebel) und den Einzelmarkt US500 (MT5-EA `TrendFilter_MA12_v3.mq5`, v3.10).

Vorlage: `Nick\1. Projects\MT5-Master-Strategy\04-Validierung-Vor-Live-Schaltung.md` (Pflicht-Checkliste für den Prop-Firm-EA). Jeder Punkt der Vorlage steht unten als Punkt 1.1 bis 5.2, danach folgen Punkte aus ROADMAP Phase 7 und STRATEGIE-TRENDFILTER "Vor echtem Geld".

## Kurzfazit

23 Punkte: **4 erfüllt, 10 teilweise, 5 offen, 3 entfallen, 1 nicht bestanden (6.8).** Neu gezählt 2026-12-09; vorher 4/11/5/3, Punkt 6.8 stand noch als „teilweise“.

- Die Forschung ist weit: Der Verlustvorteil gegenüber Buy&Hold ist mehrfach belegt. Ein Renditevorteil ist nicht belegt.
- Das Ziel "höchstens etwa 20 % Verlust" (Nick, 2026-10-23) ist weder für den Korb noch für US500 sicher einzuhalten.
- Es fehlen vor allem: Demo-Betrieb (Phase 6 nicht gestartet), Brokerwahl und Broker-Kosten, Steuerfall, Verlustgrenze und Not-Aus, Nicks ausdrückliches Ja.

Statuswörter: **erfüllt** = Prüfung gemacht und Kriterium belegt. **teilweise** = Prüfung gemacht, aber Kriterium verfehlt oder Lücken. **offen** = nicht gemacht. **entfällt** = passt nicht auf den Trendfilter (Grund steht dabei).

## Schritt 1: Historischer Backtest

| Nr. | Punkt (angepasst) | Status | Beleg |
|---|---|---|---|
| 1.1 | Lange Historie, möglichst echte Ticks. Hier: Tagesdaten über viele Jahre; der Monatsfilter braucht keine Ticks, aber der EA-Test sollte realistisch sein | teilweise | Korb: Tagesdaten 1991-02 bis 2022-12 (HYPOTHESEN, H6 und H11). S&P 500 allein 1928–2022 und 1930–2022 (STRATEGIE-TRENDFILTER, Ergebnisse). EA: MT5 US500 2012–2026 nur im Modell 2 (nur Eröffnungspreise); Modell 2 ist bei Stops unzuverlässig, gültig sind nur die Basiszeilen (STRATEGIE-TRENDFILTER, "Belegte Strategie" und H19–H21). Echte Ticks für den Trendfilter nicht gerechnet. |
| 1.2 | Mindestens 2–3 Symbole | erfüllt | 17 Märkte im Korb (HYPOTHESEN, H6); Leave-one-out über 300 Teilmengen, MaxDD in 100 % besser (H17, STRATEGIE-TRENDFILTER "Härtetests P1"). Einschränkung: Ohne Bitcoin sinkt die Rendite auf 6,40 % (STRATEGIE-TRENDFILTER, "Verifikation V1–V6"). |
| 1.3 | Spread und Slippage realistisch, nicht 0 | teilweise | 10 bp je Wechsel in allen Läufen; Kostenstress 5 bis 50 bp (HYPOTHESEN, H18). Für Futures und ETF hält der Vorsprung bis etwa 125 bp je Seite; bei CFD mit Finanzierung des vollen Nominalwerts nur 3,15 % CAGR (STRATEGIE-TRENDFILTER, H18). Der MT5-Tester enthält keinen Swap (STRATEGIE-TRENDFILTER, "Belegte Strategie"). Echter Swap und Spread des gewählten Brokers fehlen, siehe Punkt 6.2. |

## Schritt 2: Walk-Forward

| Nr. | Punkt (angepasst) | Status | Beleg |
|---|---|---|---|
| 2.1 | Trennung In-Sample und Out-of-Sample (Vorlage: 4:1) | teilweise | Auswahlzeitraum bis 2022-12, Holdout ab 2023 einmal geöffnet: CAGR 15,5 %, Sharpe 0,88, MaxDD −10 % (LOGBUCH 2026-10-13 abends; STRATEGIE-TRENDFILTER, Ergebnisse). Das ist ein einzelner Schnitt, kein 4:1-Verhältnis (Holdout etwa 3,7 Jahre), und überwiegend Bullenmarkt, also kein Stresstest (STRATEGIE-TRENDFILTER, "Ehrliche Einordnung"). |
| 2.2 | Nur auf In-Sample optimieren | erfüllt | Kein Nachjustieren auf denselben Daten: H12 (Konstanz-Optimierung) nicht bestanden, `base1x` bleibt (HYPOTHESEN, H12). Holdout blieb bei den späteren Tests zu (HYPOTHESEN, H11 bis H18). Die Öffnung ist protokolliert (LOGBUCH 2026-10-05, Holdout nur mit `--final`). Hinweis: Die Strategiewahl fiel unter 14 geprüften Läufen, PBO 0,47 (LOGBUCH 2026-10-13 abends). |
| 2.3 | Walk-Forward-Efficiency über 0,70 | entfällt | Die Regel MA12 hat keinen angepassten Parameter, es gibt keine Optimierung, deren Effizienz man messen könnte (HYPOTHESEN, H12: keine bessere Variante). Ersatz ist der Holdout-Vergleich in 2.1. |
| 2.4 | Fenster mehrfach nach vorne schieben (rollierend) | teilweise | Rollierende 5-Jahres-Fenster ausgewertet: Die Strategie schlägt den Markt nur in 36–43 % der Fenster bei der Rendite (STRATEGIE-TRENDFILTER, "Ehrliche Einordnung"). Timing-Luck über 21 Entscheidungstage: MaxDD −15,9 % bis −24,0 % (H16). Das ist keine rollende Neu-Optimierung. |

## Schritt 3: Monte-Carlo

| Nr. | Punkt (angepasst) | Status | Beleg |
|---|---|---|---|
| 3.1 | Zufällig neu mischen, mindestens 1000 Durchläufe. Hier: Placebo und Block-Bootstrap statt Trade-Mischen (nur 38 Wechsel seit 1993) | erfüllt | H14 Placebo mit 1000 zufälligen Zustandsfolgen, H15 Bootstrap mit 2000 Ziehungen in 60-Tage-Blöcken (STRATEGIE-TRENDFILTER, "Härtetests P1"; LOGBUCH 2026-10-26). Einschränkung: Placebo-Märkte unabhängig gezogen, das verzerrt zugunsten der Strategie. |
| 3.2 | Verteilung der Max-Drawdowns ansehen, nicht nur den einen | erfüllt | Bootstrap: Median −20,9 %, 5-%-Fall −31,6 %, 95-%-Fall −15,1 %. Der historische Wert −14,7 % ist Terminglück (LOGBUCH 2026-10-26; STRATEGIE-TRENDFILTER, "Härtetests P1"). Realistisch erwartet: −20 bis −30 % (ROADMAP, Stand 2026-11-23, Phase 2). |
| 3.3 | Hätte die 95./99.-Perzentil-Simulation die Verlustgrenze gerissen? | teilweise | Ja, bei Nicks Grenze von etwa 20 % (ROADMAP, Entscheidung 4): Median schon bei −20,9 %, 5-%-Fall −31,6 % (STRATEGIE-TRENDFILTER, "Härtetests P1"). US500 allein: 27 % Equity-Drawdown im MT5-Test 2012–2026 (STRATEGIE-TRENDFILTER, "Belegte Strategie"). Die Prüfung ist gemacht, die Grenze ist nicht sicher eingehalten. Ein 99-%-Perzentil steht in den Dokumenten nicht. **Neu 2026-11-30 (P5, vorab festgelegt):** 99-%-Perzentil des MaxDD-Schadens 35–38 % (volle Länge) bzw. 31–32 % (10 Jahre), 55–59 % der Bootstrap-Pfade schlechter als −20 % (`results/SUMMARY_p5_dd_perzentile.md`). **Neu 2026-12-12 (P6, vorab festgelegt, beschreibend):** Mit Anteil f (Rest Cash 0 %) liegt p95 in allen vier Fällen erst bei f = 0,5 bei oder unter 20 %; f = 0,7 hält nur über 10 Jahre (p99 dort 23,0–23,7 %); Grenzfall L 21, volle Länge, f = 0,6 mit p95 20,0015 %. Median-CAGR im Bootstrap 8,0 % (f = 1,0), 5,6 % (0,7), 4,0 % (0,5) (`results/SUMMARY_p6_exposure_dd.md`). Status unverändert: Die Wahl des Anteils trifft Nick. |

## Schritt 4: Out-of-Sample und Demo

| Nr. | Punkt (angepasst) | Status | Beleg |
|---|---|---|---|
| 4.1 | Mindestens 4–6 Wochen Demo oder Forward-Test auf unbenutzten Daten. Der Trendfilter entscheidet nur einmal im Monat, deshalb siehe auch 6.4 | offen | Phase 6 nicht gestartet, ein Demo-Lauf startet nur Nick (ROADMAP, Stand 2026-11-23, Phase 6). Der EA lief bisher nur im Strategietester (LOGBUCH 2026-10-20 und 2026-10-26 nachts). |
| 4.2 | Ergebnis mit Backtest-Erwartung vergleichen (Profit-Faktor, Drawdown, Trade-Frequenz) | teilweise | Signale gleich zur Python-Referenz: TradingView S&P 500 15 von 15 (STRATEGIE-TRENDFILTER, "Verifikation (Stand 2026-10-20)"); MT5-Tester US500 22 von 22 (STRATEGIE-TRENDFILTER, "Belegte Strategie"). EA v3.10 im Tester zahlengleich zu v3 (Modus 0: 8 237,57 USD). Es fehlt der Vergleich mit einem echten Demo-Betrieb. v3.11 und v3.12 im Tester deal-gleich zu v3.10 (`results/EA_v312_regression.md`). |

## Schritt 5: Prop-Firm-Regeln

| Nr. | Punkt (angepasst) | Status | Beleg |
|---|---|---|---|
| 5.1 | Regeln der Ziel-Prop-Firm gegen die Guards abgleichen | entfällt | Kein Prop-Konto für den Trendfilter vorgesehen: Phase 7 nennt einen Broker für Deutschland, keine Prop-Firm (ROADMAP, Phase 7). Wird doch ein Prop-Konto genutzt, wird dieser Punkt offen. |
| 5.2 | Guard-Werte im Code anpassen (4 % / 8 % / 25 %) | entfällt | Die Guards gehören zum Prop-EA `Core_Trend_Breakout_EA`, nicht zum Trendfilter. Die eigene Verlustgrenze des Trendfilters steht in Punkt 6.5. |

## Zusätzliche Punkte aus ROADMAP Phase 7 und STRATEGIE-TRENDFILTER "Vor echtem Geld"

| Nr. | Punkt | Status | Beleg |
|---|---|---|---|
| 6.1 | Broker für Deutschland klären (Zugang, Kosten, UCITS, Steuerreporting) | offen | ROADMAP, Phase 7. Nur der Weg ist bewertet: TradingView-Alarm plus UCITS-ETF ist näher am Backtest als ein CFD (STRATEGIE-TRENDFILTER, "Einsatz"). Kein Broker gewählt. Fakten gesammelt 2026-11-30: `docs/PHASE7-FAKTEN.md` (mit Faktencheck; Entscheidung bei Nick). |
| 6.2 | Broker-Kosten prüfen: Swap, Finanzierung, TER, Spread, Verzinsung der Cash-Phase | teilweise | Im Lab gerechnet (H18, siehe 1.3). Index-CFDs kosten typisch Leitzins plus 2–3 % pro Jahr, das kann den Vorteil auffressen (STRATEGIE-TRENDFILTER, "Einsatz"). Werte des tatsächlichen Brokers fehlen. Fakten gesammelt 2026-11-30: `docs/PHASE7-FAKTEN.md` (mit Faktencheck; Entscheidung bei Nick). |
| 6.3 | Steuerfall klären (UCITS-Thesaurierer gegen CFD, Verlustverrechnung bei Termingeschäften) | teilweise | Abgeltungsteuer mit Teilfreistellung gerechnet: CAGR 8,0 % gegen 8,9 % für Buy&Hold, die Steuer kostet etwa 1,4 Prozentpunkte (STRATEGIE-TRENDFILTER, Ergebnisse). Die Korb-Zahlen sind ohne Steuer (HYPOTHESEN, H6). CFD und Termingeschäfte nicht geklärt (STRATEGIE-TRENDFILTER, "Vor echtem Geld"). Fakten gesammelt 2026-11-30: `docs/PHASE7-FAKTEN.md` (mit Faktencheck; Entscheidung bei Nick). |
| 6.4 | Demo oder Papierhandel über mindestens 6 Monatsentscheidungen, Abweichung zum Python-Signal erklärt | offen | STRATEGIE-TRENDFILTER, "Vor echtem Geld". Kein Demo-Lauf gestartet (ROADMAP, Phase 6). Vorbereitet 2026-12-09: Journal mit 6 Zeilen und Abgleich gegen Broker-Kurse in `docs/DEMO-TRENDFILTER.md`. |
| 6.5 | Sehr kleiner Startbetrag, feste Verlustgrenze, Not-Aus-Regel | offen | ROADMAP, Phase 7. Startkapital ist offen (ROADMAP, Entscheidung 1). Nicks Wunsch "höchstens etwa 20 % Verlust" ist eine Vorgabe, aber noch keine Regel mit Not-Aus. |
| 6.6 | Technische Umsetzung geprüft (EA, Pine) | teilweise | Alle Pine-Dateien mit dem TradingView-Compiler: 0 Fehler (LOGBUCH 2026-11-23). EA v3.10: Schutzpfade (Neustart, Lot-Minimum, Wiederholung, Stop-Level) nur per Code-Review, im Tester nicht ausgelöst; Modi 2–5 weichen von den Lab-Tests ab und bleiben AUS (STRATEGIE-TRENDFILTER, "Verifikation V1–V6"). Auf dem Chart bestätigt ist nur TrendFilter v1.1 (LOGBUCH 2026-10-20). **Neu 2026-11-29:** Lot-Pfad per Python-Nachbau (19 Tests) und MT5-Tester (Lot-Minimum) belegt; Ablehnung mit Wiederholung im MT5-Tester belegt (Welle B, 13 Versuche je Tag, Abstand ≥ 300 s, genau ein Kauf); Neustart, Stop-Level und „nur Schließen“ im Demo-Prüfplan `docs/DEMO-PRUEFPLAN-EA.md`. **Neu 2026-11-30:** EA v3.11 behebt B–E aus dem Demo-Prüfplan, Compiler 0/0, Regression gegen v3.10 deal-gleich (`results/EA_v311_regression.md`); B, C und Neustart mit Stops (Frage G) bleiben für das Demokonto. **Neu 2026-11-30:** v3.12 (Frage G, Freeze-Level), 0/0, deal-gleich; G nur im Demokonto prüfbar. **Neu 2026-12-09:** `TrendFilter_MA12_v3.pine` erneut mit dem TradingView-Gast-Compiler geprüft: 0 Fehler, 0 Warnungen (nur Syntax und Typen, nicht auf dem Chart). |
| 6.7 | Prüfstand ohne bekannte offene Schwächen | teilweise | Behoben 2026-11-23: Schwächen 1 (Versuchszahl, Einzelskript-Versuche am 2026-11-29 nachgetragen), 5 (Hebel 1,001) und 7 (schwache Tests). 2 und 3 behoben 2026-11-27, 6 entschärft 2026-11-27; offen nur 4 (Kalender vor 1990) (docs/audits/UEBERSICHT.md, "Schwächen des Prüfstands"). |
| 6.8 | Statistische Absicherung (Deflated Sharpe, Versuchszahl) | nicht bestanden (GF 2026-11-30, unter Delegation) | Sharpe-Vorsprung grenzwertig: 90-%-Intervall 0,00…0,29, Deflated Sharpe 0,83–0,92 gegen die Schwelle 0,95 (STRATEGIE-TRENDFILTER, "Ehrliche Einordnung"). Korb: Vorsprung +0,14 nicht belegt, p = 0,18 (STRATEGIE-TRENDFILTER, "Korb aus 17 Märkten"). Etwa 137 Versuche im Projekt (LOGBUCH 2026-10-26 nachts). Belegt ist der Verlustvorteil (H14, H15, H17), nicht die Rendite. **Neu 2026-11-29:** DSR 0,77 (Varianz alle 144 Versuche) bzw. 0,98 (nur Korb-Varianten), PBO 0,39 / ohne Entscheidungstag-Varianten 0,14 (`results/SUMMARY_basket_dsr_pbo.md`). Welche Varianz gilt, entscheidet Nick. **Entscheidung 2026-11-30 (GF unter Nicks Delegation):** Es gilt die vorsichtige Varianz über alle 144 Versuche, DSR 0,77 → **nicht bestanden**. Der Renditevorteil ist nicht belegt; das System zählt nur als Absicherungs-Kandidat (kleiner Drawdown). Das finale Ja bleibt bei Nick. |
| 6.9 | Nick sagt ausdrücklich Ja | offen | ROADMAP, Phase 7, Tor. Die Entscheidung liegt allein bei Nick. |

## Wie weiter

- Wer den Verlustvorteil nutzen will, braucht zuerst die offenen Punkte 4.1, 6.1, 6.4 und 6.5. Den Demo-Betrieb startet nur Nick.
- Ohne bestandenes Tor bleibt es bei Demo und Papier. Nichts davon ist Anlageberatung, vergangene Ergebnisse sagen nichts Sicheres über die Zukunft.
