# Datenprüfung: Open NaN/0 bei gültigem Close (2026-11-30)

Anlass: `qlab/engine.py` verliert die Tagesrendite, wenn Open NaN ist (beide Teilfaktoren = 1), und
setzt die Position auf null, wenn Open = 0 ist (Übernacht-Faktor 0). Bei Open < 0 dreht sie das Vorzeichen.
Der Engine-Fix läuft in einem anderen Thread; hier wurde kein Engine-Code geändert.

## Zählung (Yahoo, frisch geladen 2026-11-30, bis 2026-11-27)
Skript `scripts/check_open_defekte.py`, Tabelle `results/OPEN_DEFEKTE.csv`.
78 Yahoo-Ticker (alle SPEC-Ticker der Strategien + H5-Marktliste), davon mit defekten Tagen: **2**.

| Ticker | Tage | Open NaN | Open ≤ 0 | Datum | Bedeutung |
|---|---|---|---|---|---|
| CL=F | 6594 | 0 | 1 | 2020-04-21 (Open −14,00) | Ölpreis-Crash; CL=F ist im Korb a priori ausgeschlossen (Close −37,63 am Vortag) |
| ^IRX | 16705 | 0 | 1 | 2020-03-30 (Open −0,043) | Zinssatz, nur Signal, wird nicht gehandelt; negativer Wert ist echt |

Alle anderen 76 Ticker, darunter alle 17 Märkte des MA12-Korbs, SPY, IEF und alle ETFs: **0 Tage**.

## Wirkung auf die Urteile
- **MA12-Korb P2/H11/H12 (`base1x`, 8,07 % / −16,0 % gegen B&H 9,07 % / −46,9 %):** rechnet nur mit
  Schlusskursen (`sleeve`/`sleeve2`, B&H über `close.pct_change`). Vom Open-Fehler **nicht betroffen**.
- **H5/H6 (Engine, Folgeschluss):** Die 17 Korbmärkte haben 0 defekte Tage, ^GSPC läuft mit Open = Close.
  Bereinigung ändert keinen Wert, **Urteil unverändert**. Nur der Einzelmarkt CL=F in H5 ist betroffen,
  dort ist das Ergebnis aber schon wegen des negativen Schlusskurses wertlos (B&H −100 %) und ausgeschlossen.
- **ETF-Strategien und Pflicht-Konkurrenten (SPY-B&H, 60/40) in `run_all.py`:** 0 defekte Tage, unverändert.

**Ergebnis: Kein bisheriges Urteil ändert sich.** Der Fehler ist trotzdem echt und muss gefixt werden
(neue Daten, Futures, Krypto-Börsen können Open-Lücken liefern).

## Grenzen
- Geprüft wurden die heutigen Yahoo-Daten. Ältere lokale Caches auf Nicks Rechner könnten NaN-Opens
  enthalten haben; die gespeicherten Ergebnisse (H5 `Datenqualität`) passen aber zu den heutigen Daten.
- Getrennt davon: Viele Indizes haben in frühen Jahren Open = Close (z. B. ^N225 39 %, ^IXIC 25 %,
  ^AXJO 22 % der Tage). Das verliert keine Rendite, macht aber "Ausführung zur Eröffnung" dort zu
  "Ausführung zum Schluss". Für den Korb egal (Folgeschluss).
- `scripts/check_open_bereinigt.py` (Neurechnung roh gegen bereinigt) liegt bei, wurde aus Zeitgründen
  nicht zu Ende gerechnet; bei 0 bereinigten Tagen im Korb ist das Ergebnis identisch.
