# Orchestrate-Plan: Quant-Lab – Stand sichern, Prüfstand-Lücken schließen, H-ID4 aufsetzen

Stand: 2026-11-23 · Planer: Opus 5.5 · Status: läuft (freigegeben von Nick am 2026-11-23, inkl. lokaler Commits, kein Push)

Hauptordner: `C:\Users\spide\Desktop\Projekte\Quant-Lab`
Worktrees: `C:\Users\spide\Desktop\Projekte\_wt\ql-<ID>` auf Branch `orch/<ID>`. Der Planer legt sie an. Jeder Worker arbeitet nur in seinem eigenen Worktree.

## Ziel

Am Ende ist der ganze Stand versioniert. Drei bekannte Prüfstand-Schwächen sind behoben:
- Die Versuchszahl für Deflated Sharpe zählt das ganze Projekt, nicht nur den einen Aufruf.
- Der ungewollte Hebel 1,001 bei `close_next` ist weg.
- Kein Test enthält mehr eine Bedingung, die immer wahr ist.

Außerdem ist der H-ID4-Vorwärtstest mit einem Befehl wiederholbar, und README, ROADMAP und LOGBUCH zeigen den echten Stand.

## Gesamtabnahme

Läuft im Hauptordner, nach allen Merges.

1. `.venv\Scripts\python -m pytest tests -q -W error -p no:cacheprovider`: alles grün. Basis am 2026-11-23: 1162 passed, auch im strengen Modus.
2. `.venv\Scripts\python deploy\tradingview\tools\pine_send.py`, dann den Compiler-Check nach `deploy/tradingview/tools/README.md`: jede `.pine`-Datei hat 0 Fehler und 0 Warnungen. Basis: 0 Fehler überall, 17 Warnungen nur im Dashboard.
3. `git worktree list` zeigt nur den Hauptordner. `git status --short` ist leer.

## Festlegungen (gelten für alle Aufgaben)

- **Arbeitsort:** Dein Projektordner ist dein eigener Git-Worktree, der Pfad steht in deinem Auftrag. Alle Pfade in diesem Plan sind relativ zu diesem Worktree. Den Hauptordner öffnest du nur, um diese Plan-Datei zu lesen. Dort änderst du nichts.
- **Befehle:** Jeder Bash-Befehl beginnt mit `cd /c/Users/spide/Desktop/Projekte/_wt/ql-<ID> && …`, weil der Ordner zwischen zwei Befehlen nicht erhalten bleibt. Read, Edit und Write immer mit absoluten Pfaden im Worktree, zum Beispiel `C:\Users\spide\Desktop\Projekte\_wt\ql-A2\qlab\trials.py`.
- **Python:** Immer `C:\Users\spide\Desktop\Projekte\Quant-Lab\.venv\Scripts\python.exe`. Starte es mit dem Worktree als aktuellem Ordner, dann wird der Code des Worktrees getestet.
  - Tests: `<python> -m pytest <dateien> -q -W error -p no:cacheprovider`.
  - Keine Pakete installieren.
- **Echte Kurse:** `tests/test_calendar.py::test_calendar_matches_real_spy_dates` und `tests/test_xtsmom_us_switch_longcash_etf.py` laden echte Kurse. Im Worktree speichert `qlab.data` dafür kleine Dateien unter `data_cache/` (der Ordner ist ignoriert). Das ist erlaubt.
- **Projektregeln (CLAUDE.md):**
  - Der Code rechnet.
  - Keine neuen Strategie-Varianten und keine Parameter-Suche.
  - Nichts in `results/` ändern.
  - Kommentare und Texte deutsch, im Stil der Nachbardateien.
- **Nicht anfassen:** Diese Dateien gehören dem Planer:
  - `qlab/engine.py`, `qlab/data.py`, `qlab/stats.py`
  - `scripts/run_all.py`, `tests/test_engine.py`
  - `docs/HYPOTHESEN.md`, `deploy/**`, `results/**`
  - `.gitignore`, `CLAUDE.md` und diese Plan-Datei
- **Git:** Kein `git commit`, `push`, `checkout`, `switch` oder `stash`. Der Planer prüft und committet im Worktree.

## Übersicht

Jede Datei kommt nur in einer Zeile vor.

| ID | Wer | Aufwand | Größe | Welle | Dateien (nur diese) | Status |
|---|---|---|---|---|---|---|
| P0 | Planer | – | S | 0 | `deploy/mt5/IG_v6_EA.mq5` (neu), `deploy/tradingview/TrendFilter_MA12_Dashboard.pine`, Basis-Commit, Worktrees | geprüft |
| A1 | sonnet | low | M | 1 | `tests/test_calendar.py`, `tests/test_halloween_nov_apr_equity.py`, `tests/test_halloween_nov_apr_equity_etf.py` (neu), `tests/test_country_value_cape_faber_proxy.py`, `tests/test_h13_ratchet_stop.py` | läuft |
| A2 | haiku | medium | M | 1 | `qlab/trials.py` (neu), `tests/test_trials.py` (neu) | läuft |
| P1 | Planer | – | S | 1 (parallel) | `qlab/engine.py`, `tests/test_engine.py` | offen |
| P3 | Planer | – | M | 1 (parallel) | `deploy/mt5/IG_USDJPY_HID4.set` (neu), `deploy/mt5/hid4_forward.ps1` (neu), `deploy/mt5/wfo_picks.log`, `results/H-ID4_*` (neu), `docs/HYPOTHESEN.md` | offen |
| P2 | Planer | – | S | nach Merge A2 | `scripts/run_all.py`, `results/trials_ledger.csv` (neu) | offen |
| A3 | haiku | medium | M | 2 | `README.md`, `docs/ROADMAP.md`, `docs/LOGBUCH.md`, `docs/audits/UEBERSICHT.md` | offen |
| P4 | Planer | – | S | Ende | Merges, Gesamtabnahme, Worktrees entfernen | offen |

Status: offen → läuft → geprüft (oder: nachbessern, hochgestuft, blockiert).

## Aufgaben

### P0: Vorbereitung (Planer)

1. `IG_v6_EA.mq5` aus `C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\E2545764F63985F1684C30ACC04A8B31\MQL5\Experts\QuantLab\` nach `deploy\mt5\` kopieren.
2. Im Dashboard alle 17 Stellen `input.bool(true, "aktiv", inline = "mN")` ändern in `input.bool(true, "", inline = "mN")`. Danach den Compiler-Check laufen lassen, Ziel 0 Fehler und 0 Warnungen.
3. Basis-Commit auf `main`, nur lokal, kein Push. Dafür braucht es Nicks OK. Hinein gehören:
   - alle 30 offenen Dateien
   - `deploy/tradingview/tools/` und `.gitignore`
   - diese Plan-Datei, mit Status „läuft“
4. Worktrees für Welle 1 vom Basis-Commit anlegen: `git worktree add C:\Users\spide\Desktop\Projekte\_wt\ql-A1 -b orch/A1`, für A2 genauso.
   - Den Worktree für A3 legt der Planer erst in Welle 2 an, vom dann aktuellen `main`.
   - Danach `git worktree list` prüfen.

### A1: Immer-wahre Tests schärfen

- **Ziel:** Kein Test enthält mehr eine Bedingung, die immer wahr ist, und die Halloween-ETF-Strategie hat eine eigene Testdatei. Das ist Schwäche 7 in `docs/audits/UEBERSICHT.md`.
- **Schnittstelle:**
  - Du änderst nur Tests. Strategien und `qlab/` bleiben unverändert.
  - Die richtige Erwartung leitest du aus der dokumentierten Regel ab, also aus dem Docstring der Funktion oder dem Modulkopf. Schreib die Herleitung als Kommentar über das Assert.
  - Weicht der Code von seiner dokumentierten Regel ab: nicht den Test anpassen, sondern unter OFFEN melden.
- **Schritte:**
  1. `tests/test_calendar.py:38`: `or True` entfernen. Die erwartete Menge kommt aus der Regel von `week_end_flags` in `qlab/calendar.py`. Der Index enthält Karfreitag 2024-03-29 als Datentag.
  2. `tests/test_halloween_nov_apr_equity.py:73`: `len(w) == 2 * 13 or len(w) == 2 * 13 - 1 or len(w) > 20` durch die eine exakte Zeilenzahl ersetzen. Herleiten aus `_panel()` und der Regel der Strategie.
  3. `tests/test_country_value_cape_faber_proxy.py:304`: Die Oder-Bedingung durch die eine Spalte ersetzen, die nach den Testdaten 1.0 sein muss.
  4. `tests/test_h13_ratchet_stop.py:101`: Den Vorrang der Operatoren klarstellen. Gemeint ist vermutlich `assert i < 2 or bool(flags.iloc[i - 2])`. Prüf das am Kommentar und an der Regel daneben.
  5. Neue Datei `tests/test_halloween_nov_apr_equity_etf.py` für `strategies/halloween_nov_apr_equity_etf.py`.
     - Aufbau wie `tests/test_halloween_nov_apr_equity.py`: gleiche Testarten, angepasst an die Varianten und Parameter des ETF-Moduls.
     - Nur synthetische Panels, keine echten Kurse.
- **Beispiele:**
  - `assert x == a or True` wird zu `assert x == a`, mit dem korrekten `a`.
  - Randfall: Das echte Ergebnis weicht von der Doku ab. Dann den Test nicht ändern und melden.
- **Muster:** `tests/test_halloween_nov_apr_equity.py` (ganze Datei), `tests/test_stats.py:9-17`.
- **Nicht tun:**
  - Legitime Oder-Bedingungen bleiben stehen: `tests/test_ivp_risk_parity_unlevered.py:104`, `tests/test_xtsmom_us_switch_longcash.py:295`, `tests/test_xtsmom_us_switch_longcash_etf.py:207`, `tests/test_halloween_nov_apr_equity.py:265`.
  - `tests/test_engine.py` nicht anfassen.
  - Keine Werte einsetzen, die nur aus einem Probelauf stammen und keine Herleitung haben.
- **Fertig, wenn:** Diese beiden Prüfungen bestehen:
  - `<python> -m pytest tests/test_calendar.py tests/test_halloween_nov_apr_equity.py tests/test_halloween_nov_apr_equity_etf.py tests/test_country_value_cape_faber_proxy.py tests/test_h13_ratchet_stop.py -q -W error -p no:cacheprovider` ist grün.
  - `grep -n "or True" tests/*.py` findet nichts.

### A2: Versuchs-Register (Trials-Ledger)

- **Ziel:** Ein dauerhaftes Register zählt alle getesteten Varianten im ganzen Projekt. Damit zählt Deflated Sharpe nicht mehr nur die Läufe eines Aufrufs. Das ist Schwäche 1 in `docs/audits/UEBERSICHT.md`.
- **Schnittstelle** in `qlab/trials.py`:
  ```python
  LEDGER = Path(__file__).resolve().parent.parent / "results" / "trials_ledger.csv"
  COLUMNS = ["recorded_at", "hypothesis", "strategy", "variant", "sharpe", "n_obs", "source"]
  def record_trial(hypothesis: str, strategy: str, variant: str, sharpe: float, n_obs: int, source: str,
                   *, path: Path | None = None, now: str | None = None) -> bool: ...
  def load_trials(path: Path | None = None) -> pd.DataFrame: ...
  def n_trials(path: Path | None = None, hypothesis: str | None = None) -> int: ...
  def sharpe_variance(path: Path | None = None) -> float: ...
  ```
  - `record_trial`:
    - `path=None` bedeutet `LEDGER`.
    - Fehlt die Datei, legt die Funktion sie mit Kopfzeile an. Elternordner mit `mkdir(parents=True, exist_ok=True)`.
    - Gibt es schon eine Zeile mit gleichem (`hypothesis`, `strategy`, `variant`): nichts schreiben und `False` zurückgeben. Sonst eine Zeile anhängen und `True` zurückgeben.
    - `now=None` bedeutet die aktuelle UTC-Zeit im Format `YYYY-MM-DDTHH:MM:SSZ`.
    - Schreiben mit dem Modul `csv`: `open(p, "a", newline="", encoding="utf-8")`.
  - `ValueError`:
    - wenn `hypothesis`, `strategy` oder `variant` leer ist
    - wenn ein Textfeld, auch `source`, `,`, `"`, `\n` oder `\r` enthält
    - bei `n_obs < 1`
    - wenn `sharpe` nicht endlich ist (`math.isfinite`)
  - `load_trials`: DataFrame mit genau `COLUMNS`, `sharpe` als float, `n_obs` als int. Fehlt die Datei, kommt ein leerer DataFrame mit diesen Spalten zurück.
  - `n_trials`: Anzahl der Zeilen, mit `hypothesis` nur die Zeilen dieser Hypothese.
  - `sharpe_variance`: Stichprobenvarianz (ddof=1) von `sharpe`. Bei weniger als 2 Zeilen `float("nan")`.
- **Schritte:**
  1. `qlab/trials.py` anlegen, mit Modul-Docstring im Stil von `qlab/stats.py:1-6`: Zweck und Bezug auf Schwäche 1.
  2. `tests/test_trials.py` mit `tmp_path` anlegen, aufgebaut wie `tests/test_stats.py:9-17`. Jedes Beispiel unten ist ein Test.
- **Beispiele:**
  - Leere oder fehlende Datei: `n_trials(p) == 0`, und `math.isnan(sharpe_variance(p))`.
  - Drei Einträge mit sharpe 0.5, 1.0, 1.5: `n_trials(p) == 3` und `sharpe_variance(p) == pytest.approx(0.25)`.
  - Derselbe Eintrag zweimal: Der zweite Aufruf gibt `False` zurück, `n_trials` bleibt gleich.
  - `n_trials(p, hypothesis="H5")` zählt nur H5.
  - Fehlerfälle mit `ValueError`: `record_trial("", "s", "v", 1.0, 10, "x", path=p)`, `sharpe=float("nan")`, `n_obs=0` und `variant="a,b"`.
  - `now="2026-11-23T10:00:00Z"` steht genau so in der Datei.
- **Muster:** `qlab/stats.py:1-6` und `:38-50`, `tests/test_stats.py:9-17`.
- **Nicht tun:**
  - `results/trials_ledger.csv` nicht anlegen. Tests nur mit `tmp_path`.
  - `scripts/run_all.py` und `qlab/stats.py` nicht ändern.
  - Keine Deflated Sharpe berechnen.
- **Fertig, wenn:** `<python> -m pytest tests/test_trials.py -q -W error -p no:cacheprovider` ist grün.

### P1: Engine ohne ungewollten Hebel (Planer)

- Schwäche 5: Nach einem vollen Kauf mit `close_next` liegt das Gewicht bei 1,001.
- In `qlab/engine.py` ändern: Kosten heben das Gewicht nicht mehr über das Ziel.
- `tests/test_engine.py:63` exakt machen, ohne `or`. Dazu einen Test „Gewicht ≤ Ziel bei `close_next`“ ergänzen.
- Regression: Die Standardausführung `open` muss vorher und nachher zahlengleich sein.
  - Messung: volle Testsuite plus Kopfzahl `base1x` aus `scripts/check_p2_btc.py`.
  - Die Änderung bei `close_next` beziffern und als Fakt für A3 notieren.

### P3: H-ID4 aufsetzen (Planer, MT5)

Wegen Regel 3 gilt diese Reihenfolge: erst festlegen, dann Vorwärtsdaten ansehen.

1. `docs/HYPOTHESEN.md`, Abschnitt H-ID4, ergänzen, bevor irgendein Vorwärtslauf startet:
   - Verworfen, wenn am 2027-05-01 R/Trade < 0,10 oder t < 2.
   - Monatliche Zwischenstände sind nur beschreibend. Die Eingaben bleiben fest.
   - Das Münzwurf-Perzentil aus 100 Startwerten wird berichtet.
   - Vermerk: „nachgetragen 2026-11-23, vor jeder Ansicht von Vorwärtsdaten“.
2. Neu-Optimierung USDJPY auf dem In-Sample-Fenster 2025-11-01 bis 2026-11-01. Raster mit 288 Kombinationen wie bei H-ID2c, über `make_ini.py` im Modus wfo und `wfo_pick.py`.
   - Der Pick kommt nach `deploy/mt5/IG_USDJPY_HID4.set` und als Zeile in `wfo_picks.log`.
3. `deploy/mt5/hid4_forward.ps1`: Ein Befehl startet den Tester für 2026-11-02 bis heute mit dieser `.set`.
   - Modell: 1-Minuten-OHLC, Delay wie bei H-ID2c.
   - Auswertung mit `eval_trades.py`: N, R/Trade, t.
   - Ausgabe nach `results/H-ID4_forward_<JJJJ-MM-TT>.txt`.
4. Der erste Lauf ist nur beschreibend. Die Zahlen kommen als Fakt in A3.
5. Den Demo-Start auf dem MetaQuotes-Konto übernimmt nur Nick. Die Kurzanleitung kommt als Fakt in A3.

### P2: Versuchszahl im Gesamtlauf (Planer, nach Merge A2)

- In `scripts/run_all.py` ab Zeile 147: Jede Variante per `record_trial` eintragen.
- Deflated Sharpe mit `n_trials = max(len(runs), n_trials())` rechnen. Die Varianz kommt aus dem Register, sobald es mindestens 2 Einträge hat.
- Einmaliger Nachtrag der 107 Läufe aus dem letzten `audited_all` nach `results/trials_ledger.csv`.
- Deflated Sharpe des Trendfilters vorher und nachher als Fakt für A3 notieren.

### A3: Doku auf Stand (Welle 2)

- **Ziel:** README, ROADMAP, LOGBUCH und die Audit-Übersicht zeigen den Stand vom 2026-11-23.
- **Schritte:**
  1. `README.md`: alle Ersetzungen aus FAKTEN-README wörtlich übernehmen und den neuen Abschnitt einfügen.
  2. `docs/ROADMAP.md`: direkt nach Zeile 4 den Block FAKTEN-ROADMAP wörtlich einfügen. Die Häkchen bleiben unverändert.
  3. `docs/LOGBUCH.md`:
     - Den Eintrag, dessen Überschrift mit `## 2026-11-10 — H-ID3` beginnt (ab Zeile 195 bis vor die nächste `## `-Überschrift oder zum Dateiende), unverändert direkt vor die Zeile `## 2026-11-09/10 — H-ID2` verschieben.
     - Danach den Block FAKTEN-LOGBUCH als neuen Eintrag direkt nach Zeile 3 einfügen, über `## 2026-11-17`.
  4. `docs/audits/UEBERSICHT.md`: an die Punkte 1, 5 und 7 der Liste „Schwächen des Prüfstands“ je den Vermerk aus FAKTEN-AUDIT anhängen.
- **FAKTEN-README** (`<…>` trägt der Planer vor Welle 2 ein):
  - Zeile 44: `| `tests/` | über 1 000 Tests |` wird zu `| `tests/` | <N> Tests (pytest, Stand 2026-11-23) |`.
  - Zeile 67: Der ganze Satz wird zu: `- Alle Pine-Dateien in `deploy/tradingview/` sind mit dem TradingView-Compiler geprüft: 0 Fehler (2026-11-23, Werkzeug `deploy/tradingview/tools/`). Auf dem Chart bestätigt sind nur TrendFilter v1.1 (2026-10-20) und Intraday Guide v5 Lite. Der MT5-EA lief nur im Strategietester und im Demokonto.`
  - Neuer Abschnitt `## Intraday (TradingView + MT5)` vor dem letzten Abschnitt der Datei:
    - Indikator `deploy/tradingview/Intraday_Guide_v5_Full.pine` und `_Lite.pine` (v5.1): Filter- und Risiko-Hilfe für Prop-Konten. Anleitung: `deploy/tradingview/Intraday_Guide_ANLEITUNG.md`.
    - EAs: `deploy/mt5/IG_v5_Full_EA.mq5`, `deploy/mt5/IG_v6_EA.mq5`, Prop-Simulation `deploy/mt5/IG_PropMC.mq5`.
    - Ergebnis: H-ID1 bis H-ID3 verworfen. Über 2015–2026 auf 7 Märkten etwa −0,07 R je Trade nach Kosten. Die Signale haben keinen belegten Vorteil.
    - Offen: H-ID4, USDJPY-Vorwärtstest 2026-11-02 bis 2027-05-01. Auswertung mit `deploy/mt5/hid4_forward.ps1`. Erster Stand: <P3-Fakt>.
    - Demo-Start, nur Nick: <P3-Kurzanleitung>.
- **FAKTEN-ROADMAP** (wörtlich einfügen):
  ```
  ## Stand 2026-11-23
  Die Häkchen unten wurden nicht gepflegt; maßgeblich ist dieser Block.
  - Phase 0 – erledigt: eigener Prüfstand `qlab/` (Daten-Cache, Engine, Kennzahlen) mit Tests; Eye-of-Horus nicht übernommen.
  - Phase 1 – erledigt: Kosten und Steuer, Pflicht-Konkurrenten, Deflated Sharpe, PBO, Bootstrap, Holdout ab 2023, Kausalitätstest. Offene Schwächen: `docs/audits/UEBERSICHT.md`.
  - Phase 2 – Ergebnis (statt ETF-v4): Trendfilter MA12 über 17 Märkte (`base1x`) 8,07 % p. a., MaxDD −16,0 %, gegen Buy&Hold 9,07 % / −46,9 % (1991–2022, P2). Realistisch erwarteter MaxDD −20 bis −30 % (H16). Verlustvorteil robust (H14, H15, H17), Rendite etwa 1 Prozentpunkt unter Buy&Hold.
  - Phase 3/4 – getestet: H1–H21 und P1–P4 (Tagesstrategien), H-ID1–H-ID3 (Intraday, MT5). Kein belegter Vorteil nach Kosten. Offen: H-ID4 (USDJPY-Vorwärtstest bis 2027-05-01).
  - Phase 5 – teilweise: Prüfblock P1 (Placebo, Bootstrap, Timing-Luck, Marktauswahl), Prop-Monte-Carlo `deploy/mt5/IG_PropMC.mq5`. Holdout-Test von `ens3` nur mit Nicks Freigabe.
  - Phase 6 – nicht gestartet: Alpaca-Bot geparkt (2026-10-20, Nick nutzt MT5 und TradingView). EA `deploy/mt5/TrendFilter_MA12_v3.mq5` (v3.10) und die Pine-Skripte liegen bereit. Einen Demo-Lauf startet nur Nick.
  - Phase 7 – offen.
  - Entscheidungen: (1) Startkapital offen. (2) Märkte: MT5 (CFD) und TradingView, Prediction Markets nicht verfolgt. (3) Name und Repo: Quant-Lab, privates Repo `Nikros07/Quant-Lab` (2026-10-26). (4) Risiko: Nick nannte max. etwa 20 % Verlust (2026-10-23). (5) Zeit pro Woche offen.
  ```
- **FAKTEN-LOGBUCH:** `<trägt der Planer vor Welle 2 ein: Basis-Commit, Worktrees, P0, P1, P2, P3, A1, A2 mit Zahlen>`
- **FAKTEN-AUDIT:** `<trägt der Planer vor Welle 2 ein, je ein Vermerk „(behoben 2026-11-23: …)“ für Punkt 1, 5 und 7>`
- **Nicht tun:** Nur die genannten Stellen ändern, keine Zahlen erfinden, keine Häkchen setzen.
- **Fertig, wenn:**
  - `git diff --stat` zeigt nur diese 4 Dateien.
  - `grep -n "Stand 2026-11-23" docs/ROADMAP.md` findet eine Zeile.
  - Bei `grep -n "^## 2026-11-10 — H-ID3\|^## 2026-11-09/10" docs/LOGBUCH.md` steht H-ID3 vor H-ID2.

### P4: Integration und Abnahme (Planer)

- Pro Welle: In jedem Worktree prüfen:
  - Dateigrenzen: `git -C <wt> status --short`
  - den Befehl unter „Fertig, wenn“
- Danach im Worktree committen und in `main` übernehmen: `git merge --no-ff orch/<ID>`. Alles nur lokal.
- Am Ende:
  - Gesamtabnahme laufen lassen.
  - `git worktree remove <wt>` und `git branch -d orch/<ID>`, nur nach erfolgreichem Merge.
  - Pushen nur, wenn Nick es ausdrücklich sagt.

## Optionen für Nick (nicht im Plan, nur auf Zuruf)

- O1 Abbruchkriterien im Harness: Zufalls-Einstiege, 1/N, beta-gematchter Mix, Alpha-t (Schwäche 2). Planer, Größe M.
- O2 Demo-Paket Trendfilter für Phase 6: `.set` und Checkliste für einen MT5-Demo-Lauf von EA v3.10.
- O3 Auswertung deiner echten Prop-Trades aus einem CSV-Export: Trefferquote mit Unsicherheit, Münzwurf-Vergleich, Prop-Regeln.
- O4 Holdout-Test `ens3`: nur mit ausdrücklicher Freigabe.
- O5 Push nach GitHub.

## Schätzung

2 Haiku, 1 Sonnet, 5 Planer-Aufgaben. Kostenanteil etwa 0,80, also rund 20 % Ersparnis. Das ist eine Faustformel, keine Messung.

Die Ersparnis liegt unter der 25-%-Schwelle, weil die Rechenkerne laut Tabu-Liste beim Planer bleiben: Engine, Versuchszahl und H-ID4. Der größere Hebel ist die Ausführung in einer neuen, kurzen Sitzung.

## Protokoll

- 2026-11-23 Planung: Steckbrief per Haiku. Tests 1162 passed, normal und mit `-W error`. Pine-Check aller 7 TrendFilter-Dateien: 0 Fehler, Dashboard 17 Warnungen. Werkzeug `deploy/tradingview/tools/` angelegt, `.gitignore` um `tools/_send/` ergänzt, `launch.json`-Eintrag `pine-send` zeigt auf `tools/_send`.
