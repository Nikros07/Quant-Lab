# Bewertung der 50 neuen Strategie-Ideen (H-NS1–50)

Stand 2026-12-02, Reviewer/Risk-Manager. Methode: jede Idee mit ganzen Zahlen 1–5 in sechs Kriterien bewertet: E = Edge-Plausibilität (Mechanismus, wer verliert Geld), T = Testbarkeit ohne Look-ahead, D = Datenverfügbarkeit (Yahoo/Ken French ja; FRED/CFTC/Shiller gesperrt; Intraday und EDGAR-Parsing abgewertet), R = Robustheit (wenig Parameter, genug unabhängige Ereignisse), K = Kosten/Steuer-Tauglichkeit, U = Umsetzbarkeit in Pine/MQL5. Gesamt = (2·E + T + D + R + K + U) / 7, eine Nachkommastelle; 5 = sehr gut.
Die Bewertung ist streng und bewusst vor jedem Test erfolgt: ein hoher Gesamtscore heißt nur "billig und sauber prüfbar", nicht "hat Edge". Mit 50 zusätzlichen Hypothesen steigt die Mehrfachtest-Hürde (Deflated Sharpe/PBO) erheblich; deshalb nur wenige Ideen jetzt testen, alle Läufe in `results/trials.json` zählen, Holdout ab 2023-01-01 bleibt zu. Empfehlung: TESTEN = Prüfstand jetzt, SPÄTER = erst wenn Kapazität/Daten da, STREICHEN = nicht weiterverfolgen. Elliott/Harmonik/Fibonacci/Gann (H-NS39–44, 47, 48) dürfen nur als Zufallskontrolle der Pivot-Logik mitgezählt werden, nicht als Handelsidee.

## Tabelle

