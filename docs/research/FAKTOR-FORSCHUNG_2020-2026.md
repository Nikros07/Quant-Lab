# Faktor-Forschung 2020–2026: Was hat Replikation, Veröffentlichung und Kosten überlebt?

Stand: 2026-11-30. Auftrag: Abteilung Research (Thread „Aktuelle Faktor-Forschung auswerten“).
Dieses Dokument ist **Recherche, kein Test**. Es rechnet nichts, ändert keinen Code und vergibt **keine** H-Nummern.
Die Kandidaten unten heißen K1, K2 … Wer einen davon testet, trägt ihn vorher mit eigener Nummer in `docs/HYPOTHESEN.md` ein
(Nummern vorher gegen offene Branches prüfen, siehe Abschnitt 4).

## 0. Kurzfazit

1. **Die Replikationskrise ist kleiner als befürchtet, die Umsetzungskrise größer.** Die meisten großen Faktor-Themen
   replizieren im Papier-Portfolio (Jensen/Kelly/Pedersen 2023; Baltussen/Swinkels/van Vliet 2021 über 217 Jahre).
   Aber nach Veröffentlichung bleibt etwa die Hälfte (Chen/Lopez-Lira/Zimmermann; McLean/Pontiff −58 %), und nach
   Handelskosten bleibt für die durchschnittliche Anomalie fast nichts (Chen/Velikov 2023: ca. 4 bp/Monat).
2. **Der Rest steckt dort, wo Nick nicht hinkommt:** Leerverkaufsseite, Kleinst- und Problemaktien, die ersten Wochen
   nach einer Unternehmensmeldung (Avramov/Cheng/Metzker 2023; Bowles et al. 2024; Israel/Moskowitz 2013).
   Ein Privatanleger mit long-only ETFs/CFDs, Monatstakt und Abgeltungssteuer erntet davon wenig.
3. **Faktor-ETFs sind kein Ausweg:** Die „Smart Beta Mirage“ (JFQA 2024) misst ca. +3 % marktbereinigt vor
   der ETF-Auflage und −0,5 bis −1 % danach. Das deckt sich mit den eigenen Lab-Befunden (USMV, QUAL, SPHQ, MTUM ohne Vorsprung).
4. **Was robust und für Nick erreichbar bleibt:** Marktprämie, Trendfolge über Anlageklassen (Nutzen vor allem beim
   Verlust, nicht bei der Rendite) und Momentum auf Ebene von Branchen/Faktoren. Genau das deckt das Lab schon ab.
   Die Literatur bestätigt damit die bisherigen Urteile (MA12-Korb = „sicheres Portfolio“, kein Rendite-Edge).
5. **Wirklich neu und billig prüfbar** sind nur wenige Dinge (Abschnitt 5). Priorität A: (K1) Publikations-Split aller
   registrierten Strategien als Prüfstand-Regel, (K2) Trend-Wendepunkte nach Goulding/Harvey/Mazzoleni am MA12-Korb,
   (K3) Faktor-Momentum auf dem breiten Ken-French-Satz statt auf 7 Faktoren.
6. **Nicht mehr verfolgen** (Literatur 2020–2026 sagt „tot“ oder „für Privatanleger unerreichbar“): Index-Aufnahme-Effekt,
   Pre-FOMC-Drift, PEAD in großen Aktien, Smart-Beta-ETFs als Edge, Größeneffekt, Accruals, BAB mit Hebel,
   ML/LLM-Einzelaktien-Signale, weitere Markt-Timing-Prädiktoren (Goyal/Welch/Zafirov 2024 und H27–H31).

## 1. Vorgehen und Grenzen

- Gelesen: `docs/HYPOTHESEN.md` (main und alle offenen `claude/*`-Branches), `docs/ROADMAP.md`, `docs/audits/UEBERSICHT.md`,
  `results/SUMMARY_audited_all.md`, `research/STRATEGIE-KANDIDATEN.md`, `research/strategie-kandidaten.json` (26 ausgewählt,
  59 verworfen) und `research/families/*.md` (20 Familien, Stand 2026-10-12).
- Neu recherchiert (2026-11-30): Abstracts bzw. Zusammenfassungen der unten genannten Arbeiten. **Volltexte wurden in dieser
  Sitzung nicht gelesen.** Zahlen mit „(Abstract)“ stammen wörtlich aus Abstract oder Verlagsseite; Zahlen mit „(Vorrecherche)“
  stammen aus `research/families/method.md` und wurden dort belegt; Aussagen ohne Zahl mit „(Kernaussage)“ sind meine
  Zusammenfassung des bekannten Befunds und sollten vor einer Verwendung als Kriterium im Volltext geprüft werden.
- Die Vorrecherche in `research/families/` ist breit (85 Kandidaten). Dieses Dokument wiederholt sie nicht, sondern
  (a) ordnet die Replikationsliteratur 2020–2026 ein, (b) gleicht sie mit allem ab, was das Lab schon getestet hat,
  (c) nennt nur, was danach noch übrig ist.

## 2. Die Replikationsliteratur in einer Tabelle

| Arbeit | Stichprobe | Kernbefund | Folge fürs Lab |
|---|---|---|---|
| McLean/Pontiff 2016, JF | 97 Prädiktoren, USA | Rendite −26 % außerhalb der Stichprobe, −58 % nach Veröffentlichung (Vorrecherche) | Erwartung = In-Sample × ca. 0,4 vor Kosten (steht schon in `method.md`) |
| Hou/Xue/Zhang 2020, RFS „Replicating Anomalies“ | 447–452 Anomalien, USA | Mit NYSE-Grenzen und Wertgewichtung 64 % nicht signifikant (t < 1,96), 85 % bei t ≥ 3 (Vorrecherche). Am schwächsten: Liquiditäts-/Handelsfriktions-Anomalien | Nur wertgewichtete, große Aktien sind für Nick relevant, dort ist wenig übrig |
| Jensen/Kelly/Pedersen 2023, JF „Is There a Replication Crisis in Finance?“ | 153 Faktoren, 93 Länder, 13 Themen | Bayesianisch: die meisten Faktoren replizieren, auch international und außerhalb der Stichprobe (Kernaussage). Daten gratis: jkpfactors.com | Stärkste Gegenposition zu HXZ; aber Long-Short, Papier-Portfolios, vor Kosten |
| Jacobs/Müller 2020, JFE „Anomalies across the globe“ | 241 Anomalien, 39 Märkte | „Die USA sind das einzige Land mit verlässlichem Rückgang nach Veröffentlichung“ (Abstract) | Falls Faktoren, dann eher außerhalb der USA testen (K3) |
| Chen/Zimmermann 2022, CFR „Open Source Cross-Sectional Asset Pricing“ | 319 Prädiktoren | Publikations-Bias nur ca. 10–15 % des In-Sample-Mittels (Vorrecherche). Daten gratis: openassetpricing.com | Datenquelle, falls Einzelaktien je nötig werden |
| Chen/Lopez-Lira/Zimmermann 2024 (arXiv 2212.10317) | 29 000 Bilanzkennzahlen vs. begutachtete Prädiktoren | Data Mining (t > 2) sagt ähnlich gut voraus wie Peer Review; bei beiden bleiben „≈50 %“ nach dem Stichprobenende (Abstract) | Ein Paper-Beleg ist kein Qualitätssiegel; Halbierung als Grundregel |
| Chen/Velikov 2023, JFQA „Zeroing in on the Expected Returns of Anomalies“ | 204 Anomalien | Nach Spread, Post-Publikation und „Moderne“ ca. 4 bp/Monat netto (Vorrecherche) | Für Einzelaktien-Anomalien ist NO TRADE die rationale Erwartung |
| Falck/Rej/Thesmar 2022, Quant. Finance „When do systematic strategies decay?“ | Faktoren aus der Literatur | Publikationsjahr erklärt 30 % der Sharpe-Verluste; je späteres Jahr +5 Pp mehr Verfall; Überanpassungs-Maße erklären weitere 15 % (Abstract) | Je jünger und je komplizierter eine Idee, desto stärker abschlagen (K1) |
| Bowles/Reed/Ringgenberg/Thornock 2024, JF „Anomaly Time“ | 28 Bilanz-Anomalien, 1990–2019 | 9,84 % p. a. im ersten Monat nach der Meldung, 1,99 % p. a. danach; seit EDGAR doppelt so schnelle Preisfindung (Zusammenfassung Alpha Architect) | Langsame Monats-ETFs kommen zu spät; Ereignis-Ideen brauchen Tagesdaten |
| Avramov/Cheng/Metzker 2023, Mgmt. Science „Machine Learning vs. Economic Restrictions“ | ML-Modelle auf US-Aktien | Ohne Mikro-Caps, Problemaktien und Hochvola-Phasen „erheblich abgeschwächt“, mit Kosten weiter verschlechtert (Abstract) | ML-Einzelaktien-Signale nicht verfolgen; passt zu Regel 2 |
| Novy-Marx/Velikov 2016, RFS; Detzel/Novy-Marx/Velikov 2023, JF | Anomalien mit Kostenmodell | Strategien mit wenig Umschlag (Value, Profitabilität, Momentum mit Puffer) überleben Kosten, Umkehr-/Hochfrequenz-Ideen nicht (Kernaussage) | Umschlag ist das erste Filterkriterium; dazu deutsche Steuer bei jedem Verkauf |
| Israel/Moskowitz 2013, JFE „The role of shorting, firm size, and time“ | Size, Value, Momentum, USA 1926–2011 | Größenprämie schwach und nicht stabil; Value vor allem in kleinen Aktien; Momentum auch long und in großen Aktien (Kernaussage) | Long-only Momentum ist die realistischste Aktien-Prämie für Nick |
| Baltussen/Swinkels/van Vliet 2021, JFE „Global Factor Premiums“ | 24 Prämien, 4 Anlageklassen, 1800–2016 | „Begrenzter Verfall außerhalb der Stichprobe“; Ausnahmen: FX-Value und BAB außerhalb von Aktien (Zusammenfassung) | Stützt Trend/Momentum über Anlageklassen, also den MA12-Korb |
| Huang/Song/Xiang 2024, JFQA „The Smart Beta Mirage“ | US-Smart-Beta-ETFs | Marktbereinigt ca. +3 % „auf dem Papier“ vor Auflage, −0,5 bis −1 % danach; Ursache Data Mining im Indexbau (Abstract) | Faktor-ETFs nicht als Edge-Kandidat; nur als Kostenfrage für ein Basis-Depot |
| Greenwood/Sammon 2025, JF „The Disappearing Index Effect“ | S&P-500-Aufnahmen | Überrendite von 7,4 % (1990er) auf unter 1 % gefallen; Löschungen 2010–2020 nur 0,1 % (Abstract) | Index-Ereignisse nicht verfolgen |
| Goyal/Welch/Zafirov 2024, RFS „A Comprehensive 2022 Look …“ | Markt-Prädiktoren | Die meisten Prädiktoren der Aktienprämie versagen außerhalb der Stichprobe weiterhin (Vorrecherche, Kernaussage) | Deckt sich mit H27–H31 (alle verworfen): keine weiteren Timing-Prädiktoren |
| Harvey/Mazzoleni/Melone 2025, NBER w33554 „Unintended Consequences of Rebalancing“ | Mischfonds/Pensionskassen | Übergewicht Aktien → Rebalancing → −17 bp Aktienrendite am Folgetag; Kosten ca. 16 Mrd. USD/Jahr (Abstract) | Stützt H-AA1 (läuft im Thread „Unkonventionelle Gegen-Strategien“) |
| Ehsani/Linnainmaa 2022, JF; Arnott/Kalesnik/Linnainmaa/Ramadorai 2023, RFS „Factor Momentum“ | Faktoren, Industrien | Faktoren haben Zeitreihen- und Querschnitts-Momentum; Faktor-Momentum erklärt Industrie-Momentum und liegt in den ersten Hauptkomponenten (Abstract) | Erklärt das stärkste interne Signal (`sector_etf_top3_12m`, Abschnitt 4) → K3 |
| Goulding/Harvey/Mazzoleni 2023, JFE „Momentum Turning Points“; Garg/Goulding/Harvey/Mazzoleni, FAJ 2024 „Breaking Bad Trends“ | Märkte und Futures | An Wendepunkten (langsames und schnelles Signal widersprechen sich) verliert Trendfolge; Mischung aus langsamem und schnellem Signal in diesen Phasen hilft (Kernaussage) | Neue, gezielte Variante für den MA12-Korb → K2 |
| Brixton/Brooks/Hecht/Ilmanen/Maloney/McQuinn 2023, JPM „A Changing Stock–Bond Correlation“ (AQR) | USA, lange Reihe | Vorzeichen der Aktien-Anleihen-Korrelation hängt am Inflations- vs. Wachstums-Risiko; 2022 positiv (Kernaussage) | Schutz-Anlage im sicheren Portfolio regime-abhängig wählen → K5 |

## 3. Überlebens-Matrix nach Thema

Spalten: **Beleg** nach Replikation (stark / mittel / schwach), **Nach Kosten** für einen Privatanleger mit Monatstakt,
**Für Nick** (long-only ETF/CFD, Deutschland), **Lab-Stand**.

| Thema | Beleg | Nach Kosten | Für Nick | Lab-Stand |
|---|---|---|---|---|
| Trendfolge über Anlageklassen (TSMOM, MA) | stark (200 J.) | ja, wenig Umschlag | ja | **Kern**: MA12-Korb, Verlust halbiert, Rendite ≈ Markt − 1 Pp (H5–H21, P1–P4) |
| Querschnitts-Momentum Aktien | stark, in den USA schwächer seit 2000 | mit Puffer ja | nur über Branchen/Länder-ETFs | `sector_etf_top3_12m`, `country_etf_xsmom`, `wml_volscaled_ff`; ETF-Versionen ohne Beleg |
| Faktor-Momentum | mittel bis stark (2019–2023) | unklar | nur indirekt | in der Vorrecherche verworfen (nur 7 Faktoren) → K3 |
| Value (B/M, E/P) | mittel; 2007–2020 schwach | ja | nur über ETFs (Mirage) | in `static_multifactor`; `us_value_hml_etf_pair` verworfen |
| Profitabilität / Qualität | stark | ja | ETFs ohne Vorsprung | `gp_quality_profitability` verworfen (QUAL/SPHQ ≤ SPY) |
| Investment / Asset Growth, Net Issuance | stark | ja | kaum Produkte | in `static_multifactor` (CMA); `ni_*` verworfen |
| Low Risk / Low Vol / BAB | stark (Aktien), BAB außerhalb Aktien schwach | ohne Hebel ja | Low-Vol-ETF ja | `lowvol_defensive_longonly`: Alpha-t 1,14, nach Steuer unter SPY |
| Größe (Size) | schwach | – | nein | nicht verfolgt (richtig) |
| Kurzfrist-Umkehr | mittel, nur brutto | nein | nein | IBS/RSI2 und Nagel geprüft, kein Vorteil |
| Saisonalität Kalender (TOM, Halloween, FOMC) | schwach nach Veröffentlichung | knapp | ja | TOM-Effekt vor 1993; Halloween ohne Vorteil; Pre-FOMC tot (Kurov/Wolfe/Gilbert 2021) |
| Saisonalität Querschnitt (gleicher Monat) | mittel | nein (100 % Umschlag) | nein | H28 verworfen |
| PEAD / Ereignisse | tot in großen Aktien (Martineau 2022) | nein | nein | verworfen (richtig) |
| Carry (FX, Anleihen, Rohstoffe) | stark (außer FX-Value) | ja bei Futures | CFD-Swap-Aufschlag frisst viel; Daten nicht gratis | `bond_composite` geprüft; `fx_carry_g10_rank` nicht gebaut (FRED gesperrt) |
| Varianzrisikoprämie | stark, aber Crash-Risiko | ja | nur mit Optionen/VIX-ETPs | Put-Write, SVXY, H27 geprüft: nur Beta mit Tail-Risiko |
| Vol-Management | schwach außerhalb der Stichprobe (Cederburg 2020) | ja | ja | H9, H11, `eq_voltarget`: kein Sharpe-Vorteil |
| Markt-Timing-Prädiktoren | schwach (Goyal/Welch/Zafirov 2024) | – | ja | H27–H31 verworfen |
| ML / LLM auf Einzelaktien | schwach nach Filtern | nein | nein, verstößt gegen Regel 2 | nicht verfolgen |

## 4. Abgleich mit dem Lab: was schon verworfen, offen oder vergeben ist

**Verworfen oder ohne Vorteil (nicht erneut vorschlagen):** H1–H4 (schnellere Trend-Takte), H6–H13 (Diversifikation als
Sharpe-Vorteil, Anleihe als Cash-Ersatz, Band, Vol-Skalierung, Inverse-Vol, Hebel, `ens3` nur „Kandidat“, Ratschen-Stop),
H19–H21 (Struktur-, Swing-Low-, FVG-Stops, Tranchen), H-ID1–H-ID3 (Intraday), H27–H31 (VRP-Timing, Branchen-Saisonalität,
Absorptionsquote, mittlere Korrelation, Branchen-Vorlauf), die 11 auditierten Familien (`docs/audits/UEBERSICHT.md`),
dazu alles in `CLAUDE.md` „Bereits widerlegt“.

**Offen in parallelen Branches (nicht doppelt anfangen):** H22 (20-%-Drawdown-Grenze, Branch `cigqia`),
H-WF1 (Walk-forward aller 34 Strategien, `vikjf8`), H-MA1–3 (Makro-Regime mit GA, `q462vh`), H-MS1–2 (Trend-Mix MT5/ETF,
`uaqhtx`), H-AA1–7 (Gegen-Strategien inkl. Rebalancing-Front-Running, Optionsverfall, Nachthalter, `5xq127`),
H-ID4 (USDJPY-Vorwärtstest bis 2027-05-01). Vergebene Nummern: H1–H31 plus Präfixe H-ID, H-WF, H-MA, H-MS, H-AA.

**Stärkstes internes Signal, das die Literatur erklärt:** `sector_etf_top3_12m` (Branchen-Momentum long-only, Ken-French-Branchen
ab 1927): ΔSharpe gegen SPY +0,22 (90-%-KI 0,15…0,29, p = 0,000), aber DSR 0,908 < 0,95 und MaxDD −72 %
(`results/SUMMARY_audited_all.md`). Arnott et al. 2023 sagen: Das ist Faktor-Momentum. Moskowitz/Grinblatt erschien 1999;
ob der Vorsprung nach 1999 überlebt, ist im Lab noch nicht getrennt ausgewiesen → K1 und K3.

## 5. Priorisierte Ideenliste

Bewertung: **E** = Evidenz nach Replikation, **U** = für Nick umsetzbar, **D** = mit freigegebenen Gratis-Daten prüfbar
(Yahoo, Ken French), **N** = neu im Lab. Skala ●●● gut, ●● mittel, ● schwach. Alle Tests nur bis 2022-12-31; Holdout ab 2023 bleibt zu.

### Priorität A (billig, Daten vorhanden, hohe Aussagekraft)

**K1 — Publikations-Split als Pflichtprüfung (Prüfstand-Regel, keine neue Strategie)**
- Idee: Für jede registrierte Strategie das Erscheinungsjahr ihrer Quelle festhalten und Sharpe-Vorsprung, Alpha-t und
  MaxDD getrennt **vor** und **nach** der Veröffentlichung ausweisen. Das ist ein echter Außerhalb-der-Stichprobe-Test,
  der den Holdout nicht anfasst.
- Belege: McLean/Pontiff 2016; Falck/Rej/Thesmar 2022 (Publikationsjahr erklärt 30 % des Verfalls);
  Chen/Lopez-Lira/Zimmermann 2024 (≈50 % bleiben); Jacobs/Müller 2020 (Verfall vor allem in den USA).
- Warum zuerst: Fast alle Lab-Quellen haben lange Reihen vor dem Erscheinen (TOM: Ariel 1987; Branchen-Momentum: 1999;
  Faber: 2007; MOP: 2012). Der Lab-Befund „TOM nur vor 1993“ ist genau so ein Fall. Die Regel sortiert die 34 Strategien
  und den MA12-Korb nach „lebt noch / verfallen“.
- E ●●● · U ●●● · D ●●● (nur Jahreszahlen ergänzen) · N ●●● (H-WF1 macht Walk-forward, keinen Publikations-Split)
- Abbruchkriterium-Vorschlag: Strategie gilt als „verfallen“, wenn der Sharpe-Vorsprung nach Veröffentlichung ≤ 0 ist oder
  unter 50 % des Werts davor liegt (Erwartung aus der Literatur: ca. 50 %). Mindestens 10 Jahre nach Veröffentlichung, sonst „zu kurz“.
- Erwartung: TOM, Halloween, Branchen-Momentum (USA) verfallen; Trendfolge über Anlageklassen bleibt beim Verlust-Vorteil.
- Aufwand: klein (Spalte in `run_all.py`, Liste der Erscheinungsjahre). Passt als Ergänzung zu H-WF1.

**K2 — Trend-Wendepunkte im MA12-Korb (Goulding/Harvey/Mazzoleni)**
- Idee: Je Markt ein langsames (12 Monate) und ein schnelles (1 Monat) Trendsignal. Stimmen beide überein: Gewicht wie heute
  (1 oder 0). Widersprechen sie sich („Korrektur“: langsam long, schnell short; „Erholung“: langsam flat, schnell long):
  Gewicht 0,5. Eine einzige, vorab fixierte Variante, keine Gewichtssuche.
- Belege: Goulding/Harvey/Mazzoleni 2023, JFE 149(3) (Momentum Turning Points); Garg/Goulding/Harvey/Mazzoleni, FAJ 80(1) 2024
  (Breaking Bad Trends). Mechanismus: Trendfolge verliert fast nur an Wendepunkten; die halbe Position verkleinert genau diese Verluste.
- Abgrenzung: H1–H4 haben schnelle Signale **statt** langsamer getestet (schlechter), `ens3` mischt MA6/9/12 (alle langsam).
  Die Wendepunkt-Mischung ist zustandsabhängig und kombiniert sehr schnell mit langsam, das wurde noch nicht geprüft.
- E ●● (zwei Arbeiten derselben Autorengruppe, keine unabhängige Replikation gefunden) · U ●●● · D ●●● · N ●●
- Kosten/Steuer: mehr Wechsel (Halbpositionen); vorab mit 10 bp je Seite und Steuer rechnen.
- Abbruchkriterium-Vorschlag: wie H12, also UPI ≥ 1,10 × `base1x` ganz und in beiden Hälften, CAGR nicht mehr als 0,7 Pp
  darunter. Erwartung: eher nicht bestanden (H1–H4, H7–H13 zeigen, dass Feintuning am Korb selten trägt).

**K3 — Faktor-Momentum auf dem breiten Ken-French-Satz (statt 7 Faktoren)**
- Idee: Aus den French-Sortierungen (Größe, B/M, OP, INV, E/P, CF/P, D/P, Momentum, Kurz- und Langfrist-Umkehr, Accruals,
  Markt-Beta, Net Share Issues, Varianz, Residual-Varianz; USA ab 1963) je ein Long-Short-Faktor, dazu die internationalen
  French-Faktoren (Europa, Japan, Asien-Pazifik, ab 1990). Regel nach Ehsani/Linnainmaa: Faktor halten, wenn seine
  12-Monats-Rendite positiv ist, sonst nicht. Vergleich: alle Faktoren gleichgewichtet immer halten.
- Belege: Ehsani/Linnainmaa 2022; Arnott et al. 2023; Jacobs/Müller 2020 (außerhalb der USA kein Veröffentlichungsverfall).
- Warum: Hebt den Verwerfungsgrund aus der Vorrecherche auf (`tsfm_factor_momentum`: „nur 7 Faktoren“) und klärt, ob das
  stärkste interne Signal (Branchen-Momentum) dasselbe ist.
- Grenze, ehrlich: Long-Short-Faktoren sind für Nick **nicht handelbar**. Ein Erfolg wäre ein Forschungsbefund; handelbar
  wäre nur eine long-only Übertragung (oberes Quintil statt Long-Short) oder Faktor-ETFs, und dort wirkt die „Mirage“.
- E ●●● · U ● · D ●●● (Ken French ist freigegeben) · N ●●●
- Abbruchkriterium-Vorschlag: Alpha-t (Newey-West) gegen die immer-gehaltene Faktor-Mischung ≥ 3,0 (Harvey/Liu/Zhu-Schwelle)
  auf 1963–2006 UND positiv auf 2007–2022 UND auf den internationalen Faktoren 1991–2022 ≥ 1,65. Sonst verworfen.

### Priorität B (sinnvoll, aber Umsetzung oder Daten schwächer)

**K4 — Long-only-Übertragung von K3 auf Länder-/Regionen-Ebene**
- Nur falls K3 besteht. Regel wie K3, aber auf handelbaren Bausteinen: UCITS-Faktor-ETFs (MSCI World/Europe Value, Momentum,
  Quality, Min Vol) bzw. als Rückrechnung die long-only French-Portfolios (oberes Quintil, wertgewichtet).
- E ●● · U ●● · D ●● (ETF-Historie ab ca. 2014, zu kurz für einen belastbaren Test) · N ●●●
- Erwartung: kein Vorteil nach Kosten und Steuer (Smart Beta Mirage). Nur rechnen, wenn K3 klar besteht.

**K5 — Schutz-Anlage im sicheren Portfolio nach Aktien-Anleihen-Korrelation wählen**
- Idee: Der MA12-Korb parkt in Cash (US-RF). H7 hat Anleihen als Cash-Ersatz getestet (kein Vorteil, 2022 schadete).
  Neu: Anleihen nur dann als Ersatz, wenn die rollierende 36-Monats-Korrelation Aktien/Anleihen negativ ist, sonst Cash.
- Beleg: Brixton et al. 2023 (AQR, JPM): Vorzeichen der Korrelation hängt am Inflationsregime; 1970–1999 und seit 2022 positiv.
- E ●● · U ●●● · D ●●● (^GSPC, ^TNX-synthetische Anleihe, VUSTX/IEF) · N ●● (Erweiterung von H7)
- Abbruchkriterium-Vorschlag: MaxDD und UPI des Korbs besser als `base1x` in beiden Hälften, sonst verworfen.
  Erwartung: kleiner Nutzen, vor allem 1994 und 2022; Gefahr: nur 2–3 Regimewechsel in der Stichprobe (wenig Macht).

**K6 — Rebalancing-Front-Running: Literatur an H-AA1 übergeben**
- Harvey/Mazzoleni/Melone 2025 liefern Größe (−17 bp am Folgetag) und Mechanismus (Schwellen- und Kalender-Rebalancing großer
  Mischfonds). H-AA1 im Thread „Unkonventionelle Gegen-Strategien“ testet die Idee schon; kein eigener Test, nur Quelle weitergeben.
- E ●● (ein Working Paper, 2025) · U ●● · D ●●● · N – (vergeben)

**K7 — FX-Carry mit echten MT5-Swaps**
- Carry ist über 200 Jahre belegt (Baltussen et al.; Koijen et al. 2018). Für Nick zählt aber nicht der Zinsabstand, sondern der
  Swap des Brokers (mit Aufschlag). Vorschlag: zuerst nur **messen**, wie viel des Zinsabstands nach dem Swap-Aufschlag des
  MT5-Brokers bleibt (Daten aus `docs/PHASE7-FAKTEN.md` bzw. vom Broker), dann entscheiden, ob ein Backtest lohnt.
- E ●●● · U ●● · D ● (Zinsreihen brauchen FRED, im Cloud-Netz gesperrt) · N ●●
- Erwartung: Swap-Aufschlag frisst den Großteil; dann NO TRADE.

### Priorität C (nicht verfolgen; Begründung für spätere Threads)

| Idee | Warum nicht |
|---|---|
| PEAD, Ereignis-Anomalien auf Einzelaktien | Martineau 2022: in großen Aktien seit 2006 weg; Bowles et al. 2024: Rendite in den ersten Wochen, Monatstakt kommt zu spät |
| ML- oder LLM-Signale auf Einzelaktien | Avramov et al. 2023: Gewinn steckt in Mikro-Caps und Problemaktien; Regel 2 (KI rechnet keine Kapitalzahl) |
| Residual-Momentum, Intangible-Value, Qualität auf Einzelaktien | brauchen CRSP/Compustat; Gratis-Ersatz (openassetpricing.com) ist Forschung, nicht handelbar |
| Smart-Beta-/Faktor-ETFs als Edge | Smart Beta Mirage 2024; eigene Checks (USMV, QUAL, SPHQ, MTUM) ohne Vorsprung |
| Index-Aufnahme | Greenwood/Sammon 2025: von 7,4 % auf unter 1 % |
| Pre-FOMC-Drift, FOMC-Zyklus | Kurov/Wolfe/Gilbert 2021: Drift nach Veröffentlichung verschwunden; FOMC-Zyklus (Cieslak et al. 2019) ohne unabhängige Bestätigung, ca. 26 Wechsel pro Jahr mit Steuer |
| Größeneffekt, Accruals | Israel/Moskowitz 2013; Hou/Xue/Zhang 2020 |
| BAB mit Hebel | Hebel und Short nötig; BAB außerhalb Aktien ohne Bestand (Baltussen et al.) |
| Weitere Markt-Timing-Prädiktoren | Goyal/Welch/Zafirov 2024 und H27–H31 |
| Rohstoff-Carry, Basis-Momentum | Belege gut, aber Terminkurven nicht gratis; CFD-Rollkosten unbekannt |

## 6. Was das für das Projektziel heißt

- **Erfolgsfall 2 (sicheres Portfolio)** bleibt der realistische Ausgang. Die Literatur 2020–2026 stützt Trendfolge über
  Anlageklassen als robustes Werkzeug gegen große Verluste, nicht als Renditequelle. Das ist der heutige Stand des MA12-Korbs.
- **Erfolgsfall 1 (Edge)** ist mit long-only, Monatstakt und Abgeltungssteuer auf liquiden Märkten nach heutigem Wissen
  sehr unwahrscheinlich. Wenn es irgendwo einen Edge gibt, dann in kleinen, wenig beachteten Märkten (z. B. Prediction Markets,
  siehe Polymarket-Bot), nicht in den Faktoren der Lehrbücher.
- **Empfehlung:** K1 zuerst (billig, macht jedes bestehende Urteil schärfer), dann K2 als einzige neue Korb-Variante, K3 als
  Forschungsfrage mit hoher Messlatte (t ≥ 3). Alles andere erst nach einem klaren Ergebnis dieser drei.

## 7. Quellen

Replikation und Verfall
- McLean, R. D., Pontiff, J. (2016). Does Academic Research Destroy Stock Return Predictability? *Journal of Finance* 71(1).
- Hou, K., Xue, C., Zhang, L. (2020). Replicating Anomalies. *Review of Financial Studies* 33(5).
- Jensen, T. I., Kelly, B., Pedersen, L. H. (2023). Is There a Replication Crisis in Finance? *Journal of Finance* 78(5). Daten: https://jkpfactors.com
- Jacobs, H., Müller, S. (2020). Anomalies across the globe: Once public, no longer existent? *JFE* 135(1), 213–230. https://econpapers.repec.org/RePEc:eee:jfinec:v:135:y:2020:i:1:p:213-230
- Chen, A. Y., Zimmermann, T. (2022). Open Source Cross-Sectional Asset Pricing. *Critical Finance Review* 11(2). Daten: https://www.openassetpricing.com
- Chen, A. Y., Lopez-Lira, A., Zimmermann, T. (2024). Does Peer-Reviewed Research Help Predict Stock Returns? https://arxiv.org/abs/2212.10317
- Chen, A. Y., Velikov, M. (2023). Zeroing in on the Expected Returns of Anomalies. *JFQA* 58(3).
- Falck, A., Rej, A., Thesmar, D. (2022). When do systematic strategies decay? *Quantitative Finance* 22(11), 1955–1969. https://arxiv.org/abs/2105.01380
- Bowles, B., Reed, A. V., Ringgenberg, M. C., Thornock, J. R. (2024). Anomaly Time. *Journal of Finance*. Zusammenfassung: https://alphaarchitect.com/academic-anomalies-formed-after-information-events/
- Harvey, C. R., Liu, Y., Zhu, H. (2016). … and the Cross-Section of Expected Returns. *RFS* 29(1).

