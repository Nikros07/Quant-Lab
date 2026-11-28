# R6: Recherche Prop-Regeln, Geldwerte, Pine v6

Stand 2026-11-28 · Quellen in firma-akte/.../recherche/REK-1 bis REK-4

Alle vier REK-Berichte lagen vor (jeweils mit Faktencheck). Aus R1 bis R5 (2026-11-24) wurden nur Kurzfazit und Ideen genutzt. Hinweis: Viele Prop-Seiten wurden nur über Suchtreffer gesehen; Regeln ändern sich oft und unterscheiden sich je Programm. Profile sind Standardwerte mit dem Vermerk "Stand 11/2026 - Regeln prüfen".

## Kurzfassung
- Geldwert: Bei Futures liefert `syminfo.pointvalue` den Multiplikator (GC1! = 100). Für Forex, Metall-CFD und Index-CFD ist der TradingView-Wert nicht belegt. Der eigene Fallback bleibt nötig, Index-CFD ohne sicheren Geldwert bleibt GELB.
- Broker-CFD-Werte schwanken: XAG 1000 (IC Markets) gegen 5000 (Blueberry, BlackBull). IC "XAUUSD 24/7" hat Kontraktgröße 1, nicht 100. Der feste XAG-Standard 5000 ist darum nur als Vorgabe mit Warnung (`pvWarn`) vertretbar.
- Tagesverlust-Basis ist nicht einheitlich (FTMO Kontostand zum Reset, FundingPips/The5ers das Höhere aus Balance und Equity, E8 Startkapital). Reset-Zeit und Zeitzone müssen Eingaben sein, Zonen als IANA-Name.
- Drawdown-Art gilt je Programm, nicht je Firma (FTMO 1-Step EOD-trailing, Instant intraday-trailing, 2-Step statisch). Topstep und Tradeify: am Tagesende berechnet, aber intraday überwacht, offene Gewinne und Verluste zählen.
- Konsistenz nur belegt für FTMO 1-Step 50 % und Instant 30 %, Topstep Combine 55 %, Tradeify Select Eval 40 %. Alles andere bleibt Eingabe.
- Pine: Grenze ist 100.256 Tokens, nicht Zeichen. Max. 64 Plots, 9 Tabellen, 40 eindeutige request.*-Aufrufe. Risiko-Alarme mit `alert.freq_once_per_bar_close`.
- News: Pine hat keinen belegten Kalender. Nur eine manuelle News-Pause (feste Zeiten, IANA-Zone) ist machbar. Fenster 2 bis 10 Minuten je Firma und Programm.
- Handy-Tabellen: keine offizielle Aussage, Test durch Nick.

## Prop-Profile

Spalten mit "unklar" bedeuten: nicht belegt oder widersprüchlich, kein Wert fürs Profil (siehe Abschnitt Unklares). Alle Quellen: Abruf 2026-11-28.

