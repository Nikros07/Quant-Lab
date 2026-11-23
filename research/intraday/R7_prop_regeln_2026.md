# R7 – Prop-Firm-Regeln 2026 und was der Indikator daraus modellieren muss

Stand: 2026-11-06 (alle Seiten am 2026-11-06 abgerufen). Sprache: Deutsch, kurz.
Gehört zu: `deploy/tradingview/Intraday_Guide_v3.pine` (Gruppen "Konto" G_A und "Konsistenz" G_C).

## 0. Methode und Vorbehalt

- Bevorzugt offizielle Help-Center-Seiten. Abruf mit WebFetch; das Tool liefert eine **Zusammenfassung durch ein kleines Modell, keinen Volltext**. Wörtliche Zitate sind deshalb nur dort gesetzt, wo die Zusammenfassung sie ausdrücklich als Zitat lieferte.
- **Apex-Hilfeseiten antworten auf WebFetch und curl mit HTTP 403 (Bot-Schutz).** Ich habe das nicht umgangen. Alle Apex-Angaben stammen aus Suchergebnis-Zusammenfassungen, die auf offizielle Apex-URLs zeigen (= "offiziell, aber nicht selbst gelesen", Beleg schwach).
- Das offizielle Help Center von Take Profit Trader (takeprofittrader.crunch.help) lieferte HTTP 503. TPT-Angaben stammen aus der offiziellen FAQ-Landingpage und aus Blog-Zusammenfassungen (Vendor-Marketing, Beleg schwach).
- Beleg-Skala: **stark** = offizielle Seite von mir abgerufen und Zahl dort genannt; **schwach** = nur Suchzusammenfassung, Vendor-Blog, Drittseite oder Seiten widersprechen sich; **keine** = nicht gefunden.
- Regeln ändern sich laufend (FTMO 1-Step: Konsistenzregel ab 12.10.2026; Apex: "4.0" ab März 2026 laut Drittquellen; Topstep: neue XFA-Pfade ab 5.2.2026). Vor jedem Kauf im Dashboard der Firma gegenprüfen.
- Rechnungen (Abschnitt 4) sind **meine Ableitung aus den Regelzahlen**, keine Quelle. Die Faktoren 0,4 und "+1 Reserve" sind Designentscheidungen, nicht empirisch belegt.

## 1. Kurzfazit

1. Es gibt drei Drawdown-Mechaniken, und sie verlangen **verschiedene Risikomodelle**: statisch (FTMO 2-Step), End-of-Day-trailing mit Echtzeit-Prüfung (Topstep, FTMO 1-Step, Apex EOD, FundedNext Futures, MFFU Pro), **Intraday-trailing** (Apex Intraday, TPT PRO, MFFU Rapid funded). Nur bei Intraday-trailing hebt **offener** Gewinn den Boden an.
2. Bei Intraday-trailing kostet ein Verlust-Trade, der vorher fast das Ziel erreichte, bis zu (CRV + 1) × R Puffer, nicht 1 R (Rechnung, Abschnitt 4). Der aktuelle Indikator-Deckel `ddRoom × 0,25` pro Trade ist dafür zu locker (bei CRV 2 und 2 Verlustsignalen wären das 1,5 × Puffer im Worst Case).
3. Tageslimits sind fast überall **Equity-basiert (offen + geschlossen, bei FTMO inkl. Swaps/Gebühren)**; manche sind nur eine Pause (weich: Topstep, Apex PA, FundedNext Futures), andere beenden das Konto (hart: FTMO, The5ers High Stakes, MFFU Pro live).
4. Konsistenzregeln scheitern kein Konto, sie **verzögern Bestehen oder Auszahlung**: FTMO 1-Step 50 % vom Gesamtgewinn, Topstep Combine 55 %, Topstep XFA-Konsistenzpfad 40 %, Apex PA 50 %, FundedNext Direct 20 % (!), MFFU/TPT nur in der Evaluation.
5. News: FTMO (funded Standard) sperrt **jede Orderausführung inkl. SL/TP ±2 min**; Topstep sperrt neue Einstiege ±5 min bei Tier-1-Events; TPT PRO verlangt flat ±1 min; MFFU sim-funded: kein Tier-1-Trading; Apex/FundedNext Futures: erlaubt (mit Einschränkungen).
6. R3 enthielt zwei Fehler, die hier korrigiert sind (Abschnitt 6): Topstep-Konsistenz ist 55 % (nicht 50 %), FTMO hat eine News-Sperre für funded Standard-Konten.

## 2. Regeln je Firma

Quellen-Kürzel [Q..] siehe Abschnitt 8. Betragsbeispiele für 50K bzw. 100K sind aus den Quellen übernommen.

### 2.1 FTMO (CFD, MetaTrader/cTrader; Zeitzone CE(S)T)

| Punkt | 2-Step | 1-Step | Beleg |
|---|---|---|---|
| Gewinnziel | 10 % (Challenge), 5 % (Verification) | 10 % | stark [Q1] |
| Tageslimit | 5 % vom Startkapital | 3 % vom Startkapital | stark [Q1] |
| Tageslimit-Berechnung | Limit = Saldo um 00:00 CE(S)T minus 5 % (Tag 1: Startkapital). Gemessen auf **Equity** = Saldo + offene Positionen ± Swaps − Kommissionen | wie links, 3 % | stark [Q1] |
| Max. Verlust | **statisch** 10 % (Boden 90 % Startkapital) | **EOD-trailing** 10 %: höchster Tagesschluss-Saldo (oder Startkapital, falls höher) minus 10 %; "kann nur steigen"; Prüfung auf Equity. Ein Lock beim Startkapital wird auf der Seite nicht genannt | stark [Q1] (Lock: keine) |
| Mindesttage | 4 Handelstage je Phase (Tag = mind. eine geöffnete Position) | keine genannt | stark [Q1] |
| Konsistenz | keine | Aufträge ab 12.10.2026: bester Tag ≤ 50 % vom Gesamtgewinn. Ältere Konten: ≤ 50 % der Summe der Gewinntage | stark [Q1] |
| News | in Challenge/Verification **nicht** gesperrt (FAQ-Text widersprüchlich, s. u.). Funded Standard-Konto: **2 min vor bis 2 min nach** ausgewählten Events keine Orderausführung, auch nicht SL/TP/Pending. Vorher offene Positionen (> 2 min) dürfen gehalten werden. Nur Symbole mit betroffener Währung. Swing-Konto ausgenommen | stark [Q2] |
| Gesperrte Events (Auszug) | USD: Fed Funds Rate/Statement, Non-Farm Employment Change, Unemployment Rate & Wages, Advance GDP, FOMC Minutes, CPI y/y. Betroffen u. a. US500, US100, US30, US2000, XAUUSD, DXY, USD-Paare. Weitere für EUR, GBP, CAD, AUD, NZD, CHF, Rohöl | stark [Q2] (Seite zuletzt geändert 2026-10-11) |
| Overnight/Wochenende | Funded Standard: Positionen vor Marktpause > 2 h schließen. Challenge/Verification: keine Einschränkung. Swing-Konto: erlaubt, Hebel 1:30 statt 1:100 | schwach [Q3] (Suchzusammenfassung der offiziellen FAQ) |

