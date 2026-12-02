# Vorab-Festlegung H-AA1–H-AA7: „Anti-Algorithmus“-Batterie

Festgelegt am 2026-11-30 (ca. 21:30 UTC), **bevor** eine der Regeln unten auf Kursdaten gerechnet wurde. Bis zu diesem Zeitpunkt wurden nur Kursdaten in den Cache geladen und auf Lücken geprüft (Anzahl Zeilen, fehlende Eröffnungen, High/Low-Plausibilität), keine Rendite einer Regel angesehen. Ergebnisse werden unverändert berichtet, auch wenn alle scheitern. Keine Nachjustierung auf denselben Daten.

Auftrag (Nick/Evelin, 2026-11-30): „ganz neue Sachen, Anti-Algorithmus, gegen die normalen Denkweisen, out of the box“. Lesart: Regeln, die gegen **vorhersehbares, mechanisches Verhalten** anderer Marktteilnehmer handeln (Pensionsfonds, Optionshändler, Trendfolger, Stop-Orders, Volatilitäts-Ziel-Fonds) oder gegen eine verbreitete Denkweise (Aktien verdienen nachts, nicht tagsüber; Mondphasen als reiner Kalender-Exot). Nicht enthalten, weil schon verworfen oder in einem anderen Thread: Turn-of-Month, Halloween, IBS/RSI2, VIX-gated Reversal, SVXY, Put-Write (Prüfstand 2026-11), H22–H26 (anderer Thread).

## Gemeinsames Prüfprotokoll (gilt für alle AA)

- **Daten:** Yahoo (`qlab.data.load_ticker`, angepasst), Ken French RF. **Holdout ab 2023-01-01 bleibt zu:** Jedes Skript schneidet bei 2022-12-30 ab und bricht mit Fehler ab, wenn ein Datum ab 2023-01-01 in die Auswertung gelangt. `results/holdout_log.json` wird nicht angefasst.
- **Ausführung:** Signal aus Daten bis zum Schluss von Tag t, Handel zur Eröffnung t+1 (`exec_mode="open"`), außer wo genannt (Indizes ohne verlässliche Eröffnung: `close_next`). H-AA6 handelt per Definition zu Schluss- und Eröffnungsauktion; das Signal ist dort reiner Kalender (immer), es gibt keinen Blick in die Zukunft.
- **Kosten:** 10 bp je Seite (Projektstandard), Leerverkauf 0,5 % p. a. Leihgebühr, Cash = US-RF. Ausnahme H-AA6 (zwei Trades je Tag): Kriterium bei **2 bp je Seite** (Auktionen MOC/MOO bzw. ES-Future, halber Tick ≈ 0,5 bp), berichtet zusätzlich 1, 5, 10 bp.
- **Steuer:** deutsche Abgeltungssteuer über `qlab.engine.TaxModel` (26,375 %, Teilfreistellung nach Projektregel, Verlustvortrag). H-AA6: Futures-Logik, keine Teilfreistellung, Jahressaldo mit Verlustvortrag.
- **Pflicht-Konkurrenten:** (1) Buy&Hold desselben Markts bzw. 1/N derselben Märkte, (2) Zufalls-Timing: bei Ein-Markt-Regeln `qlab.controls.random_exposure_matched` (gleiche Marktzeit, gleiche Wechselzahl), bei Mehr-Markt-Ereignisregeln zufällige Ereignistage je Markt mit gleicher Ereigniszahl und gleicher Halteregel; je **200 Seeds** (Seeds 1..200), (3) beta-gematchter Mix aus Benchmark und RF mit Alpha-t nach Newey-West (`qlab.stats.alpha_tstat`).
- **Mehrfachtest:** Deflated Sharpe mit Versuchszahl = 144 (Projektstand laut README) + 5 (H22–H26 des parallelen Threads) + alle AA-Varianten dieser Batterie (unten 15) = **164**; Varianz der Tages-Sharpes aus `results/trials_ledger.csv` inklusive der AA-Varianten. Alle AA-Varianten werden im Versuchs-Register unter Hypothese `H-AA1` … `H-AA7` eingetragen, auch die gescheiterten. Zusätzlich PBO (CSCV, 16 Scheiben) über alle AA-Varianten, nur beschreibend.

