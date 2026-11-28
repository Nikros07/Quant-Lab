# R6b: Nachtrag Prop-Regeln

Stand 2026-11-28 · Quellen in firma-akte/.../recherche/REK-5 bis REK-7

REK-5, REK-6 und REK-7 lagen vor, jeweils mit Faktencheck. Ergänzt R6 (Abschnitt Prop-Profile). Profile sind Standardwerte mit dem Vermerk "Stand 11/2026 - Regeln prüfen". Leere Felder bedeuten: nicht belegt, nicht geraten.

## Kurzfassung
- Aufnahmefähig: MFFU Pro (50K/100K/150K), MFFU Rapid EOD mit DLL (25K/50K), MFFU Rapid 50K nur Evaluation, FundedNext Stellar 2-Step, E8 Pro.
- Nicht aufnahmefähig: Apex (offizielle Seiten 403, nur Suchzusammenfassungen und Drittseiten), Take Profit Trader (Hilfeseiten 403/404, 50K-Drawdown widersprüchlich), The5ers Hyper Growth (DD-Art unklar), FundingPips (mögliche Umstellung auf Flex, Seite 403).
- Reset-Zeit mit Zeitzone ist nur belegt bei MFFU Rapid EOD (18:00 ET) und FundedNext (00:00 Serverzeit, GMT+2 Winter / GMT+3 Sommer). E8: "00:00 Serverzeit", Zone unklar. MFFU Pro: nur "EOD", keine Uhrzeit.
- MFFU hat bei Pro und Rapid (Eval) bewusst kein Tageslimit; das ist belegt, kein Fehlwert.
- FundedNext: Tagesgewinn hebt laut offizieller Hilfeseite das Tageslimit an (REK-7 Faktencheck). Im Profil nur Startkapital-Basis, Hinweis "Prüfen".
- Alle MFFU-Werte kommen aus Hilfeartikeln, die direkt gelesen wurden; der Rapid-EOD-Artikel ist undatiert.

## Aufnahmefähige Profile

| Programm und Kontogröße | Tageslimit | Max-DD | DD-Art | Konsistenz % | Reset-Zeit und Zeitzone | Quelle |
|---|---|---|---|---|---|---|
| MFFU Pro 50K (Eval, Sim Funded; ab 2026-11-23) | keines (bewusst) | 2.000 USD | EOD ("Max Loss Limit"); nach erster Auszahlung statisch 50.100 | Eval 50 (One Day 50K: keine); Sim Funded keine | unklar (nur "EOD", keine Uhrzeit) | help.myfundedfutures.com/en/articles/17573707 (offiziell) |
| MFFU Pro 100K | keines (bewusst) | 3.000 USD | EOD; nach erster Auszahlung statisch 100.100 | Eval 50; Sim Funded keine | unklar | wie oben |
| MFFU Pro 150K | keines (bewusst) | 4.500 USD | EOD; nach erster Auszahlung statisch 150.100 | Eval 50; Sim Funded keine | unklar | wie oben |
| MFFU Rapid EOD mit DLL 25K | 500 USD, weich (Pause) | 1.000 USD | EOD-trailing (steigt nur bei Tagesschluss auf neues EOD-Hoch); Funded Sperre bei 100 USD | Eval 30; Auszahlung keine | 18:00 ET (America/New_York), nur DLL-Reset | help.myfundedfutures.com/en/articles/18337038 (offiziell, undatiert) |
| MFFU Rapid EOD mit DLL 50K | 1.000 USD, weich (Pause) | 2.000 USD | wie 25K | Eval 30; Auszahlung keine | 18:00 ET (America/New_York) | wie oben |
| MFFU Rapid 50K, nur Evaluation | keines (bewusst) | 2.000 USD | EOD | Eval 50 | unklar | help.myfundedfutures.com/en/articles/13134709 (offiziell, 2026-08-24) |
| FundedNext Stellar 2-Step (6K, 15K, 25K, 50K, 100K, 200K) | 5 % vom Startkapital | 10 % vom Startkapital | statisch | keine ("N/A") | 00:00 Serverzeit; Server GMT+2 (Winter), GMT+3 (Sommer) | help.fundednext.com/en/articles/8019811; fundednext.com/cfds/stellar-2-step (offiziell, Stand 2026-04-08) |
| E8 Pro (alle Größen) | 2,5 % vom Startkapital | 8 % vom Startkapital | statisch (bewegt sich nur bei erster Auszahlung) | keine | 00:00 Serverzeit, Zeitzone unklar | intercom.help/e8/en/articles/15274219-e8-pro; Reset: .../11769446-daily-drawdown (offiziell) |

Hinweise zur Tabelle:
- MFFU Rapid 50K Sim Funded: Drawdown 2.000 USD intraday-trailing (Sperre bei 100 USD), Tageslimit im Artikel nicht genannt, darum nicht aufgenommen. Wer die Funded-Phase braucht, lässt das Tageslimit leer.
- MFFU Pro Sim Funded Micro-Grenze (3/6/9) wirkt ungewöhnlich; fürs Profil ohne Belang.
- MFFU Pro: Alte Pro-Konten behalten alte Regeln.
- FundedNext: Basis ist das Startkapital. Ein Tagesgewinn hebt das Limit an (100K, 2.000 Gewinn = 7.000 Limit, nach Reset wieder 5 %). Nicht ins Standardprofil, Hinweis "Prüfen".
- E8 Pro: Tagesverlust 2,5 % ist offiziell, Myfxbook nennt 2 %/4 % (4 % gilt laut E8 nur für E8 One, anpassbar beim Checkout). E8 Pro v2 (Zweitquelle, ab 2026-06-01) ist nicht ausgewertet.

## Nicht aufnahmefähig

| Programm | Fehlende Angabe |
|---|---|
| Apex Trader Funding (alle Größen) | Offizielle Seiten per Abruf 403; Drawdown-Beträge (25K 1.000 / 50K 2.000 / 100K 3.000 / 150K 4.000) nur aus Suchzusammenfassungen und Drittseiten. Tageslimit nur beim 50K EOD (1.000 USD, Drittquelle). Reset 18:00 ET im Faktencheck unklar. Konsistenz-Widerspruch (PA 50 % gegen "keine Regel"). Aufnahme erst nach offizieller Gegenprüfung. |
| Take Profit Trader (alle Pläne) | Offizielle Hilfeseiten 403/404, Werte nur aus Suchtext. Drawdown-Betrag nur für 50K genannt (2.000), eine Vergleichsseite nennt 1.000. Tageslimit nur im EOD-Plan (25K 500 / 50K 1.000 / 150K 2.500; 75K und 100K fehlen). Reset-Zeit, Flat-Zeit, Sperrstufe nicht belegt. Plan-Umstellung 2026-11-23. |
| The5ers Hyper Growth | DD-Art unklar (statisch gegen trailing, Quellen widersprechen sich). Konsistenz nicht offiziell belegt. Tageslimit 3 % (Daily Pause), Reset 00:00 GMT+3 und Stop-out 6 % sind belegt. |
| FundingPips 2-Step Standard | Tageslimit 3 % oder 5 % ohne Zuordnung; mögliche Umstellung auf "2-Step Flex" (4 % täglich, 12 % Max-Loss) ab 2026-07-24 nur aus einem Review; Reset und DD-Art nicht bestätigt; offizielle Seite 403. |
| MFFU Rapid 25K, 100K, 150K (Intraday) | Artikel nicht gelesen. |
| MFFU Rapid 50K Sim Funded | Tageslimit nicht angegeben. |
| MFFU Signature, Builder, Legacy, Core | nicht gelesen. |

## Widersprüche und Unklares
- FundedNext: REK-7 Haupttext nennt "Tagesgewinn hebt Limit an" als widersprüchlich; der Faktencheck löst es auf (offizielle Hilfeseite: ja). Bis zur Klärung nur Startkapital-Basis und Hinweis "Prüfen".
- E8 Pro: Tagesverlust 2,5 % (offiziell) gegen 2 %/4 % (Myfxbook); Zeitzone der Serverzeit fehlt.
- Apex: Konsistenz 50 % gegen "keine Regel" (flux.ai, im Faktencheck ohne Stütze); 250K/300K möglicherweise abgeschafft (eine Quelle); Legacy-Konten vor 2026-03-01 mit anderen Regeln (z. B. 50K 2.500).
- TPT: 50K-Drawdown 2.000 gegen 1.000 (Vergleichsseite); ältere Drittseiten widersprechen sich beim Tageslimit, vermutlich vor 2026-11-23.
- MFFU: Uhrzeit und Zeitzone des "EOD" bei Pro und Rapid nirgends genannt; Flat-Zeit nirgends genannt; Rapid-EOD-Artikel undatiert. Faktencheck nutzt teils denselben Artikel erneut, keine unabhängige Zweitquelle.
- The5ers: DD-Art-Widerspruch zwischen The5ers-Seiten.
- FundingPips: Reset UTC+2/UTC+3/saisonal nicht bestätigt.
- Flat-Zeit (Wochenende, Halbtage) wurde in keinem der drei Berichte vollständig geprüft.
- Zugriffssperren (403) bei Apex, TPT, FundingPips: Werte aus diesen Quellen sind ohne offizielle Primärquelle.