Wichtig für einen US-Session-Trader: Die Tagesgrenze 00:00 CE(S)T liegt außerhalb von US-Handelszeiten (Rechnung: 09:30 ET entspricht normalerweise 15:30 MEZ, der US-Handel endet vor Mitternacht MEZ). Ein offener Verlust über die Grenze zählt für den neuen Tag; ein geschlossener Gewinn von gestern hilft nicht (FTMO-Hilfeartikel laut Suchzusammenfassung, schwach).

FTMO Futures (neu, eigene Regeln, nur teilweise gelesen, erste 100.000 von 146.069 Zeichen) [Q4]: Evaluation-Ziel $3.000/$6.000/$9.000; EOD-trailing auf Equity, Lock beim Startkapital; Tageslimit hart in Pro-Variante ($1.000–$2.000), weich in Growth; Konsistenz 40 % oder 50 % nur in der Evaluation; Sim-funded startet mit 2/4/6 Kontrakten und skaliert nach EOD-Gewinn. Beleg stark für die genannten Zahlen, aber die Seite ordnet Varianten nicht klar zu Kontogrößen zu.

### 2.2 Topstep (Futures; Handelstag 17:00 CT bis 15:10 CT)

| Punkt | Regel | Beleg |
|---|---|---|
| Combine-Ziel | $3.000 / $6.000 / $9.000 (50K/100K/150K); Topstep-Labs-Variante "50K Static" $4.000 Ziel | schwach (Vendor-Blog laut Suchzusammenfassung; Combine-Parameterseite nennt keine Beträge) [Q6] |
| Max Loss Limit (MLL) | $2.000 / $3.000 / $4.500. **Trailing auf Basis des Tagesschluss-Saldos**, "aktualisiert am Tagesende, überwacht in Echtzeit mit realisiertem **und unrealisiertem** P&L"; steigt nie; **sperrt dauerhaft beim Startsaldo** (Combine 50K: Boden 48.000 → max. 50.000) | stark [Q5], [Q9] |
| XFA (Express Funded) | Saldo startet bei $0, MLL startet bei −$2.000/−$3.000/−$4.500, trailt und sperrt bei $0. **Nach der ersten Auszahlung wird der MLL auf $0 gesetzt**; Saldo $0 = Konto zu | stark [Q5] |
| Breach | Combine: Liquidation für den Tag, Reset nötig. XFA: Konto dauerhaft geschlossen (ggf. Back2Funded) | stark [Q5] |
| Tageslimit (DLL) | Combine/XFA **optional** ($1.000 / $2.000 / $3.000), beim Kauf fix oder als persönliches PDLL; Live **automatisch**. Weich: Positionen werden geschlossen, Pause bis 17:00 CT, kein Regelverstoß. Ob unrealisiert/Gebühren zählen: "Net P&L", nicht näher definiert. Responsible-Trading-Programm kann DLL erzwingen | stark [Q10], schwach (Programm) |
| Konsistenz Combine | Bester Tag unter **55 % des Gewinnziels** (Parameter- und Konsistenzseite); Program Overview sagt "55 % der Gesamtgewinne". Beispiel der Firma: Gewinn nötig = bester Tag ÷ 0,55. Heißt: bestanden bei Gewinn ≥ max(Ziel, bester Tag ÷ 0,55). Mindesttage: "so wenig wie 2 Tage" | stark [Q6], [Q13]; Formel schwach (Suchzusammenfassung von [Q7]) |
| Konsistenz XFA | Standard-Pfad: keine, Auszahlung nach 5 Gewinntagen ≥ $150. Konsistenzpfad: ≥ 3 Handelstage, **größter Gewinntag ÷ Netto-Gesamtgewinn ≤ 40 %**; Reset nach jeder Auszahlung | stark [Q8] |
| Auszahlung | bis 50 % vom Saldo, Deckel $5.000 (Standard) / $6.000 (Konsistenz), 90/10 | stark [Q8], [Q9] |
| Kontrakte Combine | 5 / 10 / 15 Minis (Micros 10:1) | stark [Q6] |
| Kontrakte XFA | Scaling Plan nach Saldo; Tabelle nur als Bild, nicht lesbar | keine |
| News | Tier 1 (CPI, FOMC inkl. Pressekonferenz, NFP, PPI): **±5 min**; Minis (ES, NQ, RTY, YM, Metalle): keine neuen Einstiege; Micros: Einstiege begrenzt (50K: 3, 100K: 6, 150K: 9 Micros). Offene Positionen und reduzierende TP/SL-Brackets sind erlaubt. Verboten: volle Maximalgröße gezielt in ein Event | stark [Q11] |
| Overnight | Live: alle Positionen vor 15:10 CT bzw. Produktschluss schließen. Combine/XFA: auf den gelesenen Seiten nicht genannt | stark (Live) [Q12], keine (Combine/XFA) |

### 2.3 Apex Trader Funding (Futures) – nur Suchzusammenfassungen, Seiten 403

| Punkt | Regel | Beleg |
|---|---|---|
| Kontotypen | Intraday-Trailing und EOD-Trailing, jeweils Evaluation (EA) und Performance Account (PA) | schwach [Q15] |
| Intraday-Evaluation 50K | Ziel $3.000, Drawdown $2.000 **intraday inkl. unrealisierter Gewinne**, max. 6 Kontrakte, kein Tageslimit, keine Mindesttage, 30 Tage Zugang. Schwelle steigt nie. Beispiel: Start 50.000, Spitze 50.900 → Schwelle 48.900. Stoppt bei Rithmic/Wealthcharts, wenn Spitze = Ziel + $2.000 (Schwelle 53.000); bei Tradovate trailt sie weiter | schwach [Q15] |
| Intraday-PA 50K | Drawdown $2.000; Schwelle stoppt bei Startsaldo + $100 (Spitze 52.100 → Schwelle 50.100); max. 4 Kontrakte; Berührung = Liquidation und Konto zu | schwach [Q15] |
| DLL im PA | intraday überwacht inkl. offener Positionen; Pause für den Rest der Session, Konto bleibt aktiv; stufenabhängig, 50K ca. $1.000–$2.000 | schwach [Q15] |
| EOD-PA | Schwelle wird einmal täglich um 16:59:59 ET aus dem Schlusssaldo neu berechnet; Lock bei Startsaldo + $100 (die Seite widerspricht sich in ihrem 50K-Beispiel) | schwach [Q15] |
| Konsistenz | **50 %**: Auszahlungsanfrage gesperrt, solange ein Gewinntag ≥ 50 % des Netto-Gewinns seit der letzten Auszahlung ausmacht; Verluste zählen mit (Beispiel der Firma: $1.000 Gewinn, dann −$200 = 125 %); Reset nach Auszahlung. Drittquellen: war bis März 2026 30 %, Alt-Konten evtl. noch 30 % | schwach [Q15]; Datum der Umstellung nur Drittquelle |
| Auszahlung | mind. 5 Handelstage mit Mindesttagesgewinn (50K: $250), max. 6 Auszahlungen, Safety Net 50K Intraday $52.100 | schwach [Q15] |
| News | erlaubt für normale Strategie; verboten: gegenläufige Positionen/Straddles auf dasselbe Event, nachlaufendes Jagen | schwach [Q15] |
| Flat-Zeit | 16:59 ET (Live-FAQ nennt 16:50); automatische Schließung nicht verlässlich | schwach [Q15] |
| Halbe-Kontrakte-Regel | bis zum Trailing-Stopp nur halbe Maximalkontrakte; belegt für Legacy/EOD-PA, für Intraday-PA unklar | schwach [Q15] |

### 2.4 The5ers (CFD)

| Punkt | Hyper Growth (1 Step) | High Stakes (2 Step) | Bootcamp (3 Step) | Beleg |
|---|---|---|---|---|
| Ziel | 10 % | 8 %/5 % laut Tabelle, 10 %/5 % laut Text derselben Seite | 6 % je Stufe | stark, aber Widerspruch [Q16] |
| Tageslimit | 3 % **Pause**, Referenz = höherer Wert aus Saldo und Equity um 00:00 GMT+3; schließt alle Trades, Konto bis nächster Tag gesperrt | 5 % hart, Konto beendet | 3 % Pause nur im funded-Stadium | stark [Q16] |
| Max. Verlust | 6 % vom Startsaldo | 10 % | 5 % je Stufe, funded 4 % | stark; statisch/trailing nicht genannt [Q16] |
| Mindesttage | keine | 3 Gewinntage je Schritt (Tag ≥ 0,5 % Gewinn) | keine | stark [Q16] |
| News | erlaubt, keine Bracket-Strategien um High-Impact-News | ±2 min um High-Impact-News gesperrt | wie Hyper Growth | stark [Q16] |
| Wochenende | erlaubt | erlaubt | erlaubt; Stop-Loss Pflicht; Hebel 1:30 | stark [Q16] |

### 2.5 FundedNext

CFD (Stellar) [Q17]:

| Punkt | Regel | Beleg |
|---|---|---|
| Limits | 1-Step: Tageslimit 3 %, Max. 6 %. 2-Step: 5 %/10 %. Lite: 4 %/8 %. Offene Verluste zählen. Tageslimit setzt um 00:00 Serverzeit zurück (GMT+3 Sommer, GMT+2 Winter) | stark |
| Statisch oder trailing | Die Hilfeseite sagt nirgends "statisch/trailing". 2-Step-Seite: "nicht unter 90 % des Startsaldos". Der DLL-Artikel bringt aber ein Beispiel, in dem der Max-Verlust nach $4.000 Gewinn auf $14.000 "steigt" und das Tageslimit nach $2.000 Tagesgewinn auf $7.000. Das ist ungeklärt | schwach (widersprüchlich) |
| 2-Step Ziele/Tage | 8 % / 5 %, keine Zeitgrenze, mind. 5 Handelstage je Phase | stark |
| News 2-Step | Trades ±5 min um High-Impact-News: nur 40 % des Gewinns zählen | stark |
| Funded | 3 % Risiko pro Trade/Position vom Startsaldo, Tages- und Maxlimit bleiben; Auszahlungsmodelle mit Konsistenz 30 % (Quick Strike), 40 % (On-Demand) | stark |

Futures (Direct 50K, Seite vom 2026-10-07) [Q18]: MLL $2.000 EOD-trailing, Lock bei $50.100; Tageslimit $1.000 weich (geschlossen + offen + Gebühren, Referenz Startsaldo des Tages); **20 % Perpetual Consistency** (bester Tag aller Zeiten ≤ 20 % vom Gewinn des aktuellen Zyklus); fix 3 Minis/30 Micros; Puffer $2.100; Auszahlung $800–$1.200. Flex/Rapid-Varianten haben andere Werte (Tabelle in [Q18]). News: Beleg nur über Suchzusammenfassung ("erlaubt"), schwach.

