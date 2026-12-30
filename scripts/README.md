# Skripte

Automatisch erzeugt von `scripts/make_index.py` (nicht von Hand ändern). Je Skript die erste Zeile seiner Beschreibung.
Läufe, die Hypothesen prüfen (`check_h*.py`), gehören zu einem Eintrag in `docs/HYPOTHESEN.md`; Ergebnisse stehen in `results/`.
Alle Tests auf einmal: `python scripts/test_all.py`.

| Skript | Zweck |
|---|---|
| `auswertung_h_id5.py` | Auswertung H-ID5 (Cloud-Papierlauf: Variante B gegen Hauptlinie A), Kriterien wie in docs/HYPOTHESEN.md vorab festgelegt. |
| `backfill_trials.py` | Nachtrag der Korb-Versuche H10-H21 (Tages-Sharpe der Ueberrendite) nach results/trials_backfill.csv. |
| `check_aa_battery.py` | Anti-Algorithmus-Batterie H-AA1–H-AA7 (Vorab-Festlegung: results/PREREG_aa_anti_algo_2026-11-30.md). |
| `check_basket_dsr_pbo.py` | Deflated Sharpe und PBO fuer den Korb base1x, exakt nach results/PREREG_basket_dsr_pbo_2026-11-29.md. |
| `check_crypto_kr.py` | Prüfblock KR (H-KR1 bis H-KR5): langfristige Krypto-Regeln auf Coin-Metrics-Daten bis 2022-12-31. |
| `check_crypto_kr_holdout.py` | H-KR3-HO: einmaliger Holdout-Test der Regel ens_voltarget_btc (Kriterien vorab in docs/HYPOTHESEN.md). |
| `check_ea_lot_path.py` | Python-Nachbau der Lot-Rechnung des EA TrendFilter_MA12_v3.mq5 (CalcLots, v3.11). |
| `check_engine_fix.py` | Engine-Fix 2026-11-23 (Commit efe352a): alle run_all-Läufe mit alter und neuer Engine auf denselben Daten. |
| `check_h12_robust_basket.py` | H12: Konstanz-Optimierung des ungehebelten Korbs (docs/HYPOTHESEN.md, Eintrag H12). |
| `check_h13_ratchet_stop.py` | H13: Nachziehender Stop ("Ratsche") im 17-Maerkte-Korb (docs/HYPOTHESEN.md, Eintrag H13). |
| `check_h14_placebo.py` | H14: Placebo-Timing des ungehebelten Korbs base1x (docs/HYPOTHESEN.md, Pruefblock P1, Eintrag H14). |
| `check_h15_bootstrap.py` | H15: Bootstrap-Konfidenz der Unterschiede base1x gegen Buy&Hold-Korb (docs/HYPOTHESEN.md, Pruefblock P1, Eintrag H15). |
| `check_h16_timing_luck.py` | H16: Timing-Luck und Tranchen (docs/HYPOTHESEN.md, Pruefblock P1, Eintrag H16). |
| `check_h17_subsets.py` | H17: Marktauswahl - haengt der Vorteil von `base1x` an einzelnen Maerkten? (docs/HYPOTHESEN.md, Eintrag H17) |
| `check_h18_costs.py` | H18: Kosten und Umsetzung von base1x (docs/HYPOTHESEN.md, Pruefblock P1, Eintrag H18). |
| `check_h19_sr_stop.py` | H19: Struktur-Stop an Swing-Lows (Support-/Liquiditaetszonen) und Swing-Low-Trail (docs/HYPOTHESEN.md, Eintrag H19). |
| `check_h20_tranche4.py` | H20: Tranchen auf 4 Tage verteilt (docs/HYPOTHESEN.md, Eintrag H20). |
| `check_h21_fvg_stop.py` | H21: Fair-Value-Gap-Stop (FVG) als Struktur-Stop (docs/HYPOTHESEN.md, Eintrag H21). |
| `check_h22_dd20.py` | H22: Haelt eine Variante die 20-%-Drawdown-Grenze (p95 des Bootstrap-MaxDD)? |
| `check_h27_h31.py` | Zusatzprüfungen H27–H31 (vorab festgelegt in docs/HYPOTHESEN.md, Block 2026-11-30), nur bis 2022-12-31. |
| `check_haa8_holdout.py` | H-AA8 Test B: Holdout ab 2023-01-01, EINMAL (Vorab-Festlegung: results/PREREG_aa_anti_algo_2026-11-30.md, Abschnitt |
| `check_haa8_vorperiode.py` | H-AA8: Kauf-Seite des Monatsend-Rebalancings, Test A auf der Vorperiode 1986-06 bis 1993-02. |
| `check_hfr1.py` | H-FR1: Kreditspread-Alarm (Moody's Baa - Aaa, FRED) als Aktien-Risikopuffer 1927-09 bis 2022-12. |
| `check_hga1.py` | H-GA1: genetische Optimierung der Intraday-Guide-Familie auf 1h, Walk-forward, Kontrollen (Vorab-Eintrag: docs/HYPOTHESEN.md Block H-GA). |
| `check_hms_sensitivity.py` | H-MS1-Nachtrag (beschreibend): Kostenempfindlichkeit und EA-Universum. Keine Auswahl, kein Kandidat. |
| `check_hms_trendmix.py` | H-MS1/H-MS2: Multi-Symbol-Trend-Mix mit genetischer Optimierung im Walk-forward (docs/HYPOTHESEN.md, Block H-MS). |
| `check_hnf.py` | H-NF1 (Zinskurven-Alarm, lange Historie) und H-NF2 (Faktor-Momentum). Regeln VOR der Rechnung in docs/HYPOTHESEN.md, |
| `check_hns_r2.py` | H-NS Runde 2: H-NS20 (Dollar-Zyklus EEM/SPY), H-NS17 (TIP/IEF Growth/Value), H-NS38 (Pre-Holiday, SPY). |
| `check_hns_vortest.py` | Vorab-Test H-NS3, H-NS19, H-NS25, H-NS34, H-NS39, H-NS45 (Regeln: docs/HYPOTHESEN.md Block "H-NS", 2026-12-02; |
| `check_hrk_risk_portfolio.py` | H-RK: Risikosteuerung des MA12-Korbs (Kelly, CVaR, Cluster, DD-Bremse) gegen Gewicht 0,7. |
| `check_hwf1_wf_all.py` | H-WF1: einheitlicher Walk-forward-Prüflauf aller registrierten Strategien (Vorab-Festlegung: |
| `check_improvements.py` | Misst die vorab registrierten Ideen H7-H9 gegen die Basis `trend_ma12_us_equity_cash_etf` (docs/HYPOTHESEN.md, Eintrag H7-H10). |
| `check_open_bereinigt.py` | Neurechnung MA12-Korb (H5/H6) und Buy&Hold mit bereinigtem Open (Datenprüfung 2026-11-30). |
| `check_open_defekte.py` | Datenprüfung: Tage mit Open NaN oder <= 0 bei gültigem Close (Bug in qlab/engine.py, 2026-11-30). |
| `check_p2_btc.py` | P2 (Messfehler-Check nach V5): Korb mit eingefalteten Tagen und ohne Bitcoin. |
| `check_p3_benchmarks.py` | P3 (beschreibend): Strategie-Reihen gegen Buy&Hold auf S&P 500 und MSCI World. |
| `check_p4_ohne_btc.py` | P4: H16 (Timing-Luck) und H20 (4 Tranchen) ohne BTC-USD, Raster-Check nach V5. |
| `check_p5_dd_perzentile.py` | P5: Perzentile des maximalen Drawdowns (base1x, Vergleich B&H) per stationaerem Block-Bootstrap. |
| `check_p6_prop_mc.py` | P6: Prop-Tauglichkeit der Intraday-EAs (IG v5/v6) - FTMO 2-Step und Topstep 50K. |
| `check_trend_basket_invvol.py` | H10: Inverse-Volatilitäts-Korb gegen gleichgewichteten Korb (docs/HYPOTHESEN.md, Eintrag H7–H10, Abschnitt H10). |
| `check_trend_modes.py` | Misst die vorab registrierten Takt-Varianten H1-H4 gegen die Basis (monatlich MA12) auf dem S&P 500. |
| `check_trend_multi_market.py` | H5: Monats-MA12-Trendregel auf 18 Märkten, je Markt gegen Buy&Hold (docs/HYPOTHESEN.md, Eintrag H5). |
| `check_trend_portfolio.py` | H6: Gleichgewichteter Korb der H5-Monats-MA12-Sleeves gegen gleichgewichteten Buy&Hold-Korb (docs/HYPOTHESEN.md, Eintrag H6). |
| `check_trend_vt_basket.py` | H11: Trend-Korb mit Volatilitaets-Skalierung und Hebel bis 1,5x (docs/HYPOTHESEN.md, Eintrag H11 und H11-Ergaenzung). |
| `compare_results.py` | Abgleich der MA12-Monatsend-Trendstrategie: Referenz gegen MT5-EA-Log und TradingView-Trades. |
| `make_index.py` | Erzeugt scripts/README.md: eine Zeile je Skript (erste Docstring-Zeile) und prueft, dass die Datei aktuell ist. |
| `prewarm.py` | Lädt alle (wahrscheinlich) benötigten Kurse in den Cache, einmal und nacheinander. |
| `run_all.py` | Backtest-Harness: lässt ALLE registrierten Strategien durch denselben Prüfstand laufen. |
| `run_macro_regime.py` | H-MA1..3: Makro-Regime-Allokation, genetische Optimierung nur im Trainingsfenster, Walk-forward, Prüfstand. |
| `smoke_data.py` | Rauchtest Daten und Engine: SPY/IEF laden, Buy&Hold rechnen, Kennzahlen ausgeben (braucht Netz). |
| `smoke_french.py` | Rauchtest Ken-French- und Shiller-Download: laedt jede benutzte Datei und meldet Form oder Fehler (braucht Netz). |
| `test_all.py` | Alle Test-Suiten wie in der CI nacheinander laufen lassen (eine Zusammenfassung, ein Rueckgabewert). |
| `verify_bot_signal.py` | Vergleicht das Signal des Bots (SPY-Preisreihe, wie Alpaca sie liefert) mit dem getesteten |
