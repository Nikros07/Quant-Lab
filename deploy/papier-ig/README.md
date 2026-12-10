# Papier-IG: Intraday Guide v5.2 in der Cloud

Papierhandel des **Intraday Guide v5.2 (Full und Lite)** ohne Laptop, ohne offenen Browser und ohne Claude-Limit.
Kein echtes Geld, kein Broker, keine Schlüssel, keine Orders (`test_paper_only_no_broker_or_order_code`).

## Was läuft
- GitHub Actions (`.github/workflows/papier-ig.yml`) alle 15 Minuten Mo–Fr 06–17 UTC plus Abschlusslauf 19:17 UTC.
- Jeder Lauf holt 5-min-Kerzen (Yahoo, kostenlos), hängt fertige Kerzen ans Archiv, rechnet **die ganze Historie neu** durch
  und schreibt Status und Konten. Ein ausgefallener oder verspäteter Lauf verpasst deshalb nie ein Signal; der nächste holt es nach.
- Signale und Einstieg wie im Pine-Code: Signal zum Kerzenschluss (15 min), Einstieg zur Eröffnung der nächsten Kerze.

## Bausteine
| Datei | Inhalt |
|---|---|
| `igpaper/engine.py` | Nachbau der Signal-Logik: London-Session 08:00–16:30, Opening Range 30 min, VWAP, Ausbruch und Rücksetzer, EMA(50) der letzten fertigen Stunde, Vortagesschluss, ATR(14) auf 15 min, Stop 1,5 ATR, Ziel 2 R, Zeitstopp 240 min, Glattstellen, max. 3 Signale und 2 Verlust-Trades je Tag. Nicht nachgebaut (Standard aus): News-Sperre, Noise-Band, Trail, ADX, Bias-Sperre. |
| `igpaper/ledger.py` | Papierkonto mit FTMO-2-Step-Regeln (siehe Kopf der Datei und `ig-demo/FTMO-REGELN.md`): Tageslimit 500 auf Equity, Boden 9 000, Ziel 11 000 mit 4 Handelstagen, Ampel, eigener Tagesstopp 2 %, Hebel, 5 USD je Lot, Spread. |
| `igpaper/data.py` | Yahoo-Abruf und eingefrorenes Kerzen-Archiv. |
| `config.json` | Startzeit, FTMO-Zahlen, Symbole (Gold `GC=F`, EURUSD), Konten `Cloud-Full` und `Cloud-Lite`. |

Full und Lite unterscheiden sich nur in zwei Punkten, wie im Pine-Code: Full zählt den Tages-Trade beim Einstieg (Lite beim Signal)
und begrenzt das Risiko je Trade durch das Tagesbudget (Tageslimit, eigener Stopp, Drawdown-Abstand).

## Ausgabe (Zweig `papier-ig-log`, Ordner `deploy/papier-ig/log/`)
`STATUS.md` (eine Seite zum Lesen), `trades.csv` (jeder Trade und jedes übersprungene Signal mit Grund), `signals.csv`
(alle Signale seit 01.12. samt Schatten-R), `stand.csv` (Tageszeilen im Format von `FTMO_STAND.csv`), `state.json`, `bars/`.

## Wichtige Grenzen (ehrlich)
- **Datenquelle:** TradingView zeigt OANDA-Spot, Yahoo liefert für Gold nur den Futures-Kurs `GC=F` (ca. 25–27 Punkte höher, schwankt
  um ±1,5). Ausbruch und Rücksetzer hängen an Schwellen (Opening-Range-Hoch) und können dadurch um eine Kerze oder ganz abweichen.
  Forex hat bei Yahoo kein Volumen, der VWAP wird dann zeitgewichtet. Abgleich mit dem TradingView-Journal: ATR (7,14 gegen 7,07),
  Ampel GELB/LONG/Größe 0,03 am 03.12. 09:30 UTC stimmen; das Signal vom 02.12. kam in der Cloud-Rechnung früher (Rücksetzer 09:30
  statt Ausbruch 10:30 UTC), weil das OR-Hoch im Futures-Kurs 1–2 Punkte anders liegt. Die Cloud-Konten sind daher eine **eigene,
  vergleichbare Papier-Rechnung**, kein Spiegel der TradingView-Konten.
- Das Cloud-Konto folgt **mechanisch jedem Signal** (kein Ermessen wie FOLGEN/ANGEPASST/ÜBERSPRUNGEN im TradingView-Test).
- Gold-Kontraktwechsel bei Yahoo (`GC=F`) kann einen Kurssprung ins Archiv bringen; dann Archiv-Zeile prüfen.
- Papierhandel zeigt keine Ausführungsprobleme; Spread nur pauschal. Ergebnisse sind eher zu gut. Kein Edge belegt (siehe Anleitung, Backtest ohne Vorteil).

## Lokal
```
pip install -r requirements.txt
python -m pytest -q tests
python -m igpaper --dir log            # holt Yahoo-Kerzen, rechnet, schreibt nach log/
python -m igpaper --offline --dir log  # nur aus dem Archiv
```

## Neustart eines Kontos
Konto verletzt (NICHT_BESTANDEN) oder bestanden: `start` in `config.json` auf das neue Datum setzen (alte Zeilen bleiben im Log-Zweig),
nur nach Evelins Ja.

## Erstlauf
Der Erstlauf wurde am 03.12.2026 per Push auf den Entwicklungszweig getestet (grün, `papier-ig-log` entstand mit STATUS.md).
Ein Push auf `claude/project-thread-gzwvwv` schreibt ebenfalls den Log-Zweig; auf main laufen Zeitplan und Handstart.