### Erfolgskriterium (für die jeweils erste, „Haupt“-Variante; alle fünf müssen erfüllt sein)
- **K1** Alpha gegen die Benchmark nach Kosten, Newey-West-t ≥ 2,0.
- **K2** p_random ≤ 0,05 (höchstens 5 % der Zufalls-Timings haben mindestens denselben Sharpe).
- **K3** Alpha > 0 in mindestens 2 von 3 gleich langen Teilzeiträumen (ersetzt Walk-forward: keine Regel hat angepasste Parameter).
- **K4** Deflated Sharpe ≥ 0,95 (Versuchszahl 164, siehe oben).
- **K5** Nach Steuer: Long/Cash-Überlagerungen Sharpe nach Steuer > Sharpe nach Steuer von Buy&Hold desselben Markts; Ereignis- und Long/Short-Regeln Nach-Steuer-Rendite über Cash > 0.

Urteil: alle fünf = **bestanden** (Kandidat für einen Holdout-Test, der nur mit Nicks Freigabe geöffnet wird). K1 und K2 erfüllt, aber nicht alle = **Hinweis, nicht belegt**. Sonst **widerlegt**. Nebenvarianten werden mit denselben Kennzahlen berichtet; eine Nebenvariante, die besser ist als die Hauptvariante, wird **nicht** nachträglich zur Hauptvariante (sie wäre höchstens eine neue Hypothese für neue Daten).

## H-AA1 — Front-Running des Monatsend-Rebalancings von Pensions- und Mischfonds
- **Mechanismus:** Pensionsfonds, Mischfonds und Zielfonds (Billionen USD) stellen zum Monatsende feste Aktien/Anleihen-Quoten wieder her. Liefen Aktien im Monat besser als Anleihen, müssen sie in den letzten Tagen Aktien verkaufen, sonst kaufen. Harvey, Mazzoleni & Melone (2025, NBER w33554, „The Unintended Consequences of Rebalancing“) messen danach vorhersagbare Monatsend-Renditen.
- **Signal:** Am Schluss des Tages s, nach dem laut NYSE-Kalender noch genau 5 Handelstage im Monat folgen: G = Monatsrendite SPY − Monatsrendite VUSTX (jeweils vom letzten Schluss des Vormonats bis Schluss s).
- **H-AA1-LS (Haupt):** Von Eröffnung s+1 bis Eröffnung des ersten Handelstags des Folgemonats: SPY-Gewicht −1, wenn G > 0, +1, wenn G ≤ 0; sonst Cash. Benchmark für Alpha: SPY.
- **H-AA1-LC (Neben):** SPY immer long, nur in diesem Fenster Cash, wenn G > 0.
- **Daten:** SPY (ab 1993-01), VUSTX (Fondsschlusskurse, nur Signal). Fenster 1993-03 bis 2022-12.
- **Erwartung (ehrlich):** Wirkung pro Fenster wenige Basispunkte; Turn-of-Month-Drift arbeitet gegen die Short-Seite. Chance K1–K5: ca. 10 %.

## H-AA2 — Woche nach dem monatlichen Optionsverfall (Gamma-Entpinnung)
- **Mechanismus:** Bis zum Verfall (dritter Freitag) halten die Absicherungen der Optionshändler den Index ruhig („Pinning“, Ni/Pearson/Poteshman 2005; Stoll/Whaley 1987); danach fallen Absicherungen und Vanna/Charm-Flüsse weg, die Woche danach gilt unter Händlern als schwach und unruhig.
- **Verfallstag:** dritter Freitag des Monats, ist er NYSE-Feiertag, der Handelstag davor (NYSE-Kalender aus `qlab.calendar`).
- **H-AA2-M (Haupt):** SPY long, außer in den 5 Handelstagen nach jedem monatlichen Verfall: Ausstieg zur Eröffnung des ersten Handelstags nach dem Verfall, Wiedereinstieg zur Eröffnung des 6. Handelstags danach. Benchmark SPY.
- **H-AA2-Q (Neben):** wie H-AA2-M, aber nur nach den Quartalsverfällen (März, Juni, September, Dezember).
- **Daten:** SPY 1993-02 bis 2022-12. **Erwartung:** Chance ca. 5 %.

