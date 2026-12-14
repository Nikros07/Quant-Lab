# Vorab-Festlegung H-MS1/H-MS2 (2026-11-30, vor jeder Rechnung)

Kurzfassung und Kriterien: `docs/HYPOTHESEN.md`, Block H-MS. Hier die technischen Details, die danach nicht mehr geändert werden.

## Universum (Yahoo, auto_adjust)
| Klasse | Symbole (Yahoo → MT5-Name typisch) |
|---|---|
| Aktienindizes | ^GSPC→US500, ^NDX→USTEC, ^DJI→US30, ^GDAXI→DE40, ^FTSE→UK100, ^FCHI→FRA40, ^N225→JP225, ^HSI→HK50, ^AXJO→AUS200, ^STOXX50E→EU50 |
| Anleihen | IEF, TLT (Proxy für US-Treasury-CFDs) |
| FX | EURUSD=X, GBPUSD=X, JPY=X (USDJPY), AUDUSD=X, CAD=X (USDCAD), CHF=X (USDCHF), NZDUSD=X |
| Rohstoffe/Metalle | GLD→XAUUSD, SLV→XAGUSD, USO→WTI, UNG→NATGAS, DBA (Agrar), DBB (Industriemetalle), DBC (Korb) |

BTC wird nicht verwendet (Auswahlverzerrung aus P2). Ein Symbol zählt ab 252 Handelstagen Historie. Kalender: Vereinigung aller Handelstage, Kurse vorwärts gefüllt (Feiertag = Rendite 0). Daten hart auf ≤ 2022-12-31 gekürzt.

## Überrendite je Symbol (H-MS1, CFD)
- Indizes: Preisrendite + 2 %/252 − RF (Long zahlt Finanzierung, bekommt Dividende).
- FX: Kassarendite (Carry nicht modelliert; Swap ≈ Carry, nur der Aufschlag zählt).
- ETFs (Anleihen, Rohstoffe, Metalle): Gesamtrendite − RF.
- Kosten: Spread je Seite auf |ΔGewicht| (Indizes 3 bp, FX 2 bp, Anleihen 3 bp, Rohstoffe 5 bp) + 2 % p. a. auf Σ|Gewicht|.
- Konto: keine Verzinsung. Sharpe auf Konto-Tagesrenditen (sind bereits Überrenditen).

## Signal und Größe
- TS-Signal je Symbol: Mittel von sign(Rendite über lb_a) und sign(Rendite über lb_b) (Monate × 21 Tage).
- XS-Signal: Rang der lb_b-Rendite innerhalb der Klasse, auf [−1, 1] skaliert (Klassen < 3 Symbole: 0).
- Signal = (1 − w_xs)·TS + w_xs·XS; H-MS2: max(Signal, 0).
- Symbolgewicht = Signal × (Klassenbudget / Anzahl aktiver Symbole der Klasse) / σ_i (EWMA, Halbwertszeit vol_hl); cw=0: alle Symbole gleiches Risiko statt gleiches Klassenrisiko.
- Portfolio-Skalierung: Ziel-Vol / geschätzte Vol (Kovarianz aus 120 Tagen EWMA der Symbolrenditen), Brutto ≤ max_gross (H-MS2: ≤ 1, kein Hebel).
- Equity-Shorts nur bei short_eq = 1 (sonst Index-Signal max(·, 0)).
- Rebalancing alle `rebal` Handelstage (5 oder 21). Entscheidung Schluss t, wirksam ab t+2 (Ausführung Schluss t+1).

## Gene (Raster)
| Gen | Werte |
|---|---|
| lb_a | 1, 2, 3, 4, 6, 9 Monate |
| lb_b | 6, 9, 12, 15 Monate |
| w_xs | 0; 0,25; 0,5; 0,75 |
| vol_hl | 10, 20, 40, 60 Tage |
| port_vol | 6, 8, 10, 12, 15 % |
| max_gross | 1; 1,5; 2; 3 (H-MS2 fest 1) |
| short_eq | 0, 1 (H-MS2 fest 0) |
| rebal | 5, 21 |
| cw | 0, 1 |

GA: Seed 20261130, Population 40, 25 Generationen, Turnier (3), Kreuzung gleichverteilt, Mutation 0,15 je Gen, 2 Eliten. Fitness = 0,5·Sharpe(Individuum) + 0,5·Mittel Sharpe von 2 zufälligen Nachbarn (ein Gen ±1 Stufe). Alle unterschiedlichen ausgewerteten Individuen werden gezählt (Versuchszahl für DSR).

Lehrbuch-Default: lb_a 12 → hier lb_a = 9 nicht möglich, daher Default = (lb_a 6, lb_b 12, w_xs 0, vol_hl 40, port_vol 10, max_gross 2, short_eq 1, rebal 21, cw 1); H-MS2-Default gleich, aber long-only, max_gross 1.

## Kontrollen
- Zufallsvorzeichen: gleiche Beträge |Signal|, Vorzeichen je Symbol und Rebalancing zufällig (H-MS2: long/cash zufällig), 200 Seeds.
- Long-only-Risikoparität (H-MS1): Signal = 1 überall, sonst gleiche Mechanik.
- H-MS2: 60/40 S&P 500 (^GSPC + 2 %) / IEF monatlich; gleichgewichteter B&H-Korb; MA12-Filter je Symbol, gleich gewichtet.
- Bootstrap-MaxDD: stationärer Bootstrap (Block 21), 10 Jahre, 2000 Pfade (`qlab.montecarlo`).
