# EA-Schutzpfade, Teil 2: MT5-Strategietester, nur Mechanik (2026-11-29)

EA: `deploy/mt5/TrendFilter_MA12_v3.mq5` v3.10 (unverändert; installiertes `.ex5` stammt aus derselben Quelle, `.mq5` im MT5-Ordner byte-gleich). Symbol US500, D1, MetaQuotes-Demo, Modell 1 (1-Minuten-OHLC), Hebel 1:100, ini in UTF-16 (`deploy/mt5/run_mt5.ps1`, 20-Minuten-Limit je Lauf). Testfenster alle 2021 (vor dem Holdout). Es werden nur Log-Zeilen und Order-Anzahlen berichtet. Läufe: 6 von 6, jeder unter 25 s, kein Hänger.

Erwartung laut `scripts/check_ea_lot_path.py` und `docs/DEMO-PRUEFPLAN-EA.md` (Teil 1). Alle Roh-Logs und ini-Dateien: `results/mt5_mechanik_2026-11-29/`.

| # | Pfad | Erwartung | Log-Beleg | bestanden |
|---|---|---|---|---|
| 1 | Konto zu klein für Mindestlot (Konto 100 USD, Exposure 1.0, Mindestlot 0,1 = 376 % des Soll) | Kein Kauf, keine Wiederholung; Meldung `Konto zu klein ...` und `Lotgröße 0 – Kauf übersprungen` | `lot_konto_klein.log.txt`: 84 Signaltage (2021.01.04 bis 04.30), 84 mal `Konto zu klein: Mindestlot 0.10 ergäbe 376 % ...`, 84 mal `Lotgröße 0`, 0 Deals, 0 `Kauf fehlgeschlagen`. Der Tester meldet Endsaldo 100,00. Der Versuch kommt täglich neu (je Tagesbalken genau einer), nicht gedrosselt wiederholt: wie Frage A im Prüfplan. | ja |
| 2 | Feste Lots unter dem Minimum (`InpFixedLots=0.001`, Mindestlot 0,1, Schritt 0,1) | Laut Python-Nachbau (`test_fixed_lots_umgehen_25_prozent_schutz`): still auf Minimum angehoben, kein Schutz | `lot_fest_unter_min.log.txt`: `LONG eröffnet: 0.10 Lots @ 3760.90` am 2021.01.04 01:00, danach an 83 weiteren Signaltagen kein weiterer Kauf. Deal-Liste: 1 buy 0,1, am Testende 1 sell 0,1 (Tester schließt am Ende). Das ist Frage D, im Tester bestätigt, kein Fehler im Nachbau. | ja (bestätigt D) |
| 3 | Keine doppelte Order bei offener Position | Genau ein Kauf, danach `Position: long`, kein zweites `LONG eröffnet` | Lauf 2 (84 Signaltage, 1 Kauf) und Lauf 3 (40 Signaltage, 1 Kauf 26,5 Lots, 1 Schluss am Testende). Jeweils genau eine Position. | ja (nur für den Fall ohne vorherige Ablehnung) |
| 4 | Erzwungene Ablehnung per Zufallsverzögerung und Abweichung 0 (`ExecutionMode=-1`, `InpSlippage=0`) | Kauf wird abgelehnt (Requote), Wiederholung nach 5 Minuten | `ablehnung_versuch1.log.txt`: Kauf lief sofort durch (`deal #2 buy 26.5 US500 at 3760.90`, 3 s Verzögerung), keine Ablehnung. Der Tester füllt zum ersten Tick-Kurs, Requotes entstehen so nicht. | Versuch ohne Wirkung, Pfad nicht ausgelöst |
| 5 | Erzwungene Ablehnung per Symbol im Modus „nur Schließen“ (ALUMINIUM, `SYMBOL_TRADE_MODE=3`, per Probe gefunden: `QL_ProbeSymbols.mq5`, `probe_symbole.log.txt`) | `Kauf fehlgeschlagen: 10044 ...`, Wiederholung frühestens nach 5 Minuten, höchstens 12 je Tag, dann `Wiederholversuche ... aufgebraucht` | Tester startete nicht: Das Terminal lud die Historie von ALUMINIUM nach und meldete `last test passed with result "some error after pass finished"` (zweimal, Lauf 5 und 6; kein EA-Log, siehe `ablehnung_closeonly.FEHLSTART_terminal_journal.txt`). Ursache nicht geklärt (wahrscheinlich keine nutzbare Historie für 2021). | **nein, nicht geprüft** |

Zusammenfassung: Lot-Minimum und Lot-Schutz sind im Tester belegt (Pfade 1 und 2). Die Pfade Ablehnung, gedrosselte Wiederholung, Erschöpfung nach 12 Versuchen und „Wiederholung dann genau ein Kauf“ sind im Tester **nicht** ausgelöst worden. Sie bleiben auf Code-Review plus Demo-Prüfplan Schritt 3 und 4 angewiesen.

Hinweise
- Reiner Mechaniktest: Der kleine Kontostand (Lauf 1), die festen Lots 0,001 und 1,0 sowie 26,5 Lots (Exposure 1.0 bei 100.000 USD) sind keine Strategie-Parameter, sondern erzwingen die Pfade. Kein Ergebnis dieser Läufe sagt etwas über Rendite aus. Gewinne/Verluste werden nicht berichtet.
- Der Tester liefert beim ersten Tick eines Tages praktisch immer einen Fill. Erzwungene Ablehnungen gelingen nur über Symbole mit Handelsbeschränkung, das passende Symbol braucht eine nutzbare Historie.
- Hilfs-EA `QL_ProbeSymbols.mq5` (liest nur Symboleigenschaften, handelt nicht) liegt in `Experts\QuantLab` des MT5-Ordners und als Kopie im Ergebnisordner. Zeigt unter den ersten 400 auffälligen Symbolen nur ALUMINIUM (nur Schließen), AUDSEK (Füllmodus 0) und AUS200 (Volumenlimit 15 bei Maximum 5 je Order); der Rest des Alphabets wurde wegen Platzhalter-Symbolen (Modus 0) nicht erreicht.
- Nach den Läufen ist MT5 geschlossen (ShutdownTerminal=1); das Demokonto zeigte laut Journal 2 offene Positionen, nicht vom EA. MT5 muss von Nick wieder gestartet werden.

Nächste Schritte (nicht ausgeführt, Lauflimit 6 erreicht)
1. Probe-EA mit Filter „Modus 3 oder 1/2, vmax > 0, Historie 2021 vorhanden“ (Symbole mit Modus 0 ausblenden) und Ablehnungssymbol wählen.
2. Mit diesem Symbol: Ablehnung, Abstände der Versuche (>= 300 s), Erschöpfung nach 12; Wiederholung mit anschließendem Erfolg gelingt nur, wenn die Beschränkung endet (z. B. Symbol mit Handelszeit, Demo-Prüfplan Schritt 3 und 4 von Hand).
3. Margin-Pfad (Frage A): Konto 100 USD und `InpFixedLots=1`: erwartet `Nicht genug freie Margin ... – Kauf übersprungen`, keine Wiederholung.