## H-AA3 — CTA-Crowding-Umkehr (gegen Trendfolger, also auch gegen die eigene MA12-Logik)
- **Mechanismus:** Trendfolge-Fonds (CTAs) richten ihre Position nach gemischten Trendsignalen. Springt das gemischte Signal nach unten, verkaufen viele gleichzeitig; der erzwungene, nicht informationsgetriebene Verkauf sollte sich danach teilweise umkehren (Preisdruck und Liquiditätsprämie).
- **CTA-Proxy je Markt:** P_t = Mittel von sign(R_21), sign(R_63), sign(R_126), sign(R_252) (Schlusskurs-Renditen über 21/63/126/252 Handelstage), Werte in {−1, −0,5, 0, 0,5, 1}. Verkaufs-Auslöser: P_t − P_{t−1} ≤ −0,5. Kauf-Auslöser: P_t − P_{t−1} ≥ +0,5.
- **H-AA3-L (Haupt):** Nach Verkaufs-Auslöser 10 Handelstage long in diesem Markt (neuer Auslöser verlängert), Gewicht je aktivem Markt 1/17, Rest Cash.
- **H-AA3-LS (Neben):** zusätzlich nach Kauf-Auslöser 10 Tage short (gleiches Gewicht; der jüngere Auslöser gilt).
- **Märkte:** die 17 Märkte des Korbs (H6: ohne CL=F). Ausführung `close_next` (alte Indexeröffnungen unzuverlässig). Fenster 1991-02 bis 2022-12 (Signale ab 253 Kurstagen je Markt). Benchmark: 1/N-Buy&Hold derselben Märkte. Zufalls-Kontrolle: Ereignistage je Markt zufällig, gleiche Zahl.
- **Erwartung:** Trendprämie arbeitet dagegen. Chance ca. 10 %.

## H-AA4 — Stop-Hunt-Fade: falscher Bruch des 20-Tage-Tiefs
- **Mechanismus:** Stop-Orders und Ausbruchs-Algorithmen sammeln sich knapp unter offensichtlichen Marken (Osler 2003/2005: Stop-Cluster und Preiskaskaden). Wird das 20-Tage-Tief im Tagesverlauf unterschritten, schließt der Kurs aber wieder darüber, ist der Ausbruch gescheitert; gefangene Verkäufer decken ein („Turtle Soup“, Raschke/Connors).
- **Ereignis am Schluss t:** Low_t < L20 und Close_t > L20, mit L20 = Minimum der Lows t−20 … t−1, und High_t > Low_t (kein Leertag).
- **H-AA4-L (Haupt):** Kauf zur Eröffnung t+1, 5 Handelstage halten (neues Ereignis verlängert), Gewicht 1/25 je aktivem ETF.
- **H-AA4-LS (Neben):** zusätzlich Spiegelbild (Hoch über 20-Tage-Hoch, Schluss darunter) 5 Tage short.
- **Märkte (25 ETFs, vorab festgelegt):** SPY, QQQ, DIA, IWM, MDY, EFA, EEM, EWJ, EWG, EWU, EWA, EWC, EWH, TLT, IEF, GLD, XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY. Fenster ab Datenbeginn je ETF bis 2022-12. Benchmark 1/N-Buy&Hold. Zufalls-Kontrolle wie H-AA3.
- **Abgrenzung:** H-ID3 testete Session-Sweeps intraday im MT5 (verworfen); H-AA4 ist Tagesbasis über 25 Märkte.
- **Erwartung:** kurzfristige Umkehr nach Tiefs ist bei Aktien-ETFs bekannt, aber nach 10 bp je Seite und 5 Tagen Halten klein. Chance ca. 15 %.

## H-AA5 — Front-Running der Volatilitäts-Ziel-Fonds
- **Mechanismus:** Vol-Control-Fonds und Risk-Control-Indizes (S&P 500 Daily Risk Control: Exposure aus der Volatilität mit 2 Tagen Verzögerung) passen das Aktiengewicht mechanisch an: E = min(Hebel, Ziel/σ). Die Änderung ist einen Tag im Voraus bekannt. Steigt σ (großer Tag), müssen sie verkaufen; fällt ein Schocktag aus dem Fenster, müssen sie kaufen.
- **Proxy:** σ_t = Standardabweichung der letzten 21 täglichen Log-Renditen von SPY × √252; E_t = min(1,5; 0,10/σ_t); erwarteter Fluss F_t = E_t − E_{t−1}.
- **H-AA5-LS (Haupt):** Ist |F_t| ≥ 0,10, Position sign(F_t) in SPY für 2 Handelstage (Eröffnung t+1 bis Eröffnung t+3; jüngeres Ereignis gilt), sonst Cash. Benchmark SPY.
- **H-AA5-LC (Neben):** SPY long, aber 2 Tage Cash nach F_t ≤ −0,10.
- **Daten:** SPY 1993-02 bis 2022-12. **Erwartung:** Chance ca. 10 %; große Tage kehren oft um, das arbeitet gegen die Verkaufsseite.