### 2.6 Take Profit Trader (Futures) – offizielle Hilfeseite nicht erreichbar

| Punkt | Regel | Beleg |
|---|---|---|
| Test (Evaluation) | Drawdown **EOD**; kein Tageslimit; News erlaubt (FAQ); Mindesttage 3 (Blog, vorher 5); "Konsistenz": man kann nicht ≥ 50 % des **Gewinnziels** an einem Tag verdienen, bis der größte Tag darunter liegt – scheitert kein Konto. Blog: Drawdown wird "einmal zum Tagesschluss" berechnet, nicht auf offene Positionen im Tagesverlauf | schwach [Q19] |
| PRO | Drawdown **intraday** (Blog/Drittquellen: inkl. offener Gewinne, trailt bis zum Startsaldo, dann Lock); keine Konsistenzregel; kein Tageslimit gefunden; Puffer = Drawdownbetrag, Entnahme im Puffer schließt das Konto; 80 % Split; Auszahlung täglich möglich | schwach [Q19] |
| PRO+ | EOD-Drawdown (neue Konten seit 30. Juni, Jahr nicht genannt), 90 % Split | schwach [Q19] |
| News PRO | flat (keine Positionen, keine offenen Orders) **1 min vor bis 1 min nach** verbotenen Events: FOMC, NFP, CPI plus instrumentspezifisch (Rohöl-Bestände, Anleihe-Auktionen). Evaluation laut Blog ohne Sperre, ältere FAQ widerspricht | schwach [Q19] |
| Beträge | Drawdown/Ziel/Kontrakte je Größe nicht auf den gelesenen Seiten | keine |

### 2.7 MyFundedFutures (MFFU)

| Punkt | Rapid 50K (Hilfeseite 2026-08-24) | Pro (Legacy-Seite, "über 2 Wochen" alt) | Beleg |
|---|---|---|---|
| Ziel/Limit Evaluation | Ziel $3.000, Max-Loss $2.000 (EOD), 5 Minis/50 Micros, 2 Mindesttage, Konsistenz 50 % nur in der Evaluation, Tier-1-News erlaubt | Konsistenz 50 %, in 2 Tagen schaffbar | stark [Q20] |
| Sim-funded Drawdown | **Intraday-trailing** $2.000 ab Höchststand der Equity; trailt, bis der Boden $100 erreicht, dann fix; Saldo muss ≥ $100 bleiben | MLL (EOD) $2.000/$3.000/$4.500, nach erster Auszahlung fix bei 50.100/100.100/150.100 | stark; Rapid-Seite selbst widersprüchlich (EOD in Eval, intraday funded) [Q20] |
| Tageslimit | keines | keines (Live-Tageslimit $700–$3.000) | stark |
| Konsistenz funded | keine | keine | stark |
| News funded | **kein Tier-1-Trading** (Fensterlänge nicht genannt) | Tier-1 nicht erlaubt | stark [Q20] |
| Auszahlung | Puffer $2.100 realisiert, täglich, min. $500, 90/10 | 14 Tage ab erstem Trade, Puffer $2.100/$3.100/$4.600, min. $1.000, 80/20 | stark [Q20] |
| Flat-Zeit/Overnight | nicht genannt | nicht genannt | keine |

Nicht gelesen: Redesigned Pro, Flex, Core (nur Suchzusammenfassungen, schwach).

## 3. Drei Mechaniken im Vergleich

Annahme zur Veranschaulichung: Konto 50.000, Drawdown D = 2.000, Startboden 48.000.

| Mechanik | Boden | Wirkung eines offenen Gewinns von +1.000, der wieder auf 0 zurückläuft | Firmen |
|---|---|---|---|
| Statisch | fix bei Startkapital − D | keine | FTMO 2-Step, vermutlich The5ers, FundedNext CFD |
| EOD-trailing (Echtzeit-Prüfung) | Boden = höchster Tagesschluss-Saldo − D, wird nur nach Handelsschluss angehoben; Berührung wird in Echtzeit geprüft | keine (Boden bewegt sich nicht) | Topstep, FTMO 1-Step und Futures, Apex EOD, FundedNext Futures, MFFU Pro/Eval, TPT Test/PRO+ |
| Intraday-trailing | Boden = höchste Equity der Historie (inkl. offen) − D | Boden steigt um 1.000: Puffer sinkt von 2.000 auf 1.000, obwohl der Trade bei 0 endete | Apex Intraday, TPT PRO, MFFU Rapid funded |

Topstep belegt den Unterschied selbst: Spitze 53.000 bei offenem Trade hebt den Boden bei Intraday auf 51.000, bei EOD bleibt er bei 48.000 (Suchzusammenfassung einer Topstep-Blogseite, schwach).

Tageslimit-Arten:
- **Hart** (Konto weg): FTMO, The5ers High Stakes, FundedNext CFD, MFFU Pro live.
- **Weich** (Pause bis zur nächsten Session): Topstep, Apex PA, FundedNext Futures, The5ers Hyper Growth.
- **Referenz**: FTMO = Saldo um 00:00 CE(S)T; Topstep = Net P&L des Handelstags; FundedNext Futures = Start-Saldo, Ebene steigt mit dem höchsten EOD-Saldo; Apex = Equity im Tagesverlauf, Stufen werden täglich aus dem Schlusssaldo 16:59:59 ET gesetzt.

## 4. Ableitung: sichere Einstellungen für 3–4 h Intraday

Alles in diesem Abschnitt ist **Rechnung/Entwurf**, nicht belegt. Symbole: `D` = Abstand Equity zum Drawdown-Boden zu Tagesbeginn; `L` = harte oder weiche Tagesgrenze; `B = min(L, D)`; `S` = eigener Tagesstopp; `r` = Risiko je Trade (in Geld oder % vom Startkapital); `n` = max. Verlustsignale pro Tag (Indikator: `maxLoss`, Standard 2); `CRV` = `rr`.