| Nr | Titel — Kritik | Familie | E | T | D | R | K | U | Gesamt | Doppelung | Empf. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Squeeze-Breakout (BB in Keltner) — Klassisches Einzelchart-Rezept mit 6-Tage/1,5-ATR-Stellschrauben; wenige Signale, Fehlausbrüche. | Technik | 2 | 3 | 5 | 2 | 3 | 5 | 3.1 | nein (Nähe H-NS6, H-NS2) | SPÄTER |
| 2 | NR7/Inside-Day Stop-Einstieg — Fill-Reihenfolge im Tagesbacktest unsichtbar, Edge nach Spread ~0. | Technik | 1 | 2 | 5 | 2 | 2 | 4 | 2.4 | ja: H-NS1/NS6 (Ausbruch), H-AA4 verwandt | STREICHEN |
| 3 | Connors RSI(2) + SMA200 — Bekannte, nach 2015 erodierte Liquiditätsprämie, aber sauberer Mechanismus und billig testbar. | Technik | 3 | 5 | 5 | 3 | 4 | 5 | 4.0 | teils: H-NS5, H-NS11 (Reversal); nicht in HYPOTHESEN | TESTEN ★Top-6 |
| 4 | Gap-Fill Abwärts-Gap — Eröffnungskurs-Slippage frisst den Effekt; Gap nur bei Open bekannt, Fills unrealistisch. | Technik | 2 | 4 | 5 | 2 | 2 | 4 | 3.0 | nein | SPÄTER |
| 5 | IBS + Bollinger-Unterband — Mini-Edge im Index, praktisch H-NS3 mit anderer Kerzenformel; nur Korrelationsvergleich lohnt. | Technik | 3 | 5 | 5 | 3 | 4 | 5 | 4.0 | ja: H-NS3 (Signale stark korreliert) | SPÄTER |
| 6 | Donchian-55 mit Volumen/Kompression — Filterkombinatorik, Gewinn aus wenigen Trades; Trendfolge ist hier bereits Baseline. | Technik | 2 | 4 | 4 | 2 | 4 | 4 | 3.1 | ja: H5–H10 Trendfilter, widerlegte Trend-Ensembles | SPÄTER |
| 7 | Opening-Range-Breakout 30 Min — Braucht 5-Min-Daten, die gratis/Cloud nicht verfügbar sind; Intraday bereits mehrfach ohne Erfolg. | Technik | 3 | 3 | 1 | 2 | 2 | 4 | 2.6 | ja: Intraday Guide v5 (H-ID1–4) | STREICHEN |
| 8 | Anchored VWAP Pullback — Anker frei wählbar, Tages-OHLC verzerrt VWAP; Wirkung vermutlich nur Trend-Beta. | Technik | 2 | 3 | 4 | 2 | 3 | 3 | 2.7 | nein (Nähe SMA-Pullback) | SPÄTER |
| 9 | Volumen-Kapitulation — Mechanismus plausibel, aber effektiv ~3 Krisencluster; statistisch nicht beweisbar. | Technik | 3 | 4 | 5 | 1 | 4 | 4 | 3.4 | teils: H-NS34, H-NS3 | SPÄTER |
| 10 | Key-Reversal/Outside-Day — Candlestick-Mining; nur 1 Muster vorab, Erwartung null. | Technik | 1 | 5 | 5 | 2 | 3 | 5 | 3.1 | ja: H-AA4 (Stop-Hunt-Fade) fast identisch | STREICHEN |
| 11 | Wochen-Supertrend + Tages-Pullback — Zusatzinfo gegenüber 5d-Tief+SMA200 gering; Wochen-Aggregation Look-ahead-Falle. | Technik | 2 | 3 | 5 | 2 | 3 | 4 | 3.0 | ja: H-NS3, MA12/Trendfilter | STREICHEN |
| 12 | Intermarket HYG/IEF Aktien-Schutz — Kreditmärkte führen plausibel, nur ~19 Jahre/5 Episoden; wird mit H-NS19 zusammengelegt. | Technik | 3 | 4 | 5 | 2 | 4 | 5 | 3.7 | ja: H-NS19 (gleiches Signal), H-MA1 (Kredit als GA-Merkmal) | SPÄTER |
| 13 | Market Profile 80%-Value-Area — Intraday-Daten nicht beschaffbar, TPO-Definition uneinheitlich, behauptete 70-80 % unglaubwürdig. | Technik | 2 | 2 | 1 | 2 | 2 | 3 | 2.0 | ja: Intraday Guide v5 | STREICHEN |
| 14 | Ichimoku-Kumo-Breakout — Langsamer Trendfilter in Kostüm; Wolken-Shift ist Look-ahead-Falle. | Technik | 2 | 3 | 5 | 3 | 4 | 5 | 3.4 | ja: MA12/SMA-Ensemble (H5–H10) | SPÄTER |
| 15 | Zinskurven-Inversion (verzögert) — Plausibel, aber 3-4 Episoden; höchstens Risikopuffer, nie statistisch belegbar. | Makro | 3 | 4 | 4 | 1 | 5 | 4 | 3.4 | teils: H-MA1 (Kurve als GA-Merkmal) | SPÄTER |
| 16 | Re-Steepening nach Inversion — Praktisch Einzelbeobachtungen, Look-back-Bedingung ist selbst ein Parameter. | Makro | 2 | 4 | 4 | 1 | 5 | 4 | 3.1 | ja: H-NS15 (gleiche Kurve), H-MA1 | STREICHEN |
| 17 | TIP/IEF steuert Growth vs. Value — Proxy mischt Breakeven und Realzins, Effekt instabil; Vergleich nur gegen 50/50. | Makro | 2 | 4 | 5 | 2 | 4 | 4 | 3.3 | nein | SPÄTER |
| 18 | Breakeven-Impuls für Rohstoffe — Korreliert mit Ölpreis, also verkleideter Rohstoff-Trend; MA12 auf DBC ist Pflichtgegner. | Makro | 2 | 4 | 5 | 2 | 4 | 4 | 3.3 | ja: H-NS17 (gleicher Proxy), Trendfilter auf DBC | SPÄTER |
| 19 | Kreditspread-Notbremse HYG/IEF — Genug Tagesdaten, Drawdown-Schutz (Erfolgsfall 2) möglich; nur ~2 echte Krisen. | Makro | 3 | 4 | 5 | 2 | 4 | 5 | 3.7 | ja: H-NS12 (gleiches Signal), H-MA1 | TESTEN ★Top-6 |
| 20 | Dollar-Zyklus -> EEM/SPY — Dollar-Trend ist ein Trendfilter, EEM-MA12 vermutlich gleichwertig; 3-4 Zyklen. | Makro | 2 | 5 | 5 | 2 | 4 | 5 | 3.6 | ja: Trendfilter (Dollar-MA12 ist Trend) | SPÄTER |
| 21 | Kupfer/Gold -> TLT vs. IEF — Roll-Artefakte der Futures, Scheinzusammenhang wahrscheinlich. | Makro | 2 | 3 | 4 | 2 | 4 | 4 | 3.0 | teils: H-MA1 (Kupfer/Gold Merkmal) | STREICHEN |
| 22 | SHY-Impuls als Risiko-Schalter — Selbst laut Autor schwächste Idee; 75 %-Marktzeit-Placebo schlägt es wohl. | Makro | 1 | 4 | 5 | 2 | 4 | 5 | 3.1 | teils: H-MA1 | STREICHEN |
| 23 | Ölpreis-Schock-Regel — 4 Episoden, WTI-Negativpreis-Bereinigung nötig; nicht belegbar. | Makro | 2 | 3 | 4 | 1 | 5 | 4 | 3.0 | nein | STREICHEN |
| 24 | AUD-Carry mit VIX-Filter — Long-only ohne Short ist kein Carry-Differenzial; Steuer auf FX unklar. | Makro | 2 | 4 | 4 | 2 | 4 | 4 | 3.1 | nein | SPÄTER |
| 25 | Länder-Rotation 6M-Momentum Top-2 — Meiste Beobachtungen der Gruppe, dokumentierte Prämie; Umschlag/Steuer und Überlappung mit MA12-Korb prüfen. | Makro | 3 | 5 | 5 | 4 | 3 | 4 | 3.9 | ja: H-MS1/H-MS2 (Querschnitts-Momentum), H5/H6 (Märkte) | TESTEN ★Top-6 |
| 26 | Sektorrotation per Kurve+Kupfer — Zwei Proxys, vier Zustände: leicht Zufall. | Makro | 2 | 4 | 4 | 2 | 3 | 4 | 3.0 | teils: H31, H28 (Branchen), H-MA1 | SPÄTER |
| 27 | Earnings-Gap-Fortsetzung (PEAD) — Überlebens-Verzerrung und EDGAR-Join aufwendig, PEAD in Large Caps weitgehend weg. | News | 3 | 3 | 2 | 3 | 3 | 2 | 2.7 | nein | SPÄTER |
| 28 | Pre-FOMC-Drift — Publizierter Effekt seit 2015 geschwunden, ~200 Ereignisse, Termine von Hand zu erfassen. | News | 3 | 4 | 3 | 2 | 3 | 5 | 3.3 | teils: H-NS30 (FOMC ist Teilmenge), H-AA1 | SPÄTER |
| 29 | FOMC-Zykluswoche (gerade Wochen) — Mechanismus unklar; Out-of-sample 2016-2026 ist der eigentliche Test, Termine nötig. | News | 2 | 4 | 3 | 3 | 3 | 5 | 3.1 | teils: H-NS28 | SPÄTER |
| 30 | Makro-Ankündigungstage (NFP/CPI/FOMC) — Drei Ereignisarten = drei Trials, Termine nicht verfügbar, Rundlauf-Kosten pro Tag. | News | 2 | 3 | 2 | 2 | 2 | 4 | 2.4 | ja: H-NS28 (FOMC-Anteil) | STREICHEN |
| 31 | Insider-Cluster-Käufe (Form 4) — Bester Mechanismus der Gruppe, aber Small-Cap-Spread, Überlebens-Verzerrung und SEC-Pipeline; nicht in Pine/MQL5. | News | 4 | 3 | 3 | 3 | 2 | 1 | 2.9 | nein | SPÄTER |
| 32 | Rückkauf-Ankündigung (8-K) — Textparsing fehleranfällig, Effekt in neueren Studien klein. | News | 3 | 2 | 2 | 3 | 3 | 1 | 2.4 | nein | STREICHEN |
| 33 | Dividendenerhöhung am Ex-Tag — Signal kommt Wochen nach der Ankündigung, Reaktion schon gelaufen; Qualitätsfaktor-Verwechslung. | News | 2 | 3 | 4 | 3 | 3 | 2 | 2.7 | nein | STREICHEN |
| 34 | Panik-Kauf nach Crash-Tagen (VIX>30) — Liquiditätsprämie plausibel und trivial testbar, aber ~30 Cluster, 2008 kauft viel zu früh. | News | 3 | 5 | 5 | 1 | 5 | 5 | 3.9 | teils: H-NS9, H-NS3, H-MA1 (VIX) | TESTEN ★Top-6 |
| 35 | Geopolitik-Schock via GDELT — Rauschdaten, Parser-Drift, 20-40 Ereignisse, Cloud-Zugang ungeprüft. | News | 1 | 2 | 2 | 1 | 4 | 1 | 1.7 | teils: H-NS34 | STREICHEN |
| 36 | Wikipedia-Aufmerksamkeits-Spitze — Nur 11 Jahre Daten, ca. 20 Spitzen, Artikelwahl frei. | News | 1 | 3 | 3 | 1 | 4 | 1 | 2.0 | teils: H-NS34 | STREICHEN |
| 37 | Wetter-Schock -> Mais (Open-Meteo) — ERA5-Reanalyse enthält Zukunftswissen, 2012 treibt alles, ETF-Contango. | News | 2 | 3 | 3 | 1 | 3 | 1 | 2.1 | nein (Kalshi-Wetter H5–H8 ist anderes Thema) | STREICHEN |
| 38 | Feiertags-/Brückentag-Effekt — Effekt laut Literatur weg; als billiger Kalender-Placebo trotzdem nützlich. | News | 2 | 5 | 5 | 3 | 4 | 5 | 3.7 | teils: H28 (Saison), H-AA6 | SPÄTER |
| 39 | Elliott: Welle-3-Einstieg (Fib 0,382-0,618) — Verkleideter Dip-Kauf im Trend; nur als Zufallskontrolle mit Fib- vs. Zufallsfenster sinnvoll. | Wellen | 1 | 3 | 5 | 2 | 3 | 3 | 2.6 | ja: H-NS41/42/43 (gleiche Pivot-Logik) | TESTEN ★Top-6 |
| 40 | Elliott: Welle-5-Erschöpfung (Cash) — <15 Treffer pro Markt, Zählung uneindeutig; Drawdown-Overlay-Hoffnung gering. | Wellen | 1 | 3 | 5 | 1 | 4 | 3 | 2.6 | teils: H-RK/H13 (Drawdown-Bremse) | SPÄTER |
| 41 | Elliott: Ende der ABC-Korrektur — C/A-Fenster 0,9-1,7 passt fast jede Korrektur. | Wellen | 1 | 3 | 5 | 2 | 3 | 3 | 2.6 | ja: H-NS39, H-NS3 (Dip im Trend) | SPÄTER |
| 42 | Harmonische Muster (Gartley/Bat) — ±3 % Toleranz trifft fast jede Pivotfolge, höchste Mehrfachtest-Last, kein Mechanismus. | Wellen | 1 | 2 | 5 | 1 | 3 | 2 | 2.1 | ja: H-NS39/41/43 (Pivot-Raster) | STREICHEN |
| 43 | Fibonacci-Retracement als Kontrolltest — Echte Nullhypothese-Messung statt Strategie; zählt als Kontrolle, nicht als Handelsidee. | Wellen | 1 | 4 | 5 | 3 | 3 | 2 | 2.7 | ja: Basis von H-NS39/41/42 | SPÄTER |
| 44 | Fibonacci-Zeitzonen — Zahlen-Mystik; ±1 Tag deckt 17 % der Tage, nur als Negativ-Kontrolle zählbar. | Wellen | 1 | 4 | 5 | 2 | 4 | 2 | 2.7 | ja: H-NS43 (gleiches Dogma) | SPÄTER |
| 45 | Hurst-Exponent als Regime-Schalter — H-Schätzung ist extrem verrauscht; reiner Overlay auf MA12, Erfolgsfall-2-Chance klein. | Wellen | 2 | 4 | 5 | 2 | 4 | 3 | 3.1 | teils: H-MA1/H-MA2 (Regimefilter), MA12 | TESTEN ★Top-6 |
| 46 | Zyklus-Phase (Fourier/Hilbert) — Spektrum von Preisen ≈ rosa Rauschen, Randeffekt täuscht Vorhersage vor. | Wellen | 1 | 3 | 5 | 2 | 2 | 3 | 2.4 | nein | STREICHEN |
| 47 | Chartformationen (Kopf-Schulter/Dreieck/Flagge) — Toleranzen sind Stellschrauben, drei Formationen = drei Trials; Doppel zum Donchian-Ausbruch. | Wellen | 1 | 2 | 5 | 1 | 3 | 2 | 2.1 | ja: H-NS6 (Breakout), H-AA4 | STREICHEN |
| 48 | Gann/Runde Zahlen als S/R — Einziger dieser Gruppe mit belegbarem Rundzahl-Cluster, im Index kaum Effekt; Fake-Level-Placebo sauber. | Wellen | 2 | 4 | 5 | 2 | 3 | 4 | 3.1 | nein | SPÄTER |
| 49 | Wyckoff-Akkumulation — Fünfstufige Sequenz, <10 Ereignisse pro Markt: nicht testbar. | Wellen | 2 | 2 | 4 | 1 | 4 | 2 | 2.4 | ja: H-NS9, H-NS10 | STREICHEN |
| 50 | Dow-Theorie-Bestätigung (2 Indizes) — Pivot-Verzögerung 4-8 Wochen, wenige Regimewechsel; höchstens Drawdown-Variante des Trendfilters. | Wellen | 2 | 3 | 4 | 2 | 4 | 4 | 3.0 | ja: MA12-Trendfilter, H6 | SPÄTER |


