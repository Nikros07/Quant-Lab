# EA v3.12: MT5-Regression gegen v3.11 (2026-11-30, Runde 4, DEV-T)

Dateien: `results/mt5_v312/`. v3.11 = git HEAD, installiert als `TrendFilter_MA12_v311ref` (Experts\QuantLab). v3.12 = Projektdatei `deploy/mt5/TrendFilter_MA12_v3.mq5`, installierte Kopie byte-gleich (cmp geprüft). US500 D1, Konto 10.000 USD, 1:100, nur Daten vor 2023 (letzter Logtag 2022).

## Ergebnis: v3.11 und v3.12 deal-gleich in allen 3 Läufen

| Lauf | Zeitraum | Modell | Eingaben | Deals v3.11 / v3.12 | Endsaldo v3.11 / v3.12 | Deals gleich |
|---|---|---|---|---|---|---|
| 1 | 2012.01.01-2022.12.31 | 2 (nur Eröffnungskurse) | Standard | 16 / 16 | 12.201,02 / 12.201,02 | ja |
| 2 | 2012.01.01-2016.12.31 | 1 (1-Minuten-OHLC) | Standard | 6 / 6 | 10.435,01 / 10.435,01 | ja |
| 3 | 2021.01.01-2022.12.31 | 1 (1-Minuten-OHLC) | `InpStopMode=3`, `InpUseTrail=true` | 8 / 8 | 9.853,68 / 9.853,68 | ja |

Verglichen wurden Zeit, Richtung, Volumen, Symbol, Preis (`deals_vergleich.txt`, `*.deals.txt`). Zusätzlich alle Log-Zeilen des Experten ohne Log-Präfix und mit normalisiertem Versionsstring (v3.11/v3.12 -> vX): in allen drei Läufen 0 Zeilen nur in einer Fassung.

- Lauf 1 stimmt außerdem mit dem v3.11-Lauf aus `results/mt5_v311/` überein (16 Deals, 12.201,02).
- Lauf 3 (Trail an): Der Trail griff im Lauf (Verkäufe mitten im Monat, z. B. 2021.09.20 20:03 zu 4331,94, 2022.01.20 zu 4500,61, 2022.02.24 zu 4163,78). v3.12 verhält sich dabei gleich wie v3.11. **Unterschiede: keine**, daher nichts zu erklären. Das ist erwartbar, da G/F2/F3/F4 nur bei Neustart mit offener Position, Bid <= 0, Freeze-Level über Stop-Level bzw. Lot-Rebalance (`InpUseVol`) wirken.
- Modell 1 lief diesmal ohne Hänger (je Lauf rund 15-18 s); der Auftrag (Modell 1 für Lauf 2 und 3) ist erfüllt. Lauf 1 im Modell 2 wie im Auftrag.

## Grenzen
- Nicht im Tester ausgelöst (wie bekannt): G (Neustart), F2 (Freeze-Level), F3 (Bid <= 0), F4 (Rebalance mit `InpUseVol`). Die Regression zeigt nur, dass der Standardpfad und der Trail-Pfad unverändert sind. Prüfung dieser Punkte: Code-Review (DEV-R) und Demo-Prüfplan.
- Gesperrter Holdout (ab 2023) nicht berührt.

## Läufe: 6 von 8
Je Lauf v3.11 und v3.12. MT5 ist geschlossen (ShutdownTerminal=1, kein terminal64-Prozess).

## Nebenhinweise
- Erster Anlauf: `run_all.sh` übergab einen falschen ini-Pfad (Variable nicht aufgelöst); MT5 startete ohne Test, ich habe das hängende MT5 beendet. Kein Testlauf, kein Ergebnis, nicht mitgezählt. Skript korrigiert.
- Dateien: `mk.py` (wie v3.11, plus Modell als 8. Argument), `run_all.sh`, `cmp.py`, `r?_v31?.ini`, `_full_r?_v31?.log` (ungekürzte Tester-Log-Abschnitte je Lauf, je 0,15-0,7 MB), `r?_v31?.deals.txt`.
- Referenzkopie `TrendFilter_MA12_v311ref` wurde von DEV angelegt und unverändert genutzt; sonst nichts im MT5-Ordner geändert.

## Runde 2 (nach M1)

Neu kompiliertes v3.12 (`.ex5` 10:57, mit `RetryRestoreSl`), Referenz weiter `TrendFilter_MA12_v311ref` (Logs aus Runde 1 unverändert). Installierte Kopie der Projektdatei per cmp byte-gleich geprüft. Daten nur vor 2023.

| Lauf | Zeitraum | Modell | Eingaben | Deals v3.11 / v3.12 neu | Endsaldo v3.11 / v3.12 neu | Deals gleich |
|---|---|---|---|---|---|---|
| 1 | 2012.01.01-2022.12.31 | 2 | Standard | 16 / 16 | 12.201,02 / 12.201,02 | ja |
| 3 | 2021.01.01-2022.12.31 | 1 | `InpStopMode=3`, `InpUseTrail=true` | 8 / 8 | 9.853,68 / 9.853,68 | ja |

- Verglichen inhaltlich: Zeit, Richtung, Volumen, Symbol, Preis; zusätzlich alle Experten-Logzeilen (Version normalisiert): 0 Zeilen nur in einer Fassung. Auch gleich zum v3.12-Lauf aus Runde 1.
- M1 (RetryRestoreSl) greift nur bei Neustart mit offener Position ohne bestimmbaren SL; im Tester nicht ausgelöst. Die Regression zeigt nur: Standard- und Trail-Pfad unverändert.
- Läufe Runde 2: 2 (Limit 3). Gesamt mit Runde 1: 8. MT5 geschlossen (kein terminal64-Prozess).
- Dateien: `mt5_v312/r1_v312_r2.ini`, `r3_v312_r2.ini`, `_full_r1_v312_r2.log`, `_full_r3_v312_r2.log`, `r?_v312_r2.deals.txt`, `deals_vergleich_r2.txt`, `cmp_r2.py`.