**Kostenfaktor k je Verlust-Signal für den Puffer** (nach Mechanik):
- statisch, EOD-trailing: `k = 1` (nur der Verlust selbst; Slippage und Gebühren on top).
- Intraday-trailing: Ein Trade kann bis knapp zum Ziel laufen (+CRV·r offen) und dann am Stop enden (−r). Der Boden steigt um CRV·r, der Saldo fällt um r: Puffer −(CRV+1)·r. Bei CRV 2: `k = 3`. Mit Stop auf Einstand ab +1 R (`beAt = 1`) endet ein solcher Rückläufer bei 0, der Puffer sinkt um höchstens CRV·r, und ein Trade, der +1 R nie erreicht, kostet höchstens (1 + 1)·r. Dann `k ≈ max(CRV, 2) = 2`.

**Regel A (Tag):** `S ≤ 0,4 × B`.
**Regel B (Trade):** `r ≤ S / (n·k + 1)`. Der Summand `+1` hält einen weiteren R für Slippage, Gebühren und Gaps frei.

Der Faktor 0,4 lässt 60 % Reserve für Slippage, Gebühren, offenen Verlust beim Tageswechsel und Fehlbedienung. Das ist eine Designwahl; kleiner wäre sicherer, größer reduziert das Sicherheitsnetz.

### 4.1 CFD (Startkapital 100 %; n = 2, CRV 2)

| Regelwerk | B (bindend) | S max | r max (k=1) | Anmerkung |
|---|---|---|---|---|
| FTMO 2-Step | Tageslimit 5 % | 2,0 % | 0,67 % | Max-Verlust statisch 10 %: bei S = 2 % wären 5 volle Verlusttage nötig |
| FTMO 1-Step | Tageslimit 3 % | 1,2 % | 0,40 % | Max-Verlust trailt EOD, kein Intraday-Effekt |
| The5ers Hyper Growth | Pause 3 % | 1,2 % | 0,40 % | 6 % Gesamt: 5 volle Tage bei S = 1,2 % |
| The5ers High Stakes | 5 % hart | 2,0 % | 0,67 % | |
| The5ers Bootcamp funded | Pause 3 %, Max 4 % | 1,2 % | 0,40 % | |
| FundedNext Stellar 1-Step / 2-Step / Lite | 3 % / 5 % / 4 % | 1,2 / 2,0 / 1,6 % | 0,40 / 0,67 / 0,53 % | Max-Verlust-Mechanik ungeklärt, konservativ als statisch behandeln |

Gemessen an den heutigen Indikator-Defaults (0,5 % je Trade, 1,0 % Tagesstopp): passt bei FTMO 2-Step, The5ers High Stakes, FundedNext 2-Step/Lite; **bei 3 %-Tageslimits (FTMO 1-Step, Hyper Growth, Stellar 1-Step) ist r = 0,5 % über der Rechnung (0,40 %)**: Regel B ergibt dann 0,4 % bei S = 1,2 %. Mit S = 1,0 % wäre r = 1,0/3 = 0,33 %.

### 4.2 Futures 50K (D = 2.000 = 4 % von 50.000; n = 2, CRV 2)

| Regelwerk | B | S max | r max | Anmerkung |
|---|---|---|---|---|
| Topstep Combine/XFA ohne DLL (EOD, k=1) | D = 2.000 | 800 | 267 | entspricht 0,53 % vom Konto |
| Topstep mit optionalem DLL $1.000 | min(2.000, 1.000) = 1.000 | 400 | 133 | |
| Topstep XFA **nach erster Auszahlung** (MLL = 0) | B = aktueller Saldo X | 0,4·X | X·0,4/3 | Beispiel X = 1.500: S = 600, r = 200 |
| Apex Intraday-PA/EA (k=3) | D = 2.000 | 800 | 800/(2·3+1) = 114 | ohne BE; mit BE ab +1 R (k=2): 800/5 = 160 |
| MFFU Rapid funded (intraday, k=3) | D = 2.000 | 800 | 114 (BE: 160) | nach Lock bei $100: B = Saldo − 100 |
| FundedNext Futures Direct (EOD, DLL 1.000) | 1.000 | 400 | 133 | fix 3 Minis |
| TPT PRO (intraday) | D unbekannt | 0,4·D | 0,4·D/7 (BE: /5) | Betrag nicht gefunden |
| MFFU Rapid Eval / Topstep Combine (EOD) | 2.000 | 800 | 267 | |

Praktische Folge für Mindestgröße: `r` in Geld = Stop-Abstand in Punkten × Punktwert × Kontrakte. Ist schon 1 Micro-Kontrakt bei dem ATR-basierten Stop teurer als `r max`, darf der Indikator **nicht** auf Mindestgröße aufrunden, sondern muss "kein Trade" melden. Der Indikator hat dafür `minLot`; die Sperre prüft, ob sie bei `riskEff` greift (Zeile 579: `riskEff > 0`). Bei Intraday-Trailing wird das häufiger eintreten.

### 4.3 Vergleich mit dem bestehenden Indikator

- `riskCap = ddRoom × 0,25` (Zeile 403): bei EOD/statisch ergibt n = 2 → 50 % des Puffers, ein drittes Slippage-Ereignis → 75 %. Für Regel B wäre `ddRoom × 0,4/(n·k+1)` richtig: EOD (k=1, n=2) → 0,133; Intraday (k=3) → 0,057. Der Faktor 0,25 ist bei Intraday-Trailing zu locker (Worst Case 2 × 3 × 0,25 = 1,5 × Puffer).
- `ownRoom/propRoom` (Zeile 398–399) rechnen `pnlEff = min(pnlToday, 0)`. Das ist konservativ: Bei FTMO und Topstep erhöht ein früher Tagesgewinn tatsächlich den Spielraum bis zum Tageslimit (Limit relativ zum Start-Saldo bzw. Net P&L). Das Konservative ist okay, sollte aber dokumentiert bleiben.

### 4.4 Konsistenz in Handelsregeln übersetzt

Konsistenz scheitert kein Konto, sie **verschiebt** Bestehen/Auszahlung. Gewinn-Deckel für heute bei Anteil `f` und Bezug Gesamtgewinn:
`heutiger Gewinn ≤ f/(1−f) × Gewinn bisher` (im Indikator Zeile 408 umgesetzt).
- FTMO 1-Step, Apex PA: f = 0,5 → Tagesgewinn ≤ Gewinn bisher.
- Topstep XFA-Konsistenz: f = 0,4 → ≤ 0,667 × bisher.
- FundedNext Direct: f = 0,2 → ≤ 0,25 × bisher (also frühestens nach 5 gleichen Tagen sinnvoll).
- Topstep Combine: bestanden bei Gesamtgewinn ≥ max(Ziel, bester Tag ÷ 0,55). Der heutige Modus "Gewinnziel" rechnet `f × Ziel` und deckt den Fall "Gesamt > Ziel" nicht ab.
- Ob es sich lohnt, bei Erreichen des Deckels aufzuhören, ist **nicht belegt**; es kostet erwarteten Gewinn und verkürzt nur die Wartezeit. Als Schalter lassen (`consOn`), nicht als Standard.

## 5. Benötigte Indikator-Eingaben je Regelwerk

**Schon vorhanden (G_A/G_C/G_N/G_S):** Startkapital `acct`, Risiko `riskPct`, eigener Tagesstopp `dayStopPct`, Prop-Tageslimit `propDayPct`, realisiert heute `pnlToday`, offenes Risiko `openRisk`, Abstand zum Max-DD `ddRoom`, Kontrakt-Schritt/Minimum, `maxSig`, `maxLoss`, Konsistenz (Bezug Gesamt/Ziel, `consPct`, `totProf`, `pTarget`), News-Liste mit ±`newsBuf` und `newsExit`, `flatBuf`, Session.

**Fehlt, um alle Regelwerke korrekt zu modellieren:**

| # | Neue Eingabe | Wertebereich | Regelwerke, die sie brauchen |
|---|---|---|---|
| 1 | Drawdown-Typ | statisch / EOD-trailing / Intraday-trailing | alle (Faktor k in Regel B) |
| 2 | Drawdown-Betrag D und Lock-Ebene (Startsaldo, Startsaldo + $100, $0) | Zahl | Topstep, Apex, MFFU, FundedNext, TPT |
| 3 | Höchststand-Saldo (EOD-HWM) bzw. aktueller Boden; bei Intraday zusätzlich "heutiger Equity-Höchststand inkl. offen" | Zahl | Trailing-Firmen |
| 4 | Tageslimit-Art und Referenz | hart/weich; Start-Saldo / Höchststand-EOD / Net P&L | alle mit Tageslimit |
| 5 | Tageslimit-Betrag in Geld oder % | Zahl | vorhanden als %, Geld fehlt (Futures) |
| 6 | Handelstag-Definition (Reset-Uhrzeit + Zeitzone) | z. B. Topstep 17:00 CT, FTMO 00:00 CE(S)T, FundedNext Futures 17:00 CT, FTMO Futures 18:00 ET | Tagesgrenze für `pnlToday`, Konsistenz, "bester Tag" |
| 7 | Flat-Zeit der Firma | Topstep 15:10 CT, Apex 16:59 ET (Live 16:50), FTMO funded Standard: vor Pause > 2 h | `flatBuf`/Session-Ende |
| 8 | News-Modus | "keine neuen Einstiege" (Topstep) / "flat inkl. SL/TP, keine Orderausführung" (FTMO ±2, TPT ±1) / "kein Trading" (MFFU funded, Fenster unbekannt) / frei | G_N |
| 9 | News-Fenster asymmetrisch (vor/nach) | Minuten | FTMO 2/2, Topstep 5/5, TPT 1/1, The5ers High Stakes 2/2 |
| 10 | Event-Preset je Firma | Listen: FTMO (Fed-Satz, NFP, Arbeitslosenquote & Löhne, Adv. GDP, FOMC-Minutes, CPI + Währungsevents), Topstep (CPI, FOMC, NFP, PPI), TPT (FOMC, NFP, CPI + instrumentspezifisch) | G_N; die heutigen Standardtermine 08:30/10:00 ET sind nicht für jede Firma relevant |
| 11 | Kontrakt-Deckel und Mini/Micro-Verhältnis | z. B. 5 Minis/50 Micros; Scaling Plan nach Saldo (Topstep XFA, FTMO Futures, Apex PA) | Lot-Begrenzung |
| 12 | Konsistenz-Bezug "max(Ziel, Gesamt)" und "seit letzter Auszahlung" | Auswahl + Zahl | Topstep Combine (max), Topstep XFA/Apex (Reset nach Auszahlung), FundedNext Direct (Zyklus) |
| 13 | Konsistenz-Schärfe (< oder ≤) | Auswahl | Apex "unter 50 %" vs "50 % oder mehr" |
| 14 | Auszahlungs-Zustand | "nach 1. Auszahlung MLL = 0" setzt `ddRoom` auf Saldo | Topstep XFA |
| 15 | Kostenfaktor k (aus Typ 1 + `rr` + `beAt`) | automatisch | Regel B |
| 16 | Preset-Auswahl "Regelwerk" | fixiert Felder 1–14 vorbelegt, aber überschreibbar | Bedienkomfort und Fehlervermeidung |
| 17 | Optional: Tage mit Mindestgewinn für Auszahlung | Betrag (Topstep $150, Apex 50K $250) | reine Statistik |

## 6. Korrekturen zu R3 (Stand 2026-11-05)

- R3 B2: "Konsistenz: Bester Tag ≤ 50 % des Gewinnziels". Offiziell (Topstep-Help-Center, 2026-09-24/2026-09-10) sind es **55 %**, je nach Seite des Gewinnziels oder der Gesamtgewinne. Der Wert 50 % stammt aus Drittquellen und ist veraltet oder falsch für den Combine.
- R3 B1: "News laut Drittquellen erlaubt". Die offizielle FTMO-News-FAQ (zuletzt geändert 2026-10-11) sperrt Orderausführungen ±2 min **auf funded Standard-Konten** (nicht in Challenge/Verification, nicht bei Swing).
- R3 B1: Der Tageslimit-Referenzpunkt (00:00 CE(S)T, Saldo des Tages) ist in [Q1] bestätigt.

## 7. Offen / nicht verifiziert

1. **Apex**: alle Zahlen nur über Suchzusammenfassungen (Seiten 403). Offen: PA-Kontraktzahlen und Skalierungsstufen im Detail, Tageslimit-Beträge, Halbe-Kontrakte-Regel für Intraday, exaktes Datum der 30 %→50 %-Umstellung, Lock-Ebene der EOD-PA.
2. **TPT**: Betrags- und Kontrakttabellen, Beträge des PRO-Drawdowns, Test-Prüfzeitpunkt (nur EOD?), ob die Evaluation News sperrt, ob PRO ein Tageslimit hat. Offizielles Help Center nicht erreichbar.
3. **Topstep**: Gewinnziel-Beträge nur Vendor-Blog; XFA-Scaling-Plan nur als Bild; ob DLL unrealisiert und Gebühren einschließt, nicht definiert; für XFA/Combine keine Overnight-Regel gelesen; ob 55 % Gewinnziel oder Gesamtgewinn (Seiten widersprechen sich).
4. **FTMO**: Futures-Seite nur zu 68 % gelesen (Überschneidung der Varianten unklar); Lock-Ebene des 1-Step-Max-Verlusts nicht genannt; die News-FAQ widerspricht sich zwischen Text und Zusammenfassung (Standard-Konto / Challenge-Ausnahme); Overnight-FAQ nur über Suchzusammenfassung.
5. **The5ers**: statisch/trailing nicht genannt; High-Stakes-Ziel 8 % vs 10 %; Detailseiten zu Bootcamp-Pause nicht gegengelesen.
6. **FundedNext CFD**: Max-Verlust statisch oder steigend, DLL-Beispiel unklar; Lite-Mindesttage 2 vs 5; Futures-News nur Suchzusammenfassung.
7. **MFFU**: Fensterlänge der Tier-1-News-Sperre, Flat-Zeit, Redesigned Pro/Flex/Core nicht gelesen; Rapid-Seite widerspricht sich bei EOD vs intraday.
8. Punktwerte der Kontrakte und CME-Sessionzeiten wurden in dieser Recherche **nicht** erneut geprüft; der Indikator berechnet den Punktwert automatisch (`pvOver = 0`).
9. Ob der Faktor 0,4 und die "+1 Reserve" empirisch richtig sind: **keine Evidenz**; sie sind Sicherheitsannahmen. Eine Simulation mit realen Intraday-Pfaden (Spitze vor Rückläufer) auf den Backtest-Daten wäre der nächste Schritt (Häufigkeit von "fast Ziel, dann Stop").

## 8. Quellen (alle abgerufen 2026-11-06; "S" = nur Suchzusammenfassung)

- [Q1] FTMO Trading Objectives – https://ftmo.com/en/trading-objectives/ (offiziell)
- [Q2] FTMO "Can I trade news?" – https://ftmo.com/en/faq/can-i-trade-news/ (offiziell, geändert 2026-10-11)
- [Q3] FTMO Overnight/Wochenende – https://ftmo.com/en/faq/do-i-have-to-close-my-positions-overnight-or-before-the-weekend/ (offiziell, S)
- [Q4] FTMO Futures Objectives – https://ftmo.com/en/futures/trading-objectives-and-rules/ (offiziell, teilweise gelesen)
- [Q5] Topstep MLL – https://help.topstep.com/en/articles/8284204-what-is-the-maximum-loss-limit (offiziell)
- [Q6] Topstep Combine Parameters – https://help.topstep.com/en/articles/8284197-trading-combine-parameters (offiziell, Datum 2026-09-24)
- [Q7] Topstep Consistency – https://help.topstep.com/en/articles/8284208-consistency-at-topstep (offiziell, S)
- [Q8] Topstep XFA Parameters – https://help.topstep.com/en/articles/8284215-express-funded-account-parameters (offiziell)
- [Q9] Topstep XFA Rules – https://www.topstep.com/express-funded-account-rules (offiziell)
- [Q10] Topstep DLL – https://help.topstep.com/en/articles/10490293-daily-loss-limit-in-the-trading-combine-and-express-funded-account (offiziell)
- [Q11] Topstep Risk Adjustments/News – https://help.topstep.com/en/articles/13613539-risk-adjustments-high-risk-high-volatility (offiziell)
- [Q12] Topstep Live Rules – https://www.topstep.com/live-funded-account-rules (offiziell, Stand 2026-07-01)
- [Q13] Topstep Program Overview – https://help.topstep.com/en/articles/8284099-topstep-program-overview (offiziell, Datum 2026-09-10)
- [Q15] Apex-Hilfeseiten (403; S): https://apextraderfunding.com/help-center/intraday-trailing-drawdown-accounts/intraday-trailing-drawdown-performance-accounts-pa/ , https://apextraderfunding.com/help-center/evaluation-accounts-ea/intraday-trailing-drawdown-evaluations/ , https://apextraderfunding.com/help-center/additional-helpful-items/50-consistency-requirement/ , https://apextraderfunding.com/help-center/additional-helpful-items/daily-loss-limit-explained/ , https://apextraderfunding.com/help-center/eod-trailing-drawdown-accounts/eod-performance-accounts-pa/ , https://apextraderfunding.com/help-center/getting-started/prohibited-activities/
- [Q16] The5ers – https://the5ers.com/challenge-programs-bootcamp-high-stakes-hyper-growth-explained/ (Stand 2026-06-25) und https://the5ers.com/faqs/how-does-the-daily-pause-work/
- [Q17] FundedNext CFD – https://help.fundednext.com/en/articles/9941519-daily-loss-limit-vs-maximum-loss-limit (2026-03-24) und https://help.fundednext.com/en/articles/17255124-stellar-2-step-challenge
- [Q18] FundedNext Futures – https://helpfutures.fundednext.com/en/articles/17430065-fundednext-futures-direct-account-all-rules (2026-10-07) und https://helpfutures.fundednext.com/en/articles/17230292-daily-loss-limit-and-maximum-loss-limit-at-fundednext-futures (2026-10-24)
- [Q19] TPT – https://try.takeprofittrader.com/nf100-1125-TPT-FAQs (Vendor-FAQ); Vendor-Blog (S): https://takeprofittrader.com/blog/how-to-trade-news , https://takeprofittrader.com/blog/3-day-evals
- [Q20] MFFU – https://help.myfundedfutures.com/en/articles/13134709-rapid-plan-50k-a-comprehensive-look (2026-08-24) und https://help.myfundedfutures.com/en/articles/11802674-pro-plan-sim-funded-and-live-account-highlights
- Drittquellen (nur zur Orientierung, nirgends allein tragend): Trader's Post, ProptradingVibes, tradetanto u. a. aus den Suchergebnissen; Hinweis Apex 30 %→50 % März 2026 stammt aus Drittseiten.

## 9. Schlusstabelle

| Befund | Beleg (stark/schwach/keine) | Folge für den Indikator |
|---|---|---|
| Tageslimit FTMO = Equity (inkl. offen, Swaps, Kommissionen) gegen Saldo 00:00 CE(S)T minus 5 % (2-Step) bzw. 3 % (1-Step) | stark [Q1] | Tageslimit auf Equity-Basis, `propDayPct` je Regelwerk; Tagesgrenze als Eingabe |
| FTMO 2-Step Max-Verlust statisch 10 %; 1-Step EOD-trailing 10 %, Prüfung auf Equity | stark [Q1] | Drawdown-Typ-Schalter, `ddRoom` aus EOD-HWM |
| FTMO funded Standard: ±2 min keine Orderausführung inkl. SL/TP; Challenge/Verification ausgenommen | stark [Q2] | News-Modus "flat inkl. SL/TP", asymmetrisches Fenster, Event-Preset |
| FTMO 1-Step Konsistenz: bester Tag ≤ 50 % vom Gesamtgewinn (Aufträge ab 2026-10-12) | stark [Q1] | `consBase = Gesamt`, `consPct = 50` |
| Topstep MLL: EOD-trailing, Echtzeit-Prüfung inkl. unrealisiert, Lock beim Startsaldo | stark [Q5] | Typ "EOD-trailing" + Lock-Ebene; intraday Spitzen verschieben den Boden nicht |
| Topstep XFA: nach 1. Auszahlung MLL = $0 | stark [Q5] | `ddRoom` = Saldo setzen; Risiko skaliert mit Saldo |
| Topstep Combine Konsistenz 55 % (Ziel- oder Gesamtgewinn je Seite), bestanden bei Gewinn ≥ max(Ziel, bester Tag ÷ 0,55) | stark (55 %) / schwach (Formel) [Q6], [Q7], [Q13] | Konsistenzbezug "max(Ziel, Gesamt)" ergänzen; R3 korrigieren |
| Topstep XFA-Konsistenz 40 % (größter Gewinntag ÷ Netto-Gesamtgewinn), Reset nach Auszahlung | stark [Q8] | `consPct = 40` + "seit letzter Auszahlung" |
| Topstep Tier 1 (CPI, FOMC, NFP, PPI): ±5 min keine neuen Einstiege bei Minis, Micros begrenzt, offene Positionen erlaubt | stark [Q11] | News-Modus "keine neuen Einstiege", Fenster 5/5 |
| Topstep DLL optional und weich; Live automatisch | stark [Q10], [Q12] | Tageslimit-Art weich/hart; eigener Stopp sichert vor dem MLL |
| Apex Intraday: Boden folgt Equity-Spitze inkl. unrealisiert, Lock bei Startsaldo + $100 (PA) | schwach [Q15] | Intraday-trailing mit k = CRV + 1 und "Höchststand Equity heute" als Eingabe |
| Apex PA Konsistenz 50 % seit März 2026 (Alt-Konten evtl. 30 %); Auszahlung gesperrt, nicht Konto beendet | schwach [Q15] | Bezug "seit letzter Auszahlung"; Schärfe (< vs ≤) einstellbar |
| Apex News erlaubt, aber keine gegenläufigen Positionen/Straddles pro Event | schwach [Q15] | Indikator sollte nie beide Seiten gleichzeitig signalisieren (tut er per Design nicht) |
| TPT PRO: Intraday-Drawdown, flat ±1 min bei FOMC/NFP/CPI; Test: EOD, keine Konsistenz-Sperre | schwach [Q19] | News-Modus flat 1/1; Typ-Schalter |
| MFFU Rapid funded: Intraday-trailing, Lock bei $100 Saldo, kein Tier-1-Trading, keine Konsistenz | stark [Q20] | Intraday-Typ, News-Modus "kein Trading", Lock-Ebene |
| FundedNext Futures Direct: 20 % Perpetual Consistency, EOD-MLL $2.000, DLL $1.000 weich, fix 3 Minis | stark [Q18] | Deckel Tagesgewinn ≤ 0,25 × bisheriger Zyklusgewinn; Kontrakt-Deckel |
| The5ers Hyper Growth 3 % Pause, High Stakes 5 % hart/±2 min News | stark [Q16] | Tageslimit hart/weich; Fenster 2/2 für High Stakes |
| FundedNext CFD 2-Step: ±5 min News → nur 40 % Gewinn zählt | stark [Q17] | News-Fenster 5/5 als Warnung (Gewinnwirkung, keine Sperre) |
| Rechenregel S ≤ 0,4·B und r ≤ S/(n·k+1); bei Intraday-trailing k = CRV + 1 (mit BE ≈ 2) | keine (Rechnung aus den Regeln) | `riskCap` ersetzen: `ddRoom·0,4/(maxLoss·k+1)`; Faktor 0,25 ist bei Intraday zu locker |
| Wirksamkeit von Faktor 0,4, Konsistenz-Deckel und BE-Stop gegen den Puffer | keine | als Schalter lassen; im Backtest "fast Ziel, dann Stop" auszählen |
| Alle Firmen: Regeln ändern sich häufig (FTMO 2026-10-12, Apex 2026-03, Topstep 2026-02) | stark (Daten) | Preset-Version/Datum im Panel anzeigen, Felder überschreibbar |