## Rangliste Top-10 nach Gesamtscore

1. H-NS3 Connors RSI(2) + SMA200 — 4.0
2. H-NS5 IBS + Bollinger-Unterband — 4.0
3. H-NS25 Länder-Rotation 6M-Momentum Top-2 — 3.9
4. H-NS34 Panik-Kauf nach Crash-Tagen (VIX>30) — 3.9
5. H-NS12 Intermarket HYG/IEF Aktien-Schutz — 3.7
6. H-NS19 Kreditspread-Notbremse HYG/IEF — 3.7
7. H-NS38 Feiertags-/Brückentag-Effekt — 3.7
8. H-NS20 Dollar-Zyklus -> EEM/SPY — 3.6
9. H-NS9 Volumen-Kapitulation — 3.4
10. H-NS14 Ichimoku-Kumo-Breakout — 3.4

Hinweis: Rang 1–10 ist rein rechnerisch und stark von billiger Testbarkeit getrieben; H-NS5 ist fast ein Doppel von H-NS3, H-NS12 ein Doppel von H-NS19.

## Top-6 zum Vorab-Test (je <100 Zeilen Python mit Yahoo-Tagesdaten)

Auswahl gemischt nach Familie (Technik, Makro x2, News/Ereignis, Wellen/Muster x2), nicht nur nach Score; Pflichtvergleiche: Buy&Hold, MA12-Korb, Zufalls-/Placebo-Timing gleicher Marktzeit, Kosten + Abgeltungssteuer, alle sechs im Trial-Zähler.