## H-AA6 — Nacht-Halter (Aktien verdienen nachts)
- **Mechanismus:** Cliff/Cooper/Gulen (2008), Kelly/Clark (2011), Lou/Polk/Skouras (2019): Die US-Aktienprämie fällt fast ganz über Nacht an, tagsüber ist sie nahe null. Erklärungen: Risiko nicht handelbarer Stunden, Kundenflüsse zur Eröffnung, Händlerbestände.
- **H-AA6-N (Haupt):** täglich SPY zur Schlussauktion kaufen, zur Eröffnungsauktion verkaufen. Tagesrendite = Open_t/Close_{t−1} − 1 − 2·c, kein Zins (konservativ). Benchmark SPY.
- **H-AA6-D (Neben, Gegenprobe):** umgekehrt, Eröffnung bis Schluss.
- **H-AA6-M (Neben):** H-AA6-N gleichgewichtet über SPY, QQQ, DIA, IWM (je ab Datenbeginn).
- **Datenprüfung vorab:** Jahre, in denen bei SPY mehr als 5 % der Tage Open == Vortagesschluss exakt gilt (veraltete Eröffnung), werden aus allen H-AA6-Varianten ausgeschlossen. Diese Regel steht fest, bevor die Renditen angesehen werden.
- **Kontrolle:** Zufalls-Timing hier = 200 Zufallsfolgen gleicher Länge, die je Tag zufällig Nacht- oder Tagesrendite halten (gleiche Kosten); Alpha-t gegen SPY.
- **Erwartung:** Nachtrendite ist in den Daten sehr wahrscheinlich positiv; offen ist, ob sie Kosten (2 bp × 2 × 252 ≈ 10 % p. a.) und Steuer übersteht. Chance ca. 15 %.

## H-AA7 — Mondphasen (Kuriosum, rein kalendarisch)
- **Mechanismus (behauptet):** Yuan, Zheng & Zhu (2006, „Are investors moonstruck?“): In 48 Ländern 1973–2001 waren Renditen um Neumond höher als um Vollmond (3–5 % p. a.), Erklärung Stimmung. Unser Fenster 2002–2022 ist für diese Studie außerhalb der Stichprobe.
- **Signal:** Neumond-Zeitpunkte nach Meeus (Astronomical Algorithms, Kap. 49), getestet gegen bekannte Neumonde. Fenster „Neumond“ = Handelstage, deren Datum höchstens 7 Kalendertage von einem Neumond entfernt ist (Kalender ist vorab bekannt, kein Blick in die Zukunft).
- **H-AA7-S (Haupt):** SPY long im Neumond-Fenster, sonst Cash. Benchmark SPY.
- **H-AA7-M (Neben):** dasselbe auf den 17 Korb-Märkten, gleichgewichtet, `close_next`.
- **Daten:** SPY 1993-02 bis 2022-12. **Erwartung:** Chance unter 5 %; dient auch als Negativ-Kontrolle des Prüfstands (ein Treffer hier wäre ein Warnsignal für Zufall).

## Varianten-Zählung
H-AA1: 2, H-AA2: 2, H-AA3: 2, H-AA4: 2, H-AA5: 2, H-AA6: 3, H-AA7: 2 = **15** neue Versuche. Kostensensitivitäten (H-AA6) und Teilzeiträume zählen nicht als eigene Versuche.

## Ablage
`qlab/antialgo.py` (Signale, getestet), `scripts/check_aa_battery.py`, `tests/test_antialgo.py`, `results/AA_battery.csv`, `results/SUMMARY_aa_anti_algo.md`, Eintrag H-AA1–H-AA7 in `docs/HYPOTHESEN.md`, Versuchs-Register.

## Nachtrag 2026-11-30 (vor jeder Rechnung)
IDs von `AA…` auf `H-AA…` umbenannt (Bitte der Projektkoordination, damit parallele Threads nicht kollidieren). Regeln, Kriterien und Varianten sind unverändert; die Fassung vor der Umbenennung liegt in Commit 2b21e8e.

## H-AA8 — Nachgereicht 2026-11-30 (ca. 22:15 UTC), NACH dem Lauf H-AA1–H-AA7, VOR jeder Rechnung auf den Testdaten unten
- **Herkunft (ehrlich):** Im Lauf von H-AA1 (1993–2022) war die Long/Short-Regel widerlegt (Alpha-t 0,78), eine nicht registrierte Zusatzauswertung zeigte aber: Die SPY-Rendite der letzten 5 Handelstage war nach Monaten mit G ≤ 0 (Aktien schwächer als Anleihen) im Mittel +0,91 % je Fenster, nach G > 0 nur −0,00 % (Welch t = 3,1; in allen drei Jahrzehnten Spread +0,8 bis +1,0 Pp). Die Short-Seite verdient also nichts, die Kauf-Seite viel. Die daraus abgeleitete Long-only-Regel ist **auf 1993–2022 nachträglich gewählt und dort nicht belegbar**. Sie wird nur auf Daten geprüft, die H-AA1 nicht benutzt hat.
- **Regel H-AA8:** Signal wie H-AA1 (G = Monatsrendite Aktie − Monatsrendite VUSTX bis zum Tag s mit noch 5 NYSE-Handelstagen). Ist G ≤ 0: Aktie long bis zum ersten Handelstag des Folgemonats; sonst Cash. Kosten 10 bp je Seite, Cash = RF.
- **Test A (entscheidend, frische Daten vor 1993):** 1986-06 bis 1993-02 (81 Monate). Aktie = VFINX (Vanguard 500 Index, nur Fonds-Schlusskurse), daher Ausführung `close_next` (Kauf zum Schluss s+1, Verkauf zum Schluss des ersten Handelstags des Folgemonats). Diese Jahre hat kein AA-Lauf berührt.
  - A1: Mittel der Fensterrendite in G≤0-Monaten minus Mittel in G>0-Monaten > 0, Welch einseitig p ≤ 0,10.
  - A2: Die Long-only-Regel (Engine, 10 bp je Seite) hat eine positive Überrendite über Cash (CAGR > CAGR RF) im Testfenster.
  - Beide erfüllt = **auf Vorperiode bestätigt** (dann Kandidat für den Holdout-Test 2023+, der nur mit Nicks Freigabe geöffnet wird). Sonst **widerlegt**.
- **Beschreibend (kein Beleg):** dieselbe Regel 1993–2022 mit SPY (`open`), mit Kennzahlen, Zufalls-Timing und Steuer.
- **Test B (vorbereitet, NICHT ausgeführt):** Holdout 2023-01 bis heute, nur nach Freigabe durch Nick.
- **Erwartung:** Teststärke gering (rund 28 Kauf-Fenster). Selbst wenn der Effekt echt ist, besteht A1 nur mit ca. 40–50 % Wahrscheinlichkeit.
- **Versuche:** H-AA8-PRE und H-AA8-IS, 2 weitere Einträge im Versuchs-Register (gesamt dann 166).

## H-AA8 Test B (Holdout ab 2023) — Vorab-Festlegung 2026-12-02, VOR dem Öffnen
- **Freigabe:** Evelin (Projektinhaberin) hat am 2026-12-02 auf meine Frage, ob der Holdout für H-AA8 einmal geöffnet werden darf, mit „yes mach“ geantwortet. Einmalige Öffnung, Eintrag in `results/holdout_log.json` durch das Skript vor der Rechnung.
- **Regel unverändert:** `aa1_targets(..., "lo")`, G = Monatsrendite SPY − Monatsrendite VUSTX bis zum Tag mit noch 5 Handelstagen im Monat; G ≤ 0 → SPY long bis zum ersten Handelstag des Folgemonats, sonst Cash. Ausführung `open` (Kauf zur Eröffnung s+1, Verkauf zur Eröffnung des ersten Handelstags des Folgemonats), 10 bp je Seite, Cash = RF. Handelstage aus den Datentagen (wie Test A). Zeitraum 2023-01-01 bis zum letzten vollständigen Fenster der Daten. Keine Parameter, keine Varianten, kein zweiter Lauf.
- **B1:** Fensterrendite (Open s+1 → Open erster Tag Folgemonat) nach G ≤ 0 minus nach G > 0, Welch einseitig p ≤ 0,10 und Spread > 0.
- **B2:** CAGR der Regel (Engine, Kosten, Cash = RF) > CAGR Cash im Holdout-Zeitraum, und Sharpe der Regel ≥ 0 nach Kosten.
- **Urteil:** B1 und B2 erfüllt = **im Holdout bestätigt** (weiter nichts ohne Nick: kein Echtgeld, höchstens Demo-Beobachtung); sonst **im Holdout widerlegt**. Mit n ≈ 45 Fenstern (davon rund 15–20 nach G ≤ 0) ist die Teststärke gering; ein Fehlschlag ist deshalb nur „nicht bestätigt“, kein Beweis des Gegenteils, und wird so berichtet. Beschreibend zusätzlich: Alpha-t gegen SPY (Newey-West), Spread je Fenster, Marktzeit, Buy&Hold.
- **Versuche:** 1 weiterer Eintrag im Versuchs-Register (`H-AA8-HOLDOUT`).
