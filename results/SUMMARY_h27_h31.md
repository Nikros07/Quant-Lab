# Backtest-Ergebnis `h27_h31` (bis 2022-12-31, Ausführung: open, Kosten ×1.0)

Läufe in diesem Aufruf: 15. Versuche für den Deflated Sharpe (projektweit, Versuchs-Register): **128**. Streuung der Tages-Sharpe über alle Läufe: 1.43e-04. PBO (gemeinsames Fenster ab 2004-01-01, 15 Läufe): **0.79**.

Kosten sind enthalten (5 bps pro Seite Standard), Steuern NICHT. Benchmarks: SPY Buy&Hold, 60/40 (SPY/IEF).

- **SPY** (ab 1993-01): CAGR 9.5%, Vol 18.9%, Sharpe 0.46, MaxDD -55.2%
- **60/40** (ab 2003-02): CAGR 7.7%, Vol 10.6%, Sharpe 0.64, MaxDD -32.5%
- **MKT** (ab 1926-07): CAGR 9.8%, Vol 17.5%, Sharpe 0.45, MaxDD -84.1%

## Rangliste nach Sharpe

| Lauf | Fam. | ab | Jahre | CAGR | Vol | Sharpe | MaxDD | ΔSharpe vs SPY (90%-KI) | p | 5J-Fenster>SPY | DSR | Umsatz/J | Kosten/J |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| industry_lead_combo_htv | predictive_combo | 1946-08 | 76.3 | 10.1% | 11.7% | 0.57 | -34.9% | 0.06 (-0.04…0.16) | 0.155 | 48% | 0.718 | 1.2 | 0.12% |
| industry_lead_combo_htv:sign | predictive_combo | 1946-08 | 76.3 | 11.0% | 13.9% | 0.55 | -52.1% | 0.05 (-0.03…0.13) | 0.166 | 56% | 0.677 | 0.4 | 0.04% |
| industry_seasonality_klm:long_only | seasonality_xs | 1946-07 | 76.4 | 12.4% | 17.3% | 0.55 | -53.4% | 0.05 (-0.06…0.15) | 0.219 | 67% | 0.669 | 9.9 | 0.99% |
| industry_lead_combo_htv:above_hm | predictive_combo | 1946-08 | 76.3 | 8.5% | 9.1% | 0.54 | -30.3% | 0.03 (-0.15…0.21) | 0.392 | 30% | 0.623 | 2.9 | 0.29% |
| avg_correlation_pollet_wilson:half | structure_timing | 1936-08 | 86.3 | 9.5% | 13.6% | 0.50 | -52.3% | -0.00 (-0.06…0.05) | 0.537 | 45% | 0.480 | 0.5 | 0.05% |
| avg_correlation_pollet_wilson | structure_timing | 1936-08 | 86.3 | 8.5% | 12.8% | 0.45 | -49.9% | -0.06 (-0.17…0.06) | 0.781 | 44% | 0.293 | 0.9 | 0.09% |
| vrp_timing_btz:pos | volpremium_timing | 1996-02 | 26.8 | 8.2% | 16.8% | 0.43 | -44.9% | 0.01 (-0.13…0.16) | 0.468 | 48% | 0.372 | 1.3 | 0.13% |
| vrp_timing_btz:half | volpremium_timing | 1996-02 | 26.8 | 7.5% | 16.2% | 0.41 | -47.5% | -0.02 (-0.11…0.07) | 0.607 | 34% | 0.321 | 1.3 | 0.13% |
| avg_correlation_pollet_wilson:w21 | structure_timing | 1936-06 | 86.5 | 7.3% | 12.9% | 0.36 | -51.5% | -0.14 (-0.26…-0.03) | 0.978 | 24% | 0.093 | 1.8 | 0.18% |
| absorption_ratio_kritzman:binary | structure_timing | 1929-01 | 94.0 | 7.2% | 14.1% | 0.34 | -82.2% | -0.08 (-0.18…0.04) | 0.875 | 28% | 0.055 | 0.7 | 0.07% |
| absorption_ratio_kritzman | structure_timing | 1929-01 | 94.0 | 6.4% | 10.7% | 0.34 | -70.5% | -0.08 (-0.19…0.05) | 0.848 | 23% | 0.054 | 0.7 | 0.07% |
| vrp_timing_btz | volpremium_timing | 1996-02 | 26.8 | 6.0% | 14.9% | 0.33 | -39.3% | -0.09 (-0.28…0.11) | 0.766 | 32% | 0.197 | 2.5 | 0.25% |
| industry_seasonality_klm:n4 | seasonality_xs | 1946-07 | 76.4 | 6.3% | 9.6% | 0.30 | -56.4% | -0.20 (-0.50…0.08) | 0.856 | 29% | 0.044 | 16.9 | 1.69% |
| absorption_ratio_kritzman:bands15 | structure_timing | 1929-01 | 94.0 | 5.4% | 10.1% | 0.27 | -64.2% | -0.15 (-0.24…-0.05) | 0.994 | 19% | 0.011 | 0.8 | 0.08% |
| industry_seasonality_klm | seasonality_xs | 1946-07 | 76.4 | 6.2% | 13.6% | 0.24 | -84.3% | -0.26 (-0.57…0.00) | 0.931 | 36% | 0.011 | 19.9 | 1.99% |

