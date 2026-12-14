# Prüfung IG v5/v6 EA auf Prop-Tauglichkeit (2026-11-30)

Geprüft: `deploy/mt5/IG_v5_Full_EA.mq5` und `IG_v6_EA.mq5` (gemeinsamer Kern, v6 = v5 + vier Filter), Schwerpunkt Lot-Berechnung, Tageslimit, Zeitzonen, Spread/Kosten, Order-Handling. Statische Prüfung, **kein Compiler in dieser Umgebung** (MetaEditor nicht erreichbar, Evelins Rechner bewusst nicht angefasst). Die Fixes sind deshalb **nicht kompiliert und nicht im Tester gelaufen**. Vor jedem Einsatz: MetaEditor 0/0, dann Paritätslauf gegen v5.00 (gleiche Trade-CSV erwartet, siehe unten).

## Befunde

| # | Bereich | Befund | Schwere | Status |
|---|---|---|---|---|
| 1 | Tageslimit | Tagesgrenzen zählen nur **eigene Deals ab Session-Beginn** (Symbol + Magic). Prop-Firmen zählen das **ganze Konto auf Equity** ab ihrem Tageswechsel (FTMO 00:00 Prag). Laufen auf dem Konto weitere EAs oder Handtrades, sieht der EA deren Verluste nicht. | hoch (Prop) | behoben: optionaler Konto-Tagesschutz `InpGuardOn` |
| 2 | Drawdown | Trailing-Höchststand (`gPeakEod`, `gPeakId`) lebt nur im Speicher. Nach Neustart von MT5/VPS startet er beim aktuellen Saldo, der Boden sinkt, der EA riskiert mehr als die Firma erlaubt. | hoch (trailing) | behoben: in GlobalVariables je Konto und Magic gesichert |
| 3 | Order | `ClosePos` setzte den Positions-Zustand auch bei **fehlgeschlagenem** Schließen zurück. In `SignalStep` wurde danach `hasPos = false` gesetzt, ein neues Signal konnte eine **zweite Position** eröffnen (Hedging-Konto) oder die alte vergrößern (Netting). | mittel | behoben: Zustand nur bei Erfolg, neuer Versuch auf der nächsten Kerze |
| 4 | Order | `SyncPos` ordnete eine nach Neustart gefundene Position immer der **laufenden** Session zu. Eine Position von gestern wurde dann nicht per „neue Session“ geschlossen (nur der Zeitstopp fing sie ab). | mittel | behoben: Session aus der Eröffnungszeit der Position |
| 5 | Zeitzone | Falsche `InpSrvTz` verschiebt Session, Opening Range und Termine um 1 h, ohne Meldung. Prop-Server haben eigene Zeitzonen. | mittel | behoben: Live-Prüfung Serverzeit gegen GMT, bei Abweichung kein neuer Trade (`InpTzCheck`, Standard an, im Tester aus) |
| 6 | Kosten | Keine Spread-Sperre. Bei weitem Spread (Session-Start, News, Rollover) startet der Trade sofort mit einem großen Teil von 1 R im Minus. | mittel | behoben: `InpMaxSpreadR` (Standard 0 = aus, empfohlen 0,15) |
| 7 | Order | Mindestabstand des Stops wurde vom Einstieg (Ask) statt von der Gegenseite (Bid) gemessen und ohne Freeze-Level. | niedrig | behoben |
| 8 | Lot | Keine Margin-Prüfung. Bei Prop-Hebel 1:30 (Indizes, Gold, Swing) wird die Order mit „no money“ abgelehnt, das Signal ist verbraucht. | niedrig | behoben: Größe wird auf 90 % der freien Margin gekürzt (nie vergrößert) |
| 9 | Order | Keine Wiederholung bei Requote/Kurs geändert. Signal ist danach verbraucht, Tester und Live laufen auseinander. | niedrig | behoben: eine Wiederholung zum frischen Kurs, gleiche Größe |
| 10 | Messung | Trade-CSV rechnete R immer mit dem Soll-Risiko (`InpRiskPct`). Bei abgerundeten Lots oder gedeckeltem Risiko ist R zu klein, das verzerrt `IG_PropMC` und die R-Auswertungen. | mittel (Messung) | behoben: R je Trade mit dem geplanten Risiko dieser Position, Spalten unverändert |
| 11 | Lot | `PointValue` über `OrderCalcProfit` ist richtig (Gold-Fehler vom 2026-11-09 bleibt behoben). Lot-Rundung nach unten, Max-Lots, Kommission und Zusatz-Slippage in der Größe: korrekt. | – | ok |
| 12 | Tageslimit | Eigener Tagesstopp, Prop-Tageslimit, Drawdown-Puffer und Deckel `Puffer/(k·MaxLoss+1)` mit k = CRV+1 bei Intraday-Trailing: rechnerisch richtig, im Python-Nachbau `qlab/prop.py` (`ea_cap`) gespiegelt. | – | ok |
| 13 | Order | Netting-Konto: Ein zweiter EA auf demselben Symbol würde mit IG verschmelzen. Hedging-Konto verwenden oder Symbole trennen. | Hinweis | offen |
| 14 | News | FTMO funded (Standard) sperrt **jede** Ausführung inkl. SL/TP ±2 min um Top-Events. Der EA schließt vorher nur, wenn die Termine in `InpNewsList` stehen. Ohne Liste droht ein Regelverstoß. | Hinweis | offen (Termine pflegen) |
| 15 | v6 | Im Münzwurf-Modus nimmt der Sweep-Einstieg den Stop der **Signal**-Richtung, die übrigen Einstiege den der Münz-Richtung. Nur Kontrolllauf betroffen. | niedrig | offen (dokumentiert) |
| 16 | Prop-MC | `IG_PropMC.mq5` verliert einen Trade, der als letzter auf einem Wochenende liegt (Schleife endet am letzten Trade-Datum). In `qlab/prop.py` behoben, im MQ5 nur dokumentiert. | niedrig | offen |
| 17 | Plattform | Topstep bietet nach meinem Stand **kein MetaTrader** (Futures über eigene Plattformen). IG v5/v6 laufen dort nicht ohne Neubau. FTMO bietet MT5. Vor Kauf prüfen. | Hinweis | – |

