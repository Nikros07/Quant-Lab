# H-WF1 — Walk-forward aller Strategien (bis 2022-12-31, Holdout zu)

Vorab-Festlegung: `results/PREREG_hwf1_wf_alle_2026-11-30.md`. 5 Folds, Training wachsend ab 50 %, Embargo 21 Handelstage, Ausführung zur Eröffnung, Kosten wie SPEC. Steuer nicht enthalten. Holm α = 0.05 je Testfamilie über 32 Strategien, BH q = 0.1 nur Screening. Versuche im Register (für DSR): 145.

**Einstufung:** kein Vorteil: 30, Sicherer Halter: 2. Holm-signifikant F1 (Sharpe-Vorsprung): 0, F2 (Alpha): 2. BH-Screening F1: 0, F2: 5.

## Rangliste nach OOS-Sharpe

| # | Strategie | Var. | OOS ab | Jahre | CAGR | Sharpe | Bench-Sharpe | MaxDD | Ulcer | Ulcer Bench | CDaR 5 % | p95 MaxDD (10 J.) | p Sharpe (Holm) | p Alpha (Holm) | DSR | WF-Rang | Rang Martin | Einstufung |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | crypto_trend_ens_btc_eth | 3 | 2019-05 | 3,6 | 30,0 % | 0,77 | 0,49 | -53,7 % | 28,8 % | 8,6 % | 53,0 % | 83,2 % | 1,000 | 1,000 | 0,62 | 0,50 | 16 | kein Vorteil |
| 2 | eq_voltarget_ewma_harvey_etf | 4 | 2008-08 | 14,3 | 7,3 % | 0,72 | 0,61 | -13,5 % | 4,9 % | 10,2 % | 11,2 % | 26,8 % | 1,000 | 1,000 | 0,78 | 0,33 | 5 | kein Vorteil |
| 3 | lowvol_defensive_longonly | 2 | 1993-05 | 29,6 | 9,9 % | 0,66 | 0,46 | -43,4 % | 9,7 % | 15,5 % | 31,7 % | 34,5 % | 1,000 | 0,006 | 0,77 | 0,00 | 14 | kein Vorteil |
| 4 | trend_ma12_band_etf | 1 | 2008-02 | 14,9 | 8,2 % | 0,65 | 0,49 | -23,3 % | 8,0 % | 12,0 % | 17,6 % | 34,3 % | 1,000 | 0,949 | 0,70 | – | 12 | kein Vorteil |
| 5 | sector_etf_top3_12m | 4 | 1973-05 | 49,6 | 12,7 % | 0,64 | 0,42 | -35,6 % | 8,6 % | 13,4 % | 22,2 % | 39,9 % | 1,000 | 0,019 | 0,79 | 1,00 | 6 | kein Vorteil |
| 6 | keller_paa_g12 | 4 | 2015-10 | 7,2 | 4,6 % | 0,56 | 0,64 | -12,9 % | 4,1 % | 7,1 % | 9,5 % | 23,2 % | 1,000 | 1,000 | 0,55 | 0,33 | 9 | kein Vorteil |
| 7 | trend_ma12_volscaled_etf | 2 | 2008-02 | 14,9 | 5,5 % | 0,55 | 0,49 | -17,9 % | 6,7 % | 12,0 % | 14,8 % | 28,9 % | 1,000 | 1,000 | 0,55 | 0,00 | 18 | kein Vorteil |
| 8 | index_etf_ibs_rsi2_longonly | 3 | 2008-07 | 14,5 | 3,7 % | 0,52 | 0,57 | -15,9 % | 3,3 % | 10,3 % | 11,2 % | 20,9 % | 1,000 | 1,000 | 0,51 | 0,00 | 10 | Sicherer Halter |
| 9 | lowvol_defensive_longonly_etf | 3 | 2017-06 | 5,5 | 9,3 % | 0,52 | 0,51 | -33,1 % | 6,9 % | 8,6 % | 18,8 % | 53,4 % | 1,000 | 1,000 | 0,52 | 0,50 | 4 | kein Vorteil |
| 10 | svxy_term_structure_filter | 3 | 2017-06 | 5,5 | 7,9 % | 0,51 | 0,49 | -29,6 % | 10,0 % | 8,6 % | 26,9 % | 48,8 % | 1,000 | 1,000 | 0,50 | 1,00 | 17 | kein Vorteil |
| 11 | tom_spy_m2_p3 | 3 | 1972-10 | 50,2 | 8,0 % | 0,51 | 0,40 | -19,3 % | 4,4 % | 14,7 % | 12,8 % | 20,9 % | 1,000 | 0,158 | 0,47 | 0,50 | 2 | Sicherer Halter |
| 12 | xtsmom_us_switch_longcash | 3 | 2002-02 | 20,9 | 6,7 % | 0,48 | 0,46 | -33,8 % | 6,8 % | 12,8 % | 20,4 % | 42,7 % | 1,000 | 1,000 | 0,44 | 0,50 | 13 | kein Vorteil |
| 13 | trend_ma12_us_equity_cash | 4 | 1974-10 | 48,2 | 10,0 % | 0,48 | 0,50 | -34,2 % | 8,0 % | 12,9 % | 22,5 % | 41,0 % | 1,000 | 1,000 | 0,40 | 0,00 | 8 | kein Vorteil |
| 14 | sector_etf_top3_12m_etf | 4 | 2011-08 | 11,4 | 6,4 % | 0,48 | 0,65 | -23,0 % | 9,1 % | 6,4 % | 18,6 % | 39,6 % | 1,000 | 1,000 | 0,46 | 0,33 | 19 | kein Vorteil |
| 15 | trend_ma12_bond_substitute_etf | 3 | 2008-02 | 14,9 | 6,8 % | 0,47 | 0,49 | -37,6 % | 10,6 % | 12,0 % | 27,4 % | 45,7 % | 1,000 | 1,000 | 0,43 | 0,50 | 20 | kein Vorteil |
| 16 | eq_voltarget_ewma_harvey | 4 | 1973-08 | 49,4 | 8,7 % | 0,46 | 0,43 | -26,7 % | 7,6 % | 14,2 % | 20,7 % | 31,7 % | 1,000 | 1,000 | 0,35 | 1,00 | 11 | kein Vorteil |
| 17 | halloween_nov_apr_equity | 2 | 1972-12 | 50,1 | 9,3 % | 0,45 | 0,41 | -36,6 % | 6,0 % | 13,9 % | 19,0 % | 37,2 % | 1,000 | 0,255 | 0,31 | 1,00 | 3 | kein Vorteil |
| 18 | wml_volscaled_ff | 4 | 1974-10 | 48,2 | 9,3 % | 0,45 | 0,50 | -35,0 % | 14,3 % | 12,9 % | 30,9 % | 45,9 % | 1,000 | 0,164 | 0,31 | 1,00 | 22 | kein Vorteil |
| 19 | trend_ma12_us_equity_cash_etf | 4 | 2008-02 | 14,9 | 5,5 % | 0,41 | 0,49 | -39,4 % | 11,3 % | 12,0 % | 29,2 % | 50,4 % | 1,000 | 1,000 | 0,35 | 0,67 | 23 | kein Vorteil |
| 20 | halloween_nov_apr_equity_etf | 3 | 2008-04 | 14,8 | 5,9 % | 0,40 | 0,50 | -33,7 % | 7,4 % | 12,4 % | 20,0 % | 50,6 % | 1,000 | 1,000 | 0,33 | 0,50 | 15 | kein Vorteil |
| 21 | nagel_vix_gated_sector_etf_reversal | 4 | 2011-02 | 11,9 | 2,5 % | 0,40 | 0,71 | -14,0 % | 1,3 % | 6,4 % | 4,5 % | 19,1 % | 1,000 | 1,000 | 0,34 | 0,67 | 1 | kein Vorteil |
| 22 | putwrite_vrp_index | 4 | 2009-11 | 13,1 | 6,0 % | 0,39 | 0,66 | -30,0 % | 5,5 % | 6,5 % | 16,7 % | 44,9 % | 1,000 | 1,000 | 0,33 | 1,00 | 7 | kein Vorteil |
| 23 | ivp_risk_parity_unlevered | 4 | 2015-09 | 7,3 | 3,1 % | 0,34 | 0,57 | -18,7 % | 4,6 % | 7,6 % | 14,7 % | 30,7 % | 1,000 | 1,000 | 0,33 | 0,67 | 21 | kein Vorteil |
| 24 | antonacci_gem_lookback_ensemble | 4 | 2013-12 | 9,0 | 3,6 % | 0,27 | 0,56 | -30,3 % | 9,5 % | 7,0 % | 22,5 % | 53,9 % | 1,000 | 1,000 | 0,23 | 0,33 | 24 | kein Vorteil |
| 25 | commodity_gold_trend_dbc_gld | 4 | 2015-01 | 7,9 | 3,2 % | 0,26 | 0,56 | -15,9 % | 8,9 % | 7,3 % | 14,4 % | 40,3 % | 1,000 | 1,000 | 0,24 | 0,33 | 27 | kein Vorteil |
| 26 | tom_spy_m2_p3_etf | 3 | 2008-02 | 14,8 | 1,8 % | 0,26 | 0,48 | -11,6 % | 4,0 % | 12,0 % | 9,7 % | 21,7 % | 1,000 | 1,000 | 0,18 | 1,00 | 26 | kein Vorteil |
| 27 | faber_gtaa | 3 | 2015-02 | 7,9 | 2,3 % | 0,26 | 0,57 | -11,9 % | 5,2 % | 7,3 % | 10,6 % | 23,7 % | 1,000 | 1,000 | 0,24 | 0,00 | 25 | kein Vorteil |
| 28 | static_multifactor_equal_risk | 2 | 1994-11 | 28,2 | 3,8 % | 0,22 | 0,46 | -59,1 % | 28,9 % | 17,6 % | 55,8 % | 43,1 % | 1,000 | 0,697 | 0,06 | 0,00 | 30 | kein Vorteil |
| 29 | country_value_cape_faber_proxy | 4 | 2015-02 | 7,9 | 2,6 % | 0,19 | 0,57 | -44,2 % | 13,9 % | 7,3 % | 31,4 % | 71,1 % | 1,000 | 1,000 | 0,18 | 0,00 | 28 | kein Vorteil |
| 30 | xtsmom_us_switch_longcash_etf | 3 | 2013-05 | 9,6 | 1,3 % | 0,11 | 0,62 | -33,7 % | 9,6 % | 6,8 % | 24,4 % | 58,4 % | 1,000 | 1,000 | 0,11 | 0,50 | 29 | kein Vorteil |
| 31 | country_etf_xsmom_12_1 | 4 | 2010-03 | 12,8 | 0,4 % | 0,05 | 0,67 | -29,0 % | 14,4 % | 6,5 % | 24,6 % | 56,8 % | 1,000 | 1,000 | 0,05 | 0,67 | 31 | kein Vorteil |
| 32 | mop2012_tsmom_12m_40vol | 3 | 2015-08 | 7,3 | -0,1 % | -0,08 | 0,54 | -18,1 % | 8,3 % | 7,5 % | 16,5 % | 45,2 % | 1,000 | 1,000 | 0,06 | 1,00 | 32 | kein Vorteil |

Spalten: Bench = SPY bzw. US-Gesamtmarkt (French) auf denselben Testtagen. Ulcer/CDaR als Verlusthöhe. p-Werte einseitig, Holm-korrigiert. WF-Rang = Median-Testrang der im Training gewählten Variante (1 = beste im Test, 0 = schlechteste, 0,5 = Auswahl bringt nichts).

## Nachtrag (nach dem Lauf, nicht Teil der Einstufung): Alpha auf Monatsrenditen

Einige French-Strategien buchen Monatsrenditen auf ein Tagesraster. Gegen die tägliche Benchmark ist das Tages-Beta dann fast 0 und der Alpha-Test misst nur die Rohrendite. Kontrolle mit Monatsrenditen (Newey-West), für alle Strategien mit Tages-Alpha-t ≥ 2:

| Strategie | Tages-Beta | Tages-Alpha-t | Monats-Beta | Monats-Alpha-t | Monats-Alpha p. a. |
|---|---|---|---|---|---|
| lowvol_defensive_longonly | 0,01 | 3,55 | 0,64 | 2,45 | 2,9 % |
| sector_etf_top3_12m | 0,52 | 3,24 | 0,57 | 3,09 | 4,7 % |
| tom_spy_m2_p3 | 0,18 | 2,56 | 0,18 | 2,65 | 2,6 % |
| wml_volscaled_ff | 0,02 | 2,53 | -0,13 | 3,14 | 7,0 % |
| halloween_nov_apr_equity | 0,29 | 2,36 | 0,27 | 2,67 | 3,4 % |

## Nicht gerechnet

- bond_composite_3sig_longonly: ProxyError: HTTPSConnectionPool(host='img1.wsimg.com', port=443): Max retries exceeded with url: /blobby/go/e5e77e0b-59d1-44d9-ab25-4763ac982e53/downloads/ie_data.xls (Caus
- bond_composite_3sig_longonly_etf: ProxyError: HTTPSConnectionPool(host='img1.wsimg.com', port=443): Max retries exceeded with url: /blobby/go/e5e77e0b-59d1-44d9-ab25-4763ac982e53/downloads/ie_data.xls (Caus
