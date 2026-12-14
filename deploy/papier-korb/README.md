# Papier-Korb MA12 (17 Märkte, Gewicht 0,7)

Täglicher **Papierhandel** des Trendfilter-Korbs per GitHub Actions, als unabhängige Python-Referenz zum
MT5-Demo-Lauf. Kein echtes Geld, kein Broker, keine Secrets, keine Orders (`test_paper_only_no_broker_code`).

## Regel
- Märkte (H6, H5 ohne `CL=F`): `^GSPC ^IXIC ^DJI ^N225 ^FTSE ^GDAXI ^FCHI ^HSI ^AXJO ^GSPTSE ^KS11 ^STOXX50E EEM EFA TLT GC=F BTC-USD`.
- Je Markt: Schluss des letzten abgeschlossenen Monats ≥ Mittel der letzten 12 Monatsschlüsse → long, sonst Cash.
- Ziel je Markt: `0,7 × NAV / 17` wenn long, sonst 0 (H22 `scale70`). Rest bleibt Bargeld (ohne Zins).
- Umschichtung je Markt einmal pro Monat zum ersten Schlusskurs des neuen Monats (Backtest: Schluss Folgetag).
  Dabei wird jeder Markt wieder auf das Gleichgewicht gebracht. Kosten 10 bp auf jeden gehandelten Betrag.
- Daten: Yahoo, `auto_adjust=True` wie im Prüfstand. Wechselkurse ignoriert wie im Backtest.
- Vergleich (Pflicht): Depot `bh_korb` = derselbe Korb voll investiert, monatlich ausgeglichen.

## Sicherungen (NO TRADE ist Standard)
- Laufender Monat geht nie ins Signal ein (Test `test_current_month_is_ignored`).
- Fehlender Monat, veralteter Monatsschluss (letzter Kurs vor dem 24.) oder Ladefehler → in diesem Markt kein Handel.
- Weniger als 12 gültige Signale → an dem Tag gar kein Handel.
- Noch kein Kurs aus dem neuen Monat → kein Handel zum alten Kurs.
- Zweiter Lauf am selben Tag: nur neue Bewertung, keine doppelten Trades.
- Kein Hebel: Gewicht ≤ 1, Kosten werden aus Bargeld bezahlt, Bargeld bleibt ≥ 0.

## Dateien (Zweig `papier-korb-log`, Ordner `deploy/papier-korb/log/`)
| Datei | Inhalt |
|---|---|
| `nav.csv` | je Lauf und Depot: NAV, Bargeld, investierter Anteil, Anzahl Positionen |
| `signals.csv` | je Monat und Markt: Monatsschluss, MA12, Abstand, LONG/CASH |
| `trades.csv` | jeder Papier-Trade mit Kurs, Kursdatum, Betrag und Kosten |
| `state.json` | Depotzustand (Stück, Bargeld, letzte Kurse) |

Der Log liegt bewusst auf einem eigenen Zweig, damit `main` nicht täglich Bot-Commits bekommt.

## Lokal
```
pip install -r requirements.txt
python -m pytest -q tests
python -m korb --dir log            # ein Tageslauf, schreibt nach log/
```

## Abgleich mit MT5
`signals.csv` enthält dieselben Spalten wie das EA-Log (Monatsschluss, MA12, Signal). Für US500 ist die
Zeile `^GSPC` die Referenz; Abweichungen in Grenzmonaten durch andere Kursquellen sind normal.