1. **H-NS3 (Technik, 4.0)** — Connors RSI(2): billigste, eindeutigste Kurzfrist-Mean-Reversion mit klarem Liquiditätsprämien-Mechanismus; ersetzt H-NS5/H-NS11 als einziger Vertreter.
2. **H-NS19 (Makro, 3.7)** — Kreditspread-Notbremse HYG/IEF: täglich genug Daten, direkter Test auf Erfolgsfall 2 (Drawdown); H-NS12 wird darin mitgeprüft, nicht separat.
3. **H-NS25 (Makro, 3.9)** — Länder-Rotation Top-2: mit Abstand die meisten unabhängigen Beobachtungen der Makro-Gruppe und Gegenprobe zum MA12-Korb (Zusatznutzen oder Doppel zu H-MS1).
4. **H-NS34 (News/Ereignis, 3.9)** — Panik-Kauf nach Crash-Tagen: Ereignis-Bootstrap mit Cluster-Leave-out, trivial testbar; Ehrlichkeitstest, ob wenige Krisen alles tragen.
5. **H-NS39 (Wellen/Elliott, 2.6)** — Elliott-Welle-3: als Zufalls-Kontrolltest gedacht (Fib-Fenster 0,382–0,618 gegen Zufallsfenster 0,15–0,35 und Zufalls-Swings); kalibriert zugleich H-NS41–44.
6. **H-NS45 (Wellen/Zyklen, 3.1)** — Hurst-Regime als Overlay auf MA12: einzige Idee der Wellen-Gruppe mit realistischer Erfolgsfall-2-Chance und hartem Zufallsregime-Gegner.