## Neue Eingaben (alle so voreingestellt, dass Backtests gleich bleiben)

- `InpGuardOn` (aus), `InpGuardPct` (4,0 % vom Konto), `InpGuardTz` (Berlin = Prag): Equity des ganzen Kontos gegen Saldo zum Tageswechsel. Unter der Grenze: eigene Position schließen, heute kein neuer Trade. Der Rest bis zur Grenze deckelt auch das Risiko neuer Trades. Für FTMO 2-Step: an, 4 % (1 % Puffer zum harten 5-%-Limit für Slippage/Gaps).
- `InpMaxSpreadR` (0 = aus): Spread höchstens dieser Anteil des Stop-Abstands.
- `InpTzCheck` (an, nur live).

Verhalten im Tester ohne neue Eingaben: gleich wie v5.00/v6.00, außer (a) sehr enge Stops werden jetzt gegen Bid/Ask + Freeze-Level geprüft, (b) Teil-Ausführungen zählen als Einstieg, (c) R in der CSV. Erwartung für den Paritätslauf: gleiche Deals, R-Spalte leicht anders.

## Empfohlene Einstellungen FTMO 2-Step 100K (nur Demo/Challenge, kein Echtgeld)

`InpAcct=100000`, `InpRiskPct=0.5`, `InpDayStopPct=1.0`, `InpPropDayPct=5.0`, `InpDdMode=1` (statisch), `InpDdAmt=10000`, `InpGuardOn=true`, `InpGuardPct=4.0`, `InpMaxSpreadR=0.15`, `InpSrvTz` passend zum FTMO-Server (die Zeitzonen-Prüfung meldet einen Fehler), Termine in `InpNewsList`.

Ob sich die Challenge lohnt, beantwortet P6 (`results/SUMMARY_p6_prop_mc.md`): beim gemessenen Vorteil nicht.

## Python-Nachbau

`tests/test_ea_ig_zeit.py`: Tageswechsel FTMO in Server-Zeit und Session einer Position nach Neustart, 1:1 aus dem MQL5-Code übertragen (Winter, Sommer, kurz nach Mitternacht, UTC-Server, US-Session). Ergebnis nebenbei: Bei einem Server mit New-York-Close-Zeit (GMT+2/+3) beginnt der FTMO-Tag um **01:00 Serverzeit**, nicht um 00:00.
