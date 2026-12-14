# Vorab-Festlegung H-RK: Risikosteuerung des MA12-Korbs (Kelly, CVaR, Cluster, Drawdown)

Eingetragen 2026-11-30 ca. 21:25 UTC, **vor jeder Rechnung mit diesen Regeln**. Bisher geprüft wurde nur, dass
die 17 Markt-Sleeves den H12-Korb `base1x` exakt nachbauen (max. Abweichung 2e-7 je Tag). Keine Kennzahl einer
H-RK-Variante wurde angesehen.

## Frage
Schlägt eine regelbasierte Risikosteuerung (Positionsgröße je Markt, Tail-Risiko-Budget, Cluster-Limits,
Drawdown-Bremse) die einfache Skalierung **Gewicht 0,7** (`scale70`, H22 / PR #2) bei **gleichem mittleren
Investitionsgrad**? Wenn nein, bleibt Gewicht 0,7.

## Daten
- 17 Markt-Sleeves `base1x` aus `scripts/check_h12_robust_basket.sleeve2` (Monats-MA12, 10 bp je Wechsel, Cash = US-RF).
- Korbkalender wie `check_trend_portfolio.basket` (mind. 8 gültige Märkte), 1991-02-28 bis 2022-12-30.
- **Holdout ab 2023-01-01 bleibt zu.** Der Lader bricht ab, wenn Daten ab 2023 auftauchen.
- Für Korrelationen: Tagesrenditen der Märkte selbst (nicht der Sleeves), zu 5-Tages-Summen gebündelt
  (gegen Zeitzonen-Versatz Asien/Europa/USA).

## Zeitlogik (kein Blick in die Zukunft)
- Entscheidung am Schluss von Tag d nur mit Daten bis d, wirksam ab Tag d+2 (Ausführung Schluss d+1), wie die Sleeves.
- Kelly, Cluster und CVaR: Neuberechnung am letzten Korbtag jedes Monats, Fenster 756 Korbtage (mind. 252).
  Vor genügend Historie: Gewicht 1/n je gültigem Sleeve (wie `base1x`).
- Drawdown-Bremse: täglich, auf der **eigenen** NAV der gesteuerten Reihe.
- Kosten der Steuerung: 5 bp je Seite auf |Δ Gewicht| je Sleeve (wie H22). Nicht investierter Teil: Rendite 0 (wie H22).
- Keine Hebelwirkung: Summe der Gewichte ≤ 1.

## Bausteine (alle Werte fest, nicht optimiert)
1. **Fractional Kelly je Markt:** f_i = 0,5 × Mittel(r_i − rf) / Var(r_i), auf [0, 1] begrenzt. Gewicht = f_i / n.
2. **CVaR-Budget:** historischer 95-%-CVaR (Mittel der schlechtesten 5 % Tagesrenditen) des Korbs mit den aktuellen
   Gewichten über das Fenster. Skalierung s = min(1, 1,0 % / CVaR).
3. **Korrelations-Cluster-Limit:** Average-Linkage auf Distanz 1 − ρ (5-Tages-Renditen), Schnitt bei Distanz 0,5.
   Summe der Gewichte je Cluster ≤ 35 % des Kapitals, Überschuss geht in Cash.
4. **Drawdown-Bremse:** Investitionsgrad nach eigenem Drawdown: < 10 %: 1,0; 10–15 %: 0,75; 15–20 %: 0,5; ≥ 20 %: 0,35.

Reihenfolge: Basisgewichte (1/n oder Kelly) → Kalibrierfaktor c → Cluster-Limit → CVaR-Skalierung → DD-Bremse → Kappung Summe ≤ 1.

## Kalibrierung (Fairness)
Jede Variante bekommt einen Faktor c, sodass ihr **mittlerer Investitionsgrad auf 1991–2006 (H1) = 0,70** ist
(Bisektion). Bewertet wird auf **2007–2022 (H2)**, wo c nicht angepasst wurde. `scale70` hat überall 0,70.

## Varianten (5, alle werden berichtet, keine Auswahl)
| Name | Bausteine |
|---|---|
| `rk_kelly` | 1 |
| `rk_cvar` | 2 |
| `rk_cluster` | 3 |
| `rk_dd` | 4 |
| `rk_alle` | 1 + 2 + 3 + 4 |

Referenzen (keine neuen Versuche): `scale70`, `base1x`, Buy&Hold-Korb `bh`.

## Bootstrap
Stationärer Block-Bootstrap (`check_p5_dd_perzentile.stationary_indices`), mittlere Blocklänge 63, Horizont 2520
Tage (10 Jahre), 2000 Pfade, Seed 77, gepaart (gleiche Indizes für alle Varianten). Gezogen wird die Reihe **vor**
der DD-Bremse, die Bremse läuft auf jedem Pfad neu (sonst wäre ihr Pfad-Effekt falsch gemessen).

## Zufalls-Konkurrent (Pflicht)
200 Zufallsportfolios: je Monat Dirichlet(1)-Gewichte über die gültigen Sleeves, gleiche Kalibrierung auf H1 = 0,70.
Berichtet wird das 95-%-Perzentil des H2-Sharpe.

## Annahmeregeln je Variante (alle müssen gelten)
- (a) p95 MaxDD (Bootstrap auf H2) mindestens **1,0 Pp unter** `scale70` (auf H2).
- (b) CAGR H2 ≥ CAGR `scale70` H2 − 0,3 Pp.
- (c) Sharpe H2 ≥ Sharpe `scale70` H2.
- (d) p95 MaxDD (Bootstrap, ganzer Zeitraum 1991–2022) < 25 % (Projekt-Grenze).
- (e) Sharpe H2 über dem 95-%-Perzentil der Zufallsportfolios.

Erfüllt keine Variante alle Regeln: **H-RK verworfen, Gewicht 0,7 bleibt.** Erfüllen mehrere: alle werden genannt,
keine wird nachträglich gewählt; Umstieg nur nach einem eigenen Vorwärtstest.

## Erwartung (ehrlich)
Eher Ablehnung. Kelly mit geschätzten Mittelwerten ist sehr verrauscht. Drawdown-Bremsen verkaufen oft nach dem
Verlust und kaufen zu spät zurück. Am ehesten hilft das Cluster-Limit, weil 14 der 17 Märkte Aktienindizes sind.
Geschätzte Chance, dass eine Variante alle fünf Regeln hält: etwa 20 %.

## Nicht enthalten
Abgeltungssteuer (alle Varianten sind Overlays auf denselben Korb, die Steuer trifft sie ähnlich; nicht gerechnet).
Register: 5 Einträge unter Hypothese `H-RK` in `results/trials_ledger.csv`.
