# Nacht-Bericht 2026-12-11 (Quant-Lab)

1. Beim Start lag das 5-Std-Limit schon bei 80 % (Stopp bei 85 %), deshalb nur kleine Arbeiten, keine Subagents.
2. LOGBUCH: fehlender Eintrag zu Lite v5.3 nachgetragen (oben, 2026-12-11).
3. `Intraday_Guide_ANLEITUNG.md`: alte Lite-Gruppennamen (Vergleichstabelle, „Lite und Full auf einem Chart“) auf v5.3 umgestellt.
4. Keine Rechnung, kein Code, kein EA geändert. Nichts gepusht, nichts gelöscht, keine Orders.
5. Entscheidungen mit Empfehlung in `Desktop/ENTSCHEIDUNGEN.md` (Abschnitt Quant-Lab): Strategie-Weg (Empfehlung ETF + weniger Exposure), Chart-Test, Push, Ampel-Zeile, antialgorithm.
6. Offen, braucht Eve: TradingView-Anmeldung für den Chart-Test von Lite v5.3, Push-Freigabe, MT5-Neustart/Demokonto.
7. Nächster sinnvoller Schritt nach dem Limit-Reset (17:30): vorab registrierter Lauf „welcher Exposure-Anteil hält p95-MaxDD ≤ 20 %“ (rein Python, Bootstrap aus P5).
8. Die Änderungen aus Punkt 2 und 3 sind noch nicht committet.
9. Nachtrag 12.12. (nach dem Limit-Reset): P6 gerechnet, vorab festgelegt (`results/PREREG_p6_exposure_dd_2026-12-12.md`). Welcher Exposure-Anteil hält p95-MaxDD ≤ 20 %: 0,7 über 10 Jahre, 0,5–0,6 über die volle Länge (f = 1,0 reproduziert P5 exakt). Kosten: Median-CAGR 5,6 % bei f = 0,7 statt 8,0 %. p99 liegt bei 0,7 weiter über 20 %. `pytest tests -W error`: 1271 bestanden. Ergebnis in `results/SUMMARY_p6_exposure_dd.md`, LOGBUCH, HYPOTHESEN, `Desktop/ENTSCHEIDUNGEN.md`. Nichts committet, nichts gepusht, kein Code der Strategie oder des EA geändert.
10. Unabhängige Prüfung von P6 (3 Agenten): exakt nachgerechnet 32/32 Zellen gleich (Abweichung 3,6e-15), frei mit anderem Seed größtes f überall gleich (0,7 / 0,5 / 0,7 / 0,6), Grenzfall L21/32 J. f = 0,6 mit p95 = 20,0015 %. Rechencode korrekt, aber die P6-Tests sind zu lasch (5 Mutanten bestehen, Holdout-Test schreibt Temp-Datei nach `results/`). Befunde an die Autor-Sitzung geschickt, die die Tests nachschärft. f = 0,5 ist der einzige Anteil, der in allen vier Fällen hält.
11. P7 gerechnet, vorher festgelegt (`results/PREREG_p7_risikogleich_2026-12-12.md`). Frage: Was bringt der Korb, wenn der Markt per Cash-Anteil auf dasselbe Drawdown-Risiko gebracht wird? Bei gleichem MaxDD (−16 %) hat der Korb 8,06 %/Jahr, der US-Markt mit Dividenden 4,64 %, also +3,4 Pp. Alle 27 Zellen sind positiv, Sharpe 0,71 gegen 0,49. Urteil: beschreibend vorn, kein Beleg (Rückschau; MaxDD des Korbs 2018–2020, w der Vergleiche von 2008 bestimmt). Gegenprüfung 27/27 Zellen gleich, Tests 19 grün.
