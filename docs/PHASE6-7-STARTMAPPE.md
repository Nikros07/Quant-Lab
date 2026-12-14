# Startmappe Phase 6 (Demo) und Phase 7 (Freigabe)

Stand 2026-12-09, P6 nachgetragen 2026-12-12. Eine Seite zum Durchgehen: Reihenfolge, was Nick entscheidet, wo die Details stehen. Keine Anlageberatung. Echtes Geld nur nach Nicks ausdrücklichem Ja (CLAUDE.md, Regel 5). Alle Zahlen hier stammen aus den genannten Dateien, nichts ist neu gerechnet.

## Wo wir stehen

- Belegt ist der **Verlustvorteil** des Korbs `base1x` (17 Märkte, Monats-MA12, ohne Hebel): 8,07 % p. a., MaxDD −16,0 % gegen Buy&Hold 9,07 % / −46,9 % (1991–2022, ROADMAP Stand 2026-11-30).
- **Nicht belegt** ist ein Renditevorteil: Tor 6.8 nicht bestanden (DSR 0,77, vorsichtige Lesart, FREIGABE-CHECKLISTE 6.8).
- Der historische MaxDD ist optimistisch: Bootstrap P5 über 32 Jahre p95 30–31 %, p99 35–38 %, 55–59 % der Pfade schlechter als −20 % (über 10 Jahre: p95 25–26 %, 21–23 %) (`results/SUMMARY_p5_dd_perzentile.md`).
- Nachtrag 2026-12-12, P6 (vorab festgelegt, nur beschreibend): Welcher Anteil f des Korbs (Rest Cash mit 0 % Zins) hält p95 des MaxDD-Schadens bei oder unter 20 %? f = 0,5 hält in allen vier Fällen (L 21/63, 10 Jahre und volle Länge). f = 0,7 hält nur über 10 Jahre (p95 19,1 % bzw. 18,4 %, p99 aber 23,7 % bzw. 23,0 %). Grenzfall: L 21, volle Länge, f = 0,6 mit p95 20,0015 %, also knapp darüber; mit L 63 hält f = 0,6 über die volle Länge. Kosten: Median-CAGR im Bootstrap 8,0 % (f = 1,0), 5,6 % (f = 0,7), 4,0 % (f = 0,5) (`results/SUMMARY_p6_exposure_dd.md`).
- Technik bereit: EA `deploy/mt5/TrendFilter_MA12_v3.mq5` v3.12 (Compiler 0/0, im Tester deal-gleich zu v3.10/v3.11), Pine `deploy/tradingview/TrendFilter_MA12_v3.pine` (Compiler 0/0, erneut geprüft 2026-12-09), Demo-Einstellungen `deploy/mt5/TrendFilter_MA12_v3_US500_D1_demo.set`.
- Checkliste: 4 erfüllt, 10 teilweise, 5 offen, 3 entfallen, 1 nicht bestanden (`docs/FREIGABE-CHECKLISTE.md`).

## Reihenfolge

| Schritt | Wer | Was | Details |
|---|---|---|---|
| 1 | Nick | Entscheidungsbogen unten ausfüllen (mindestens A, D, E) | dieser Text |
| 2 | Nick | Neues MT5-Demokonto anlegen (das alte ist abgelaufen) | LOGBUCH 2026-10-20 |
| 3 | Nick | MT5 neu starten, damit die neue `.ex5` (v3.12) geladen wird; alte Hilfsdateien im Ordner `MQL5\Experts\QuantLab` aufräumen | ROADMAP, Stand Phase 6 |
| 4 | Nick | Demo-Prüfplan einmal durchspielen: Neustart, Stop-Level, Ablehnung, keine doppelte Order (Fragen G, B, C nur hier prüfbar) | `docs/DEMO-PRUEFPLAN-EA.md` |
| 5 | Nick | Demo-Betrieb US500 D1 starten, Algo-Trading an | `docs/DEMO-TRENDFILTER.md`, Abschnitt „Start" |
| 6 | Nick + Claude | Jeden Monat: Broker-Kurse exportieren, Referenz erzeugen, mit EA-Log abgleichen, eine Journal-Zeile eintragen | `docs/DEMO-TRENDFILTER.md`, „Monatliche Prüfung" und „Journal" |
| 7 | Nick | Parallel: Weg und Broker wählen (ETF, CFD oder Micro-Futures) | `docs/PHASE7-FAKTEN.md` |
| 8 | Claude | Checkliste nach dem Demo-Betrieb neu bewerten (4.1, 4.2, 6.4, 6.6) | `docs/FREIGABE-CHECKLISTE.md` |
| 9 | Nick | Tor Phase 7: ausdrückliches Ja oder Nein | ROADMAP Phase 7 |

Claude kann Schritt 6 (Abgleich) und 8 übernehmen, wenn Nick die Dateien (Broker-Export, EA-Log) bereitlegt. Demokonto, Start des EA, Brokerwahl und Freigabe macht nur Nick.

## Entscheidungsbogen (Nick füllt aus)

| Nr. | Frage | Hintergrund | Nicks Antwort |
|---|---|---|---|
| A | Startkapital und Einzahlungsplan | ROADMAP Entscheidung 1, noch offen. Bestimmt, ob ein Korb aus 17 Märkten überhaupt handelbar ist (Mindestlots, Mindestorder). | |
| B | Weg: UCITS-ETF, Index-CFD in MT5 oder Micro-Futures (MES) | ETF liegt kostenseitig am nächsten am Backtest. CFD: Finanzierung je nach Anbieter etwa 6,5–7 % p. a. des Nominalwerts in Long-Phasen (PHASE7-FAKTEN 2.6), im Lab blieben damit nur 3,2 % CAGR (H18). MES-Angaben alle unsicher (PHASE7-FAKTEN 3). | |
| C | Broker | Gegenüberstellung PHASE7-FAKTEN 1 und 2. Lücken (Steuerreporting, Spreads, Cash-Zins) stehen dort in Abschnitt 6. | |
| D | Einzelmarkt (US500) oder Korb | Belegt ist der Vorteil nur für den Korb. US500 allein: 27 % Equity-Drawdown im MT5-Test 2012–2026 (DEMO-TRENDFILTER, „Ehrliche Grenzen"). | |
| E | Verlustgrenze und Not-Aus-Regel (Wert, Bezug, was dann passiert) | Nick nannte etwa 20 % (2026-10-23). Laut P5 liegen über 32 Jahre 55–59 % der Bootstrap-Pfade schlechter als −20 %, über 10 Jahre 21–23 %: Eine Not-Aus-Grenze bei 20 % kann also realistisch ausgelöst werden. Festzulegen: Grenze in % vom Höchststand oder vom Startbetrag, Folge (alles schließen, pausieren bis Nick entscheidet), Neustart-Regel. Dazu P6 (2026-12-12): Mit kleinerem Anteil sinkt der Drawdown etwa proportional, die Rendite auch; p95 ≤ 20 % in allen vier Fällen erst bei f = 0,5 (Median-CAGR 4,0 %), bei f = 0,7 nur über 10 Jahre (Median-CAGR 5,6 %) (`results/SUMMARY_p6_exposure_dd.md`). | |
| F | Dauer des Demo-Betriebs | ROADMAP-Tor: 4–8 Wochen ohne Betriebsfehler. Checkliste 6.4: mindestens 6 Monatsentscheidungen. Bei einem Monatssystem sind 4–8 Wochen nur 1–2 Entscheidungen. | |
| G | Tor 6.8 (Renditevorteil) | Unter Delegation als „nicht bestanden" entschieden (DSR 0,77). Nick kann auf die Lesart „nur Korb-Varianten" (DSR 0,98) zurückdrehen. Ändert nichts daran, dass der Verlustvorteil das eigentliche Argument ist. | |
| H | Holdout ab 2023 für `ens3` öffnen? | Nur mit Nicks Freigabe, einmalig (ROADMAP Phase 5). | |
| I | Push der lokalen Commits | Push nur auf Nicks Ansage. | |

## Was nicht passiert, solange der Bogen leer ist

- Kein Demo- oder Echtgeld-Start durch Claude.
- Keine Änderung an Strategie, Parametern oder Kennzahlen.
- Keine Broker-Konten, Keys oder Zugangsdaten.