Kosten, Umsetzung, Long-only
- Novy-Marx, R., Velikov, M. (2016). A Taxonomy of Anomalies and Their Trading Costs. *RFS* 29(1).
- Detzel, A., Novy-Marx, R., Velikov, M. (2023). Model Comparison with Transaction Costs. *Journal of Finance* 78(3).
- Israel, R., Moskowitz, T. J. (2013). The role of shorting, firm size, and time on market anomalies. *JFE* 108(2), 275–301. https://ideas.repec.org/a/eee/jfinec/v108y2013i2p275-301.html
- Avramov, D., Cheng, S., Metzker, L. (2023). Machine Learning vs. Economic Restrictions. *Management Science* 69(5), 2587–2619. https://econpapers.repec.org/RePEc:inm:ormnsc:v:69:y:2023:i:5:p:2587-2619
- Huang, S., Song, Y., Xiang, H. (2024). The Smart Beta Mirage. *JFQA* 59(6), 2515–2546. https://ideas.repec.org/a/cup/jfinqa/v59y2024i6p2515-2546_2.html

Lange Reihen, Anlageklassen
- Baltussen, G., Swinkels, L., van Vliet, P. (2021). Global Factor Premiums. *JFE* 142(3), 1128–1154. https://papers.ssrn.com/abstract=3325720 ; Zusammenfassung: https://alphaarchitect.com/the-definitive-study-on-long-term-factor-investing-returns/
- Hurst, B., Ooi, Y. H., Pedersen, L. H. (2017). A Century of Evidence on Trend-Following Investing. *Journal of Portfolio Management* 44(1).
- Koijen, R., Moskowitz, T., Pedersen, L. H., Vrugt, E. (2018). Carry. *JFE* 127(2).
- Goyal, A., Welch, I., Zafirov, A. (2024). A Comprehensive 2022 Look at the Empirical Performance of Equity Premium Prediction. *RFS* 37(11).

Momentum, Faktor-Momentum, Trend-Wendepunkte
- Ehsani, S., Linnainmaa, J. T. (2022). Factor Momentum and the Momentum Factor. *Journal of Finance* 77(3), 1877–1919. https://www.nber.org/papers/w25551
- Arnott, R. D., Kalesnik, V., Linnainmaa, J. T., Ramadorai, T. (2023). Factor Momentum. *RFS* 36(8), 3034–3070. https://ideas.repec.org/a/oup/rfinst/v36y2023i8p3034-3070..html
- Goulding, C. L., Harvey, C. R., Mazzoleni, M. G. (2023). Momentum Turning Points. *JFE* 149(3), 378–406. https://econpapers.repec.org/RePEc:eee:jfinec:v:149:y:2023:i:3:p:378-406
- Garg, A., Goulding, C. L., Harvey, C. R., Mazzoleni, M. G. (2024). Breaking Bad Trends. *Financial Analysts Journal* 80(1), 84–98. https://people.duke.edu/~charvey/Research/Published_Papers/P167_Breaking_bad_trends.pdf

Ereignisse, Kalender, Flüsse
- Greenwood, R., Sammon, M. (2025). The Disappearing Index Effect. *Journal of Finance* 80(2), 657–698. https://ideas.repec.org/a/bla/jfinan/v80y2025i2p657-698.html
- Kurov, A., Wolfe, M. H., Gilbert, T. (2021). The disappearing pre-FOMC announcement drift. *Finance Research Letters* 40. https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html
- Cieslak, A., Morse, A., Vissing-Jorgensen, A. (2019). Stock Returns over the FOMC Cycle. *Journal of Finance* 74(5), 2201–2248. https://papers.ssrn.com/abstract=2687614
- Martineau, C. (2022). Rest in Peace Post-Earnings Announcement Drift. *Critical Finance Review* 11(3–4).
- Harvey, C. R., Mazzoleni, M. G., Melone, A. (2025). The Unintended Consequences of Rebalancing. NBER w33554. https://www.nber.org/papers/w33554

Sicheres Portfolio
- Brixton, A., Brooks, J., Hecht, P., Ilmanen, A., Maloney, T., McQuinn, N. (2023). A Changing Stock–Bond Correlation: Drivers and Implications. *Journal of Portfolio Management* 49(4). https://www.aqr.com/insights/research/journal-article/a-changing-stock-bond-correlation
- Cederburg, S., O'Doherty, M. S., Wang, F., Yan, X. (2020). On the performance of volatility-managed portfolios. *JFE* 138(1).

Hinweis zu Band- und Seitenangaben ohne Link: aus dem Gedächtnis, vor Zitat in einem Prüfbericht gegen die Verlagsseite prüfen.