## Nach deutscher Steuer (Abgeltungsteuer, Teilfreistellung, Verkauf zum Schluss angenommen)

| Lauf | CAGR vor Steuer | CAGR nach Steuer | Steuerlast p.a. | Sharpe nach Steuer | SPY CAGR nach Steuer | Überrendite nach Steuer |
|---|---|---|---|---|---|---|
| industry_seasonality_klm:long_only | 12.4% | 10.2% | 2.18% | 0.43 | 10.4% | -0.2% |
| industry_lead_combo_htv:sign | 11.0% | 9.6% | 1.34% | 0.46 | 10.5% | -0.9% |
| industry_lead_combo_htv | 10.1% | 8.7% | 1.41% | 0.45 | 10.5% | -1.8% |
| avg_correlation_pollet_wilson:half | 9.5% | 8.1% | 1.42% | 0.40 | 10.1% | -2.0% |
| industry_lead_combo_htv:above_hm | 8.5% | 7.3% | 1.18% | 0.41 | 10.5% | -3.2% |
| avg_correlation_pollet_wilson | 8.5% | 7.2% | 1.28% | 0.35 | 10.1% | -2.9% |
| vrp_timing_btz:pos | 8.2% | 6.8% | 1.33% | 0.36 | 8.0% | -1.2% |
| vrp_timing_btz:half | 7.5% | 6.4% | 1.18% | 0.34 | 8.0% | -1.7% |
| avg_correlation_pollet_wilson:w21 | 7.3% | 6.2% | 1.09% | 0.28 | 10.2% | -3.9% |
| absorption_ratio_kritzman:binary | 7.2% | 6.2% | 0.99% | 0.27 | 9.1% | -2.9% |
| absorption_ratio_kritzman | 6.4% | 5.5% | 0.82% | 0.27 | 9.1% | -3.5% |
| industry_seasonality_klm:n4 | 6.3% | 5.5% | 0.86% | 0.22 | 10.4% | -4.9% |
| vrp_timing_btz | 6.0% | 5.1% | 0.88% | 0.27 | 8.0% | -2.9% |
| industry_seasonality_klm | 6.2% | 5.1% | 1.07% | 0.16 | 10.4% | -5.3% |
| absorption_ratio_kritzman:bands15 | 5.4% | 4.8% | 0.68% | 0.20 | 9.1% | -4.3% |

## Pflicht-Kontrollen (Basisläufe)

Zufalls-Einstiege: 60 Läufe je Strategie mit gleicher Investitionsquote und gleicher Zahl von Ein- und Ausstiegen an zufälligen Terminen; p = Anteil mit mindestens so hohem Sharpe, leer bei Strategien ohne Ausstieg. Verlost wird nur, ob überhaupt investiert ist: Bei Mehrtitel- oder gestuften Strategien bleiben Titelauswahl und Gewichtsstufen die der Strategie, p prüft dann nur das Timing der Cash-Phasen. 1/N: gleich gewichtet über die gehandelten Ticker, monatlich. β-Mix: β·Benchmark + (1−β)·RF mit β aus Überrenditen (bei β > 0 hat er den Sharpe der Benchmark, bei β < 0 den negativen; dort ist Alpha-t der Maßstab). Alpha-t: gegen die Benchmark, Newey-West. Den Sharpe mit Ausführung `close_next` hat die CSV für alle Läufe (`sharpe_other_exec`).

| Lauf | Bench | Sharpe | Sharpe close_next | p Zufall | Sharpe 1/N | Sharpe β-Mix | Alpha-t (NW) |
|---|---|---|---|---|---|---|---|
| industry_lead_combo_htv | MKT | 0.57 | 0.57 | 0.00 | 0.51 | 0.51 | 2.12 |
| avg_correlation_pollet_wilson | MKT | 0.45 | 0.45 | 0.12 | 0.50 | 0.50 | 0.52 |
| absorption_ratio_kritzman | MKT | 0.34 | 0.34 | 0.75 | 0.42 | 0.42 | 0.35 |
| vrp_timing_btz | SPY | 0.33 | 0.32 | 0.45 | 0.43 | 0.43 | 0.08 |
| industry_seasonality_klm | MKT | 0.24 | 0.24 | – | 0.53 | 0.50 | 1.95 |