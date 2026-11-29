# EA v3.11: Regression und Mechanik im MT5-Tester (2026-11-30, Runde 3, Welle C)

Dateien: `results/mt5_v311/`. v3.10 = `git show HEAD:deploy/mt5/TrendFilter_MA12_v3.mq5`, als `TrendFilter_MA12_v310ref` kompiliert (0 Fehler). v3.11 = Projektdatei (identisch zur installierten Kopie). US500 D1, 2012.01.01 bis 2022.12.31, Standard-Eingaben, Konto 10.000 USD, 1:100.

## 1. Regression: identisch, ja

| | v3.10 | v3.11 |
|---|---|---|
| Deals | 16 | 16 |
| Endsaldo | 12.201,02 USD | 12.201,02 USD |
| Deal-Liste (Zeit, Richtung, Volumen, Preis) | gleich | gleich |

Liste: `deals_vergleich.txt` (8 Käufe/8 Verkäufe, erster Kauf 2013.08.01 mit 5,9 Lots, letzter Verkauf 2022.05.02). Rohzeilen: `reg_v310.deals.txt`, `reg_v311.deals.txt`; Tester-Logs gekürzt: `reg_v31?.seg.txt`.

Abweichung vom Auftrag: **Modell 2 (nur Eröffnungskurse) statt Modell 1.** Mit Modell 1 blieb der Tester im Lauf v3.10 bei 2017.05.16/17 praktisch stehen (rund 15 Minuten je Tag, Zeitlimit 20 Minuten überschritten, zwei Abbrüche; `abgebrochen_reg_v310_model1_*`). Der EA wertet nur den Tagesbalken aus, daher sind die Deal-Zeiten und Preise im Modell 2 aussagekräftig, aber es ist nicht das verlangte Modell.

## 2. Mechanik

| Pfad | Ergebnis | Beleg |
|---|---|---|
| D: `InpFixedLots=0,001`, Mindestlot 0,1 (US500, 2021.01.01-03.15, Konto 100.000) | **bestanden: ja.** Kein Kauf, je Signaltag `Feste Lots 0.0010 unter Mindestlot 0.1000 (10000 % des Solls) - kein Kauf` und `Lotgröße 0 Kauf übersprungen`, 0 Deals, Endsaldo 100.000,00. (Mit v3.10 war an gleicher Stelle noch ein Kauf von 0,10 Lots entstanden, siehe `EA_MECHANIK_2026-11-29.md`.) | `d_fixed_0001.seg.txt` |
| E: Lot-Schritt 0,001 | **offen.** Hilfs-EA `QL_ProbeStep.mq5` (sucht Symbole mit Schritt < 0,01) kam im Tester nicht zum Laufen (Lauf nach 0,5 s beendet, kein Ergebnis); Laufbudget damit aufgebraucht. Python-Nachbau ist getestet, Tester-Beleg fehlt. | `probe_step.ini`, `compile_probestep.log` |
| B: SL-Wiederholung nach fehlgeschlagener Stop-Anfrage | **offen**, nicht im Tester ausgelöst (Stop-Level von US500 nicht ermittelt, da Probe fehlgeschlagen). | |
| C: TP innerhalb Stop-Level | **offen**, wie B. | |

## Läufe: 6 von 6
1 und 2: v3.10 Modell 1 (abgebrochen, Hänger), 3: v3.10 Modell 2, 4: v3.11 Modell 2, 5: Probe (fehlgeschlagen), 6: Mechanik D.

## Nebenhinweise
- Eine erste Aufrufform lief mit falschem ini-Pfad (MT5 startete ohne Test, 11 Minuten Leerlauf, per Hand beendet); kein Testlauf.
- MT5 ist nach dem letzten Lauf geschlossen (ShutdownTerminal=1).
- Nächster Schritt für E/B/C: Probe mit längerem Fenster (z. B. 2021.01.01-03.15 wie `QL_ProbeSymbols2`) und danach je ein Lauf für E und B/C (mindestens 2 weitere Läufe).