Danach (nicht Top-6, aber testbar, falls die sechs sauber laufen): H-NS5 nur als Korrelationsvergleich zu H-NS3, H-NS38 als Kalender-Placebo, H-NS43 als Fib-Nullmessung.

## Gesamturteil

Realistisch ist fast nur Negativ-Evidenz: Ein Drittel der Ideen sind bekannte Retail-Muster mit weggearbitriertem Edge, ein weiteres Drittel Trendfilter-Varianten, die der MA12-Korb schon abdeckt. Am ehesten tragfähig sind Dinge mit echtem Mechanismus und genug Daten: Länder-Momentum (H-NS25), Liquiditätsprämien nach Panik (H-NS3, H-NS34) und Kredit als Frühwarnung (H-NS19) für den Erfolgsfall "sicheres Portfolio". Insider-Käufe (H-NS31) haben den besten Mechanismus, scheitern aber an Small-Cap-Kosten, Datenaufwand und Überlebens-Verzerrung. Show sind Harmonik, Gann, Zyklus-Phase, Wyckoff, Chartformationen, GDELT/Wikipedia und alle Makro-Regeln mit nur 3–4 Episoden: nicht beweisbar, höchstens als Zufallskontrolle der Pivot-Logik nützlich. Bei 50 Ideen wäre ohne Mehrfachtest-Korrektur ein "Fund" fast sicher Zufall; deshalb nur die Top-6 jetzt, mit Hypothesen-Eintrag vorab, und ein ehrliches "kein Edge gefunden" bleibt wahrscheinlichstes Ergebnis.