| Firma / Programm | Tagesverlust % | Basis | Reset-Zeit, Zeitzone | Max-DD % | DD-Art | Konsistenz % | News-Fenster Min | Flat-Zeit | Quelle | Sicherheit |
|---|---|---|---|---|---|---|---|---|---|---|
| FTMO 1-Step | 3 (des Startkapitals) | Kontostand (Balance) um Reset, Prüfung gegen Equity | 00:00 CE(S)T (folgt Sommerzeit) | 10 | trailing zum Tagesende | 50 (bester Tag / Gesamtgewinn, Bestellung ab 12.10.2026) | 2 vor bis 2 nach, nur finanziert, nicht in Challenge/Verification | keine in Challenge; finanziert: vor Marktpausen über 2 Std (nur Suche) | ftmo.com/en/how-to-pass-ftmo-challenge, ftmo.com/en/trading-objectives, ftmo.com/en/faq/can-i-trade-news | offiziell (Flat: Suche) |
| FTMO 2-Step | 5 | wie oben | 00:00 CE(S)T | 10 | statisch | keine | 2 vor bis 2 nach (nur finanziert) | wie oben | wie oben | offiziell |
| FTMO Instant | 3 | wie oben | 00:00 CE(S)T | 10 | trailing intraday, nur nach geschlossenen Trades | 30 | 2 vor bis 2 nach | wie oben | wie oben | offiziell |
| FundedNext Stellar 2-Step | 5 | unklar | unklar | 10 | statisch | keine ("N/A") | News erlaubt; Fenster unklar | Wochenende halten erlaubt | fundednext.com/cfds/stellar-2-step | offiziell (Basis, Reset unklar) |
| E8 Pro | 2,5 | Startkapital | unklar | 8 | statisch | keine | erlaubt (hohe Impact-News meiden empfohlen) | unklar | intercom.help/e8/en/articles/15274219-e8-pro | offiziell (Reset unklar) |
| The5ers Hyper Growth | 3 (Daily Pause, kein Kontoverlust) | Höheres aus Balance und Equity zum Reset | unklar (GMT+3 gegen Servermitternacht) | 6 (Stop-out) | unklar (statisch nur laut Zweitquellen) | unklar | unklar | Wochenende halten erlaubt | the5ers.com/faqs/how-does-the-daily-pause-work (nur Suche) | offiziell (Suche), Teile unklar |
| FundingPips 2-Step Standard | unklar (3 oder 5 je Konfiguration) | Höheres aus Eröffnungs-Balance und -Equity | unklar (UTC+3/UTC+2/CEST widersprüchlich) | 10 | unklar (statisch nur laut Blog) | unklar | 2-Step Pro 5; 1-Step 10; Labs keine; je Modell verschieden | unklar | help.fundingpips.com (nur Suche) | offiziell (Suche) teils unklar |
| Topstep Combine (Futures) | optional zubuchbar: 50K 1.000 / 100K 2.000 / 150K 3.000 USD; nicht bei TopstepX-Konten nach 2024-08-25 (nur Zweitquelle) | Tagesverlust in USD | unklar (Reset 5 PM CT nur Suchzusammenfassung) | MLL 50K 2.000 / 100K 3.000 / 150K 4.500 USD | EOD-aktualisiert, intraday überwacht, offen zählt mit; sperrt am Startsaldo (Combine) | 55 (Combine); XFA 40 als Payout-Voraussetzung | keine Regel, nur Empfehlung | 15:10 CT (keine neuen Positionen ab 15:08 CT) | help.topstep.com/en/articles/8284204, 8284197, 8284208 | offiziell |
| Tradeify (Futures) | Growth Eval 25K 600 / 50K 1.250 / 100K 2.500 / 150K 3.750 USD; Select Eval und Select Flex keiner | USD-Betrag | Pause bis 18:00 ET nur Zweitquelle, sonst unklar | je Konto (z. B. 50K Growth 2.000 USD) | EOD-trailing, intraday durchgesetzt, Berührung = Fail; Funded sperrt Floor, Eval nie | Select Eval 40; Growth Funded 35 (Suche) | erlaubt ohne Einschränkung | 16:45 ET, Feiertag 12:59 ET | intercom.help/tradeify/en/articles/12268167, help.tradeify.co (10495876, 10468320) | offiziell |
| Apex, TakeProfitTrader, MFFU | unklar | unklar | unklar | unklar | unklar (widersprüchlich) | unklar | unklar | unklar | nur Zweitquellen, offizielle Seiten 403/404 | unklar |

## Geldwerte

Geldwert = Wert einer Kursbewegung von 1,0 je Lot oder Kontrakt. Futures-Werte stammen aus Suchzusammenfassungen von Börsen- und Broker-Seiten (zweitquelle), außer wo vermerkt.

| Symbol oder Klasse | Geldwert je 1,0 | Lot-Schritt | Mindestgröße | TradingView syminfo.type | Quelle |
|---|---|---|---|---|---|
| ES | 50 USD (Tick 0,25 = 12,50) | 1 Kontrakt | 1 | nicht belegt | cmegroup.com ES contractSpecs (Faktencheck bestätigt) |
| MES | 5 USD (Tick 1,25) | 1 | 1 | nicht belegt | cmegroup.com Micro E-mini S&P |
| NQ / MNQ | 20 / 2 USD | 1 | 1 | nicht belegt | cmegroup.com FAQ Micro E-mini |
| YM / MYM | 5 / 0,50 USD | 1 | 1 | nicht belegt | cmegroup.com FAQ Micro E-mini (bestätigt) |
| RTY / M2K | 50 / 5 USD (Tick 0,1) | 1 | 1 | nicht belegt | cmegroup.com FAQ (bestätigt) |
| GC / MGC | 100 / 10 USD | 1 | 1 | nicht belegt (Doku: GC1! pointvalue 100) | Pine-Doku chart-information (offiziell); cmegroup.com microsuite |
| SI / SIL | 5000 / 1000 USD (SIL Tick 0,005 = 5 USD) | 1 | 1 | nicht belegt | ampfutures.com; CME-Regelwerk Kap. 121 (bestätigt) |
| CL / MCL | 1000 / 100 USD (Tick 0,01) | 1 | 1 | nicht belegt | cmegroup.com Micro-WTI Fact Card (bestätigt) |
| FDAX / FDXM / FDXS | 25 / 5 / 1 EUR | 1 | 1 | nicht belegt | eurex.com DAX-Futures-34642 und Kontraktspezifikationen (bestätigt) |
| FESX | 10 EUR (Tick ab 07.12.2026 evtl. 0,1; Multiplikator unverändert) | 1 | 1 | nicht belegt | eurex.com Euro-Stoxx-50-Futures |
| Forex-Paare (Standardlot) | 100.000 Basiseinheiten (aus dem Code, nicht neu recherchiert) | unklar | 0,01 Lot bei IC Markets für Gold/Silber; Forex nicht belegt | nicht belegt | R3-6 (Code); Pine-Doku nennt keinen Forex-pointvalue |
| XAUUSD CFD (IC Markets, Blueberry) | 100 (USD je Lot) | unklar | 0,01 Lot | nicht belegt | cdn.icmarkets.com Commodity Specification Sheet; helpcenter.blueberrymarkets.com |
| XAUUSD 24/7 (IC Markets) | 1 | unklar | 0,1 Lot | nicht belegt | cdn.icmarkets.com (offiziell) |
| XAGUSD CFD IC Markets | 1000 | unklar | 0,01 Lot | nicht belegt | cdn.icmarkets.com (offiziell) |
| XAGUSD CFD Blueberry / BlackBull | 5000 | unklar | 0,01 Lot | nicht belegt | helpcenter.blueberrymarkets.com; BlackBull nur Suchsnippet |
| Index-CFD US30, NAS100, US500, GER40, UK100 | nur Blueberry belegt: 10 je Lot; IC, Pepperstone, FTMO nicht gefunden | unklar | 0,01 Lot (Blueberry) | nicht belegt | helpcenter.blueberrymarkets.com |

`syminfo.type` kennt laut Pine-Doku: stock, futures, index, forex, crypto, fund, dr, cfd, bond, warrant, structured, right (offiziell). Welcher Wert für welches Symbol gilt, ist nicht belegt und muss am Chart geprüft werden.

## Pine-v6-Fallen

Quellen: Pine-Doku (tradingview.com/pine-script-docs), Seiten limitations, time, sessions, alerts, other-timeframes-and-data, visuals/tables, jeweils abgerufen 2026-11-28 (REK-4, REK-3, REK-2).

- Grenze sind 100.256 Tokens je Indikator, keine Zeichengrenze. "90.000 Zeichen" ist nur ein Vorsichtswert (limitations).
- Compile-Anfrage max. 5 MB; "inkl. ungenutztem Code" ist nicht belegt (limitations).
- Max. 64 Plots; jedes `alertcondition()` zählt als ein Plot (limitations).
- Max. 9 Tabellen, eine je Position; eine neue am selben Platz ersetzt die alte (tables).
- Labels, Lines, Boxes: Standard 50, bis 500 über `max_labels_count` usw.; Polylines 100 (limitations).
- 1.200 Variablen je Scope; Schleife max. 500 ms je Bar; Compile max. 2 Min, nach 3 Warnungen in Folge 1 Stunde Sperre (limitations).
- Tabellen-Setter nur in `if barstate.islast` befüllen; `table.cell()` überschreibt alle Eigenschaften der Zelle (tables).
- Max. 40 eindeutige request.*-Aufrufe; jeder Funktionsaufruf mit request.* zählt einzeln. Ob Expert 40 oder 64 hat, ist unklar (limitations, TradingView-Support).
- `request.security` ohne `[1]`-Versatz repaintet; `lookahead_on` ohne `[1]` gibt Zukunftswerte (other-timeframes).
- `ignore_invalid_symbol` unbedingt setzen: sonst stoppt ein ungültiges Symbol das Skript (other-timeframes; Standardwert nicht wörtlich belegt).
- `currency`-Umrechnung nutzt den Vortageskurs, passt nicht zu Intraday-Kursen (other-timeframes).
- `ta.sma(request.security(...))` ist nicht gleich `request.security(..., ta.sma(...))` (other-timeframes).
- Zeitzonen als IANA-Name ("America/New_York"), nie "UTC-4": fester Offset folgt der Sommerzeit nicht (time).
- `time()`, `hour()` usw. nutzen ohne Zonenangabe die Börsenzeitzone des Symbols, nicht die Chart-Zone (time, sessions).
- Session-String "HHmm-HHmm:Tage" mit 1 = Sonntag bis 7 = Samstag; "0" ist ungültig (sessions).
- Feiertage und Halbtage: Doku nennt sie nicht; Verhalten je Symbol unklar (sessions, time).
- `alert()` hat Standard `once_per_bar` und feuert nur in der Echtzeit-Bar. Risiko-Alarme mit `alert.freq_once_per_bar_close`, sonst Alarm vor Balkenschluss möglich (alerts).
- `alertcondition()` nur konstanter Text, nur Indikator, nicht in bedingten Blöcken (alerts).
- Tabellen-Textgrößen als Punktwerte (tiny 8 usw.) nicht belegt; nur die Namen `size.tiny` bis `size.huge` verwenden (tables, Faktencheck).

## Widersprüche und Unklares

Tagesverlust und Regeln der Firmen
- FundedNext: Basis und Reset des Tagesverlusts nicht genannt; Stellar 1-Step 3 % oder 5 % widersprüchlich. Nicht ins Profil.
- FundingPips: Tagesverlust 3 % oder 5 % je Konfiguration; Reset UTC+3, Winter UTC+2 oder CEST widersprüchlich; Konsistenz, Hebel, Wochenende nicht ermittelt; Seiten nur über Suche, DD-Art nur laut Blog statisch.
- The5ers: Reset der Daily Pause (GMT+3 oder Servermitternacht), ob Pause schon in der Challenge gilt, Konsistenz, News-Regel (Quellen widersprechen), DD-Art; Hebel 1:30 gegen 1:100.
- E8 Pro: Reset-Zeit des Tagesverlusts und Wochenend-Regel nicht genannt; Zweitquellen widersprechen bei News.
- FTMO: Hebel je Klasse; Wochenend-Regel nur Suchtreffer; MT-Serverzeit kann vom CE(S)T-Reset abweichen.
- Topstep: Reset-Zeit des Tagesverlusts nur Suchzusammenfassung (5 PM CT); DLL entfällt bei TopstepX-Konten ab 2024-08-25 (nur Zweitquelle).
- Tradeify: DLL-Folge und Reset nur Zweitquelle; Blog nennt 16:59 ET als harten Stopp, Hilfecenter 16:45 ET (Hilfecenter maßgeblich).
- Apex 4.0, TakeProfitTrader PRO, MFFU: Drawdown-Typ (intraday oder EOD), Startwerte, DLL, Kontraktgrenzen, Flat-Zeit alle unklar; offizielle Seiten nicht lesbar.
- Alle Prop-Regeln ändern sich häufig (z. B. FTMO 1-Step Konsistenz neu ab 12.10.2026, Apex 4.0 ab 2026-03).

Geldwerte
- `syminfo.pointvalue` für Forex-, Metall- und Index-CFD-Symbole nicht belegt (1 oder Kontraktgröße); `syminfo.type` je Symbol nicht belegt. ES1! pointvalue 50 nicht in der Doku-Seite selbst.
- Index-CFD-Kontraktgröße (1 oder 10 je Lot) je Broker verschieden; für IC, Pepperstone, FTMO nicht gefunden.
- XAG 1000 (IC) gegen 5000 (Blueberry, BlackBull); IC "XAUUSD 24/7" Kontraktgröße 1.
- Lot-Schritt bei allen Brokern nicht belegt.
- CME- und Eurex-Werte nur aus Suchzusammenfassungen, nicht aus gelesenen Börsenseiten; FESX-Tickänderung 12/2026 nur Entwurf.

Pine
- Zeichengrenze nicht belegt; echten Test macht die GF per Compiler.
- Feiertage und Halbtage in Pine; Nachrichtenlänge und Aufrufgrenze von `alert()`; Zeilen- und Spaltenmaximum von Tabellen.
- Handy-App-Darstellung von Tabellen; Bestätigung, dass Pine keinen Wirtschaftskalender hat; Limits je TradingView-Plan (Nicks Plan nicht geprüft).
- Time- und other-timeframes-Seite nur bis Zeichen 100.000 gelesen.

## Empfehlungen für v5.2
1. Alarm und Tabelle nennen nie eine Größe, wenn der Geldwert fehlt, unsicher ist (`pvWarn`) oder die Größe 0 ist; Größe 0 mit Grund anzeigen (R3-1, R4).
2. Geldwert-Automatik: XAU/XAG vor der Forex-Prüfung, Warnung bei Abweichung. Index-CFD ohne sicheren Geldwert bleibt GELB mit Hinweis "Geldwert eintragen". Für XAG und "24/7"-Gold Warnhinweis, dass Broker abweichen.
3. Prop-Profile (nur Full) setzen nur belegte Standardwerte, Standard bleibt "Eigene Regeln", Hinweis "Stand 11/2026 - Regeln prüfen". Unklare Felder bleiben leer, nicht geraten.
4. Tagesverlust-Eingaben: Basis (Startkapital, Kontostand, Höheres von Balance und Equity), Reset-Stunde und Zeitzone als IANA-Name, offenen Gewinn/Verlust ein oder aus.
5. Drawdown-Art je Programm wählbar (statisch, EOD-trailing, intraday-trailing); Konsistenz in Prozent als Eingabe, nur Full.
6. News-Pause per Eingabe (Beginn, Ende, IANA-Zone), in Lite und Full; kein Kalender, Termine pflegt Nick.
7. Risiko-Alarme mit `alert.freq_once_per_bar_close`; `request.security` weiter nur mit `[1]` und `ignore_invalid_symbol`; Zonen nur als IANA-Name.
8. Full unter der Token-Grenze halten (Vorsichtswert 90.000 Zeichen); Tabellen nur in `barstate.islast` befüllen, eine Warnzeile oben, Wochenende und Halbtage als Hinweis in der Anleitung.
