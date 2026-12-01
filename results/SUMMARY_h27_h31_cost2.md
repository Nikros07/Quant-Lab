# Backtest-Ergebnis `h27_h31_cost2` (bis 2022-12-31, Ausführung: open, Kosten ×2.0)

Läufe in diesem Aufruf: 15. Versuche für den Deflated Sharpe (projektweit, Versuchs-Register): **128**. Streuung der Tages-Sharpe über alle Läufe: 1.43e-04. PBO (gemeinsames Fenster ab 2004-01-01, 15 Läufe): **0.78**.

Kosten sind enthalten (5 bps pro Seite Standard), Steuern NICHT. Benchmarks: SPY Buy&Hold, 60/40 (SPY/IEF).

- **SPY** (ab 1993-01): CAGR 9.5%, Vol 18.9%, Sharpe 0.46, MaxDD -55.2%
- **60/40** (ab 2003-02): CAGR 7.7%, Vol 10.6%, Sharpe 0.64, MaxDD -32.5%
- **MKT** (ab 1926-07): CAGR 9.8%, Vol 17.5%, Sharpe 0.45, MaxDD -84.1%

## Rangliste nach Sharpe

| Lauf | Fam. | ab | Jahre | CAGR | Vol | Sharpe | MaxDD | ΔSharpe vs SPY (90%-KI) | p | 5J-Fenster>SPY | DSR | Umsatz/J | Kosten/J |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| industry_lead_combo_htv | predictive_combo | 1946-08 | 76.3 | 10.0% | 11.7% | 0.56 | -35.3% | 0.05 (-0.05…0.15) | 0.198 | 45% | 0.689 | 1.2 | 0.23% |
| industry_lead_combo_htv:sign | predictive_combo | 1946-08 | 76.3 | 10.9% | 13.9% | 0.55 | -52.3% | 0.04 (-0.03…0.12) | 0.191 | 52% | 0.669 | 0.4 | 0.08% |
| industry_lead_combo_htv:above_hm | predictive_combo | 1946-08 | 76.3 | 8.2% | 9.1% | 0.50 | -30.5% | -0.00 (-0.18…0.18) | 0.501 | 29% | 0.516 | 2.9 | 0.57% |
| avg_correlation_pollet_wilson:half | structure_timing | 1936-08 | 86.3 | 9.5% | 13.6% | 0.50 | -52.3% | -0.01 (-0.06…0.05) | 0.571 | 41% | 0.467 | 0.5 | 0.10% |
| industry_seasonality_klm:long_only | seasonality_xs | 1946-07 | 76.4 | 11.3% | 17.3% | 0.49 | -54.2% | -0.01 (-0.12…0.09) | 0.556 | 64% | 0.475 | 9.9 | 1.99% |
| avg_correlation_pollet_wilson | structure_timing | 1936-08 | 86.3 | 8.4% | 12.8% | 0.44 | -50.0% | -0.06 (-0.17…0.05) | 0.807 | 38% | 0.271 | 0.9 | 0.19% |
| vrp_timing_btz:pos | volpremium_timing | 1996-02 | 26.8 | 8.0% | 16.8% | 0.43 | -45.1% | -0.00 (-0.14…0.15) | 0.500 | 48% | 0.356 | 1.3 | 0.27% |
| vrp_timing_btz:half | volpremium_timing | 1996-02 | 26.8 | 7.4% | 16.2% | 0.40 | -47.6% | -0.03 (-0.12…0.07) | 0.662 | 32% | 0.307 | 1.3 | 0.25% |
| avg_correlation_pollet_wilson:w21 | structure_timing | 1936-06 | 86.5 | 7.1% | 12.9% | 0.35 | -51.6% | -0.16 (-0.27…-0.04) | 0.985 | 23% | 0.074 | 1.8 | 0.35% |
| absorption_ratio_kritzman:binary | structure_timing | 1929-01 | 94.0 | 7.1% | 14.1% | 0.34 | -82.3% | -0.08 (-0.19…0.04) | 0.890 | 28% | 0.050 | 0.7 | 0.14% |
| absorption_ratio_kritzman | structure_timing | 1929-01 | 94.0 | 6.3% | 10.7% | 0.33 | -70.5% | -0.08 (-0.20…0.04) | 0.871 | 23% | 0.047 | 0.7 | 0.13% |
| vrp_timing_btz | volpremium_timing | 1996-02 | 26.8 | 5.7% | 14.9% | 0.31 | -39.5% | -0.11 (-0.30…0.10) | 0.813 | 30% | 0.174 | 2.5 | 0.50% |
| absorption_ratio_kritzman:bands15 | structure_timing | 1929-01 | 94.0 | 5.4% | 10.1% | 0.26 | -64.3% | -0.16 (-0.25…-0.06) | 0.994 | 18% | 0.009 | 0.8 | 0.15% |
| industry_seasonality_klm:n4 | seasonality_xs | 1946-07 | 76.4 | 4.6% | 9.6% | 0.13 | -69.7% | -0.37 (-0.69…-0.10) | 0.977 | 23% | 0.001 | 16.9 | 3.38% |
| industry_seasonality_klm | seasonality_xs | 1946-07 | 76.4 | 4.1% | 13.7% | 0.09 | -89.8% | -0.41 (-0.72…-0.14) | 0.991 | 31% | 0.000 | 19.9 | 3.98% |

## Nach deutscher Steuer (Abgeltungsteuer, Teilfreistellung, Verkauf zum Schluss angenommen)

| Lauf | CAGR vor Steuer | CAGR nach Steuer | Steuerlast p.a. | Sharpe nach Steuer | SPY CAGR nach Steuer | Überrendite nach Steuer |
|---|---|---|---|---|---|---|
| industry_lead_combo_htv:sign | 10.9% | 9.6% | 1.33% | 0.46 | 10.5% | -0.9% |
| industry_seasonality_klm:long_only | 11.3% | 9.3% | 1.99% | 0.39 | 10.4% | -1.1% |
| industry_lead_combo_htv | 10.0% | 8.6% | 1.39% | 0.44 | 10.5% | -1.9% |
| avg_correlation_pollet_wilson:half | 9.5% | 8.1% | 1.41% | 0.40 | 10.1% | -2.0% |
| avg_correlation_pollet_wilson | 8.4% | 7.1% | 1.26% | 0.34 | 10.1% | -3.0% |
| industry_lead_combo_htv:above_hm | 8.2% | 7.0% | 1.13% | 0.38 | 10.5% | -3.5% |
| vrp_timing_btz:pos | 8.0% | 6.7% | 1.31% | 0.35 | 8.0% | -1.3% |
| vrp_timing_btz:half | 7.4% | 6.2% | 1.15% | 0.33 | 8.0% | -1.8% |
| absorption_ratio_kritzman:binary | 7.1% | 6.1% | 0.98% | 0.27 | 9.1% | -3.0% |
| avg_correlation_pollet_wilson:w21 | 7.1% | 6.1% | 1.06% | 0.27 | 10.2% | -4.1% |
| absorption_ratio_kritzman | 6.3% | 5.5% | 0.81% | 0.26 | 9.1% | -3.6% |
| vrp_timing_btz | 5.7% | 4.9% | 0.83% | 0.26 | 8.0% | -3.1% |
| absorption_ratio_kritzman:bands15 | 5.4% | 4.7% | 0.67% | 0.20 | 9.1% | -4.4% |
| industry_seasonality_klm:n4 | 4.6% | 3.8% | 0.71% | 0.06 | 10.4% | -6.6% |
| industry_seasonality_klm | 4.1% | 3.2% | 0.92% | 0.03 | 10.4% | -7.3% |

## Pflicht-Kontrollen (Basisläufe)

Zufalls-Einstiege: 0 Läufe je Strategie mit gleicher Investitionsquote und gleicher Zahl von Ein- und Ausstiegen an zufälligen Terminen; p = Anteil mit mindestens so hohem Sharpe, leer bei Strategien ohne Ausstieg. Verlost wird nur, ob überhaupt investiert ist: Bei Mehrtitel- oder gestuften Strategien bleiben Titelauswahl und Gewichtsstufen die der Strategie, p prüft dann nur das Timing der Cash-Phasen. 1/N: gleich gewichtet über die gehandelten Ticker, monatlich. β-Mix: β·Benchmark + (1−β)·RF mit β aus Überrenditen (bei β > 0 hat er den Sharpe der Benchmark, bei β < 0 den negativen; dort ist Alpha-t der Maßstab). Alpha-t: gegen die Benchmark, Newey-West. Den Sharpe mit Ausführung `close_next` hat die CSV für alle Läufe (`sharpe_other_exec`).

| Lauf | Bench | Sharpe | Sharpe close_next | p Zufall | Sharpe 1/N | Sharpe β-Mix | Alpha-t (NW) |
|---|---|---|---|---|---|---|---|
| industry_lead_combo_htv | MKT | 0.56 | 0.56 | – | 0.51 | 0.51 | 1.97 |
| avg_correlation_pollet_wilson | MKT | 0.44 | 0.44 | – | 0.50 | 0.50 | 0.41 |
| absorption_ratio_kritzman | MKT | 0.33 | 0.33 | – | 0.42 | 0.42 | 0.27 |
| vrp_timing_btz | SPY | 0.31 | 0.30 | – | 0.43 | 0.43 | -0.06 |
| industry_seasonality_klm | MKT | 0.09 | 0.09 | – | 0.53 | 0.50 | 0.73 |