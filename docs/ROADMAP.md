# Roadmap — ca. 8–10 Wochen

Prinzip: jede Phase endet mit einem Tor. Ohne bestandenes Tor kein nächster Schritt.
Aufwand ist grob; lieber langsam und sauber.

## Stand 2026-11-30
Die Häkchen unten wurden nicht gepflegt; maßgeblich ist dieser Block.
- Phase 0 – erledigt: eigener Prüfstand `qlab/` (Daten-Cache, Engine, Kennzahlen) mit Tests; Eye-of-Horus nicht übernommen.
- Phase 1 – erledigt: Kosten und Steuer, Pflicht-Konkurrenten, Deflated Sharpe, PBO, Bootstrap, Holdout ab 2023, Kausalitätstest. Offene Schwächen: `docs/audits/UEBERSICHT.md`.
- Phase 2 – Ergebnis (statt ETF-v4): Trendfilter MA12 über 17 Märkte (`base1x`) 8,07 % p. a., MaxDD −16,0 %, gegen Buy&Hold 9,07 % / −46,9 % (1991–2022, P2). Realistisch erwarteter MaxDD −20 bis −30 % (H16). Verlustvorteil robust (H14, H15, H17), Rendite etwa 1 Prozentpunkt unter Buy&Hold.
- Phase 3/4 – getestet: H1–H22, H27–H31 und P1–P4 (Tagesstrategien; H22 und H27–H31 am 2026-11-30, alle verworfen bzw. nicht bestanden; weitere Vorab-Festlegungen vom 2026-11-30 in `docs/HYPOTHESEN.md`), H-ID1–H-ID3 (Intraday, MT5). Kein belegter Vorteil nach Kosten. H-WF1 (2026-11-30): alle 32 rechenbaren Strategien im Walk-forward mit Holm-Korrektur, 0 Edge-Kandidaten. Offen: H-ID4 (USDJPY-Vorwärtstest bis 2027-05-01).
- Phase 5 – teilweise: Prüfblock P1 (Placebo, Bootstrap, Timing-Luck, Marktauswahl), Prop-Monte-Carlo `deploy/mt5/IG_PropMC.mq5`. Holdout-Test von `ens3` nur mit Nicks Freigabe.
- Prüfstand: Die Pflicht-Kontrollen (Zufalls-Einstiege, 1/N, Beta-Mix, Alpha-t mit Newey-West, zweite Ausführungsart) rechnet `scripts/run_all.py` seit 2026-11-27 für jeden Basislauf.
- Phase 6 – nicht gestartet: Alpaca-Bot geparkt (2026-10-20, Nick nutzt MT5 und TradingView). EA `deploy/mt5/TrendFilter_MA12_v3.mq5` (v3.12, Demo-Prüfplan `docs/DEMO-PRUEFPLAN-EA.md`) und die Pine-Skripte liegen bereit. Einen Demo-Lauf startet nur Nick. Demo-Paket seit 2026-11-27: `docs/DEMO-TRENDFILTER.md` und `deploy/mt5/TrendFilter_MA12_v3_US500_D1_demo.set` (US500 D1, Betriebstest 4–8 Wochen).
- Phase 6/7 Startmappe seit 2026-12-09: `docs/PHASE6-7-STARTMAPPE.md` (Reihenfolge, Entscheidungsbogen für Nick); Demo-Journal und Abgleich gegen Broker-Kurse in `docs/DEMO-TRENDFILTER.md`.
- Phase 7 – offen. Checkliste `docs/FREIGABE-CHECKLISTE.md` (neu gezählt 2026-12-09: 4 erfüllt, 10 teilweise, 5 offen, 3 entfallen, 1 nicht bestanden). Tor 6.8 seit 2026-11-30 nicht bestanden (DSR 0,77, vorsichtige Lesart), der Renditevorteil ist nicht belegt. Fakten zu Broker, Kosten und Steuer: `docs/PHASE7-FAKTEN.md`. MaxDD-Bootstrap P5: p99 35–38 %, die 20-%-Grenze hält nicht verlässlich. P6 (2026-12-12): p95 ≤ 20 % in allen vier Fällen erst mit Anteil f = 0,5 (Median-CAGR 4,0 %), f = 0,7 nur über 10 Jahre (`results/SUMMARY_p6_exposure_dd.md`). Die Freigabe gibt nur Nick.
- Entscheidungen: (1) Startkapital offen. (2) Märkte: MT5 (CFD) und TradingView, Prediction Markets nicht verfolgt. (3) Name und Repo: Quant-Lab, privates Repo `Nikros07/Quant-Lab` (2026-10-26). (4) Risiko: Nick nannte max. etwa 20 % Verlust (2026-10-23). Nach H22 (2026-11-30) gelockert: Grenze ist jetzt p95 des Bootstrap-MaxDD unter 25 %; dafür Korb-Gewicht 0,7 (`scale70`, p95 22–23 %, CAGR 5,1 % statt 7,3 %, historischer MaxDD −10,5 %). Risikowahl, kein Renditevorteil. (5) Zeit pro Woche offen.

## Phase 0 — Fundament (Woche 1)
- [ ] Projekt-Repo + `.venv` + Git (Nick legt Remote auf github.com an)
- [ ] Bausteine aus NEMI **kopieren/portieren** (nicht verlinken): Backtest, Validation, Monte-Carlo, Daten
- [ ] Eye-of-Horus klonen, Quant-Engine und Look-ahead-Schutz anschauen
- [ ] Eine gemeinsame Datenbasis: Tageskurse ab ~2000 (SPY, QQQ, EFA, EWG, GLD, IEF, BIL, VIX …), dazu Dividenden. Cache als Datei im Repo/Branch
- [ ] Testbasis: bekannte Strategie (Buy&Hold SPY) muss exakt reproduzierbare Zahlen liefern
- **Tor:** Backtester reproduziert SPY-B&H und ETF-v4-Zahlen aus der Vault-Doku (±0,1 Pp.)

## Phase 1 — Prüfstand zuerst (Woche 1–2)
Der Prüfstand ist das eigentliche Produkt. Er muss streng sein, bevor wir Ideen testen.
- [ ] Kostenmodell (Spread je Instrument, Gebühren, Slippage) + deutsche Steuer (Abgeltung, Teilfreistellung ETF, Verlusttöpfe)
- [ ] Pflicht-Konkurrenten: SPY-B&H, 60/40, Zufalls-Strategie mit gleicher Handelsfrequenz
- [ ] Deflated Sharpe, PBO (Überanpassungs-Wahrscheinlichkeit), Bootstrap-Konfidenz
- [ ] Walk-forward + „Holdout, der nie angefasst wird" (z. B. letzte 2 Jahre, Zugriff nur einmal)
- [ ] Look-ahead-Test: absichtlich verseuchte Strategie muss auffallen
- **Tor:** Prüfstand erkennt eine bewusst eingebaute Schein-Strategie als Schein.

## Phase 2 — Fundament-Portfolio („Geld halten") (Woche 2–3)
Das sicherheitsorientierte Standbein, falls Phase 3–5 nichts bringen.
- [ ] ETF-Momentum v4 sauber neu aufsetzen, UCITS-Ticker (in Deutschland real handelbar)
- [ ] Varianten nur mit vorab festgelegtem Satz (max. ~10), Mehrfachtest-Korrektur
- [ ] Risiko-Ziel: Max-Drawdown deutlich kleiner als Markt, Rendite ≥ ~60/40
- **Tor:** nach Kosten+Steuer besser als 60/40 in Risiko-Rendite auf frischen Daten, oder ehrlich: „B&H-ETF ist die Antwort".

## Phase 3 — Hypothesen sammeln (Woche 3–4)
- [ ] Web-Research je Kandidat (Quellen in `research/`)
- [ ] Kandidaten (nur Ideen, noch nichts bestätigt):
  1. **Prediction-Market-Signale**: Polymarket-Wahrscheinlichkeiten (Rezession, Fed, Wahlen) als Regime-/Risk-On-Off-Signal für ETFs. Datenhistorie prüfen!
  2. **Ereignis-getriebenes Signal** (Eye of Horus): Wetter/Katastrophen → Rohstoffe/Versicherer. Wahrscheinlich schwaches Signal, aber kreativ und noch ungetestet auf echten Daten.
  3. **Regime-Erkennung** (Lücke aus NEMI): Wann funktioniert Trend, wann nicht? Vorab erkennbar machen.
  4. **Vorhersagefehler-Lernen / evolutionäre Auswahl** (Fly-Ideen, mit Deflated Sharpe) — nur falls billig.
  5. **Volatilitäts-Risikoprämie / Carry** (konservativ, gut dokumentiert).
  6. **Prediction-Market-Kalibrierung**: Wo liegt der Markt systematisch falsch (z. B. Favoriten-Longshot-Bias)? Hier ist Edge in kleinen Märkten plausibler als an liquiden Börsen.
- [ ] Je Hypothese Eintrag in `HYPOTHESEN.md` (Erwartung, Datenquelle, Kosten, Abbruchkriterium)
- **Tor:** Nick wählt 2–3 Hypothesen aus.

## Phase 4 — Hypothesen testen (Woche 4–6)
- [ ] Je Hypothese: Daten bauen, Test durch Prüfstand, Ergebnis in `LOGBUCH.md` (auch Negatives)
- [ ] Holdout bleibt unberührt bis zum Schluss
- **Tor:** Mindestens ein Kandidat besteht (Kosten, Walk-forward, Deflated Sharpe) — oder wir erklären „kein Edge" und gehen mit Phase 2 weiter.

## Phase 5 — Portfolio-Bau (Woche 6–7)
- [ ] Kombination aus Fundament + bestandener Strategie, Risikobudget, Positionsgröße, Drawdown-Bremse (rollierendes Fenster, **nicht** Allzeithoch — bekannter Bug)
- [ ] Monte-Carlo, Ruin-Risiko, Stress-Tests (2008, 2020, 2022)
- **Tor:** Holdout einmal geöffnet, Ergebnis ehrlich dokumentiert.

## Phase 6 — Ausführung + Papierhandel (Woche 7–10, läuft danach weiter)
- [ ] Täglicher Lauf über GitHub Actions (Muster von Fly-of-Wallstreet), Zustand auf eigenem Branch
- [ ] Alpaca-Papierkonto (kostenlos) **oder** eigenes Papier-Journal, falls Alpaca für UCITS nicht passt
- [ ] Monitoring: Abweichung Backtest ↔ Papier, Alarm bei Fehler/Datenlücke
- [ ] Betriebskosten dokumentieren (Ziel < 5 €/Monat)
- **Tor:** mindestens 4–8 Wochen Papier ohne Betriebsfehler, Abweichung zum Backtest erklärbar.

## Phase 7 — Freigabe für echtes Geld (Nick entscheidet)
- [ ] Checkliste aus `Nick\1. Projects\MT5-Master-Strategy\04-Validierung-Vor-Live-Schaltung.md` anpassen und abhaken
- [ ] Broker für Deutschland klären (Zugang, Kosten, UCITS, Steuerreporting)
- [ ] Start mit sehr kleinem Betrag, feste Verlustgrenze, Not-Aus-Regel
- **Tor:** Nick sagt ausdrücklich Ja.

## Entscheidungen (offen, brauchen Nick)
1. **Startkapital und Einzahlungsplan**: bestimmt, welche Strategien überhaupt handelbar sind (bei NEMI war 1.000 € zu klein).
2. **Märkte**: nur ETFs/Aktien, oder auch Prediction Markets (Polymarket-Zugang aus Deutschland rechtlich/steuerlich prüfen!).
3. **Name** und GitHub-Repo für das Projekt.
4. **Risiko-Toleranz**: maximaler Verlust, den Nick akzeptiert (z. B. −15 % / −25 %).
5. **Zeit pro Woche**, damit Phasen realistisch bleiben.
