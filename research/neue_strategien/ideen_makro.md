# Makro-Ideen H-NS15 bis H-NS26 (Researcher Makroökonomie, 2026-12-02)

Gemeinsam für alle: einzelne, feste Regeln, keine Optimierung. Signal am Schluss t, Handel zur Eröffnung t+1. Pflichtvergleiche: Buy&Hold, Zufalls-Timing mit gleicher Marktzeit (wie H14), Kosten + Abgeltungssteuer, Deflated Sharpe über alle 12 Ideen als Mehrfachtest. Schwellen unten sind vorab gesetzt und werden nicht nachjustiert. Nicht doppelt zu H-MA1–4 (dort nur als GA-Merkmale; hier einzeln und mit einer Regel).

### H-NS15 — Zinskurven-Inversion mit Verzögerung (Estrella/Mishkin)
- Familie: Makro/Zinskurve
- Idee: Eine inverse Kurve (10J < 3M) signalisiert Rezessionsrisiko. Der Markt fällt oft erst Monate nach dem Signal. Verlierer: Anleger, die kurzfristige Zinsen und Wachstum nicht zusammen denken.
- Regel: Monatsende: ^TNX − ^IRX (beide in %-Punkten) < 0 an 3 aufeinanderfolgenden Monatsenden = "Alarm". Dann 50 % SPY / 50 % IEF, bis die Kurve an 3 Monatsenden in Folge > 0,5 ist. Sonst 100 % SPY.
- Daten: ^TNX, ^IRX, SPY, IEF (Yahoo, ab ca. 2002 für ETFs; Zinsen länger). Kaum Lag, da Marktpreise.
- Erwartung: Wenige Signale (2006, 2019, 2022–24), vermutlich nur 3–4 Episoden, also statistisch dünn. Abbruch: Wenn der Max-Drawdown nicht sinkt oder die Rendite > 1 Pp./Jahr unter B&H fällt.
- Risiko: Sehr kleine Stichprobe; 2019/2022 widersprechen sich im Timing. Nicht als "bewiesen" lesen, höchstens als Risikopuffer.

### H-NS16 — Kurve-Steilheit nach der Inversion (Re-Steepening)
- Familie: Makro/Zinskurve
- Idee: Die schlimmsten Aktienverluste kommen oft, wenn sich die Kurve nach einer Inversion wieder versteilt (Notenbank senkt wegen Schwäche). Verlierer: Anleger, die das Ende der Inversion als Entwarnung lesen.
- Regel: Monatsende: Kurve (^TNX − ^IRX) war in den letzten 12 Monaten mindestens 1 Monat < 0 UND steigt in 3 Monaten um > 0,75 Pp. Dann 12 Monate nur 50 % SPY, Rest IEF/Cash (BIL). Sonst SPY.
- Daten: ^TNX, ^IRX, SPY, BIL, IEF (ab 2007 für BIL).
- Erwartung: Schlechtere Phasen vermeiden (2001, 2007, 2020). Abbruch: Weniger als 4 Episoden oder kein Drawdown-Vorteil in den Episoden.
- Risiko: Praktisch Einzelbeobachtungen, Look-back auf "Inversion der letzten 12 Monate" ist bereits Teil der Regel.

### H-NS17 — Realzins-Proxy: TIP/IEF steuert Growth gegen Value
- Familie: Makro/Realzinsen
- Idee/Mechanismus: Steigende Realzinsen drücken langlaufende Cashflows (Growth/Nasdaq) stärker als Value. Proxy fürs Realzins-Signal: TIP/IEF-Verhältnis (fällt, wenn Breakevens oder Realzinsen gegenüber Nominalzinsen sinken/steigen, daher nur grob). Verlierer: Growth-Halter ohne Zinsblick.
- Regel: Monatsende: Verhältnis TIP/IEF 6M-Änderung < 0 → 100 % IWD (Value), sonst 100 % IWF (Growth). Nur Rotation, kein Cash.
- Daten: TIP (ab 2003), IEF, IWD, IWF (ab 2000), Yahoo.
- Erwartung: Gering; Effekt auf Growth/Value instabil. Abbruch: Kein Vorteil gegenüber 50/50 IWD/IWF Buy&Hold (Sharpe-Differenz, Bootstrap-95 % schließt 0 ein).
- Risiko: TIP/IEF mischt Breakeven und Realzins; Signal schwer zu deuten, nur 2–3 Zyklen.

### H-NS18 — Inflations-Breakeven-Impuls für Rohstoffe/Energie
- Familie: Makro/Inflationserwartung
- Idee: Steigende Breakeven-Erwartungen laufen Rohstoffpreisen oft voraus oder parallel. Verlierer: Anleger in Nominal-Anleihen ohne Inflationsschutz.
- Regel: Monatsende: TIP/IEF-Verhältnis (Breakeven-Proxy) über seinem 12-Monats-Mittel UND steigend gegenüber Vormonat. Dann 100 % DBC (Rohstoffkorb), sonst 100 % BIL. Test gegen DBC Buy&Hold und Gleichgewichts-Zufall.
- Daten: TIP, IEF, DBC (ab 2006), BIL.
- Erwartung: Gering bis mittel; Vorteil eher Drawdown als Rendite. Abbruch: Kein besserer Sharpe als DBC-Trendfilter MA12 (einfache Konkurrenz).
- Risiko: Teilweise Doppelung mit Trend, da Breakeven mit Ölpreis korreliert; unbedingt gegen MA12 vergleichen.

### H-NS19 — Kreditspread-Schock als Notbremse (HYG gegen IEF)
- Familie: Makro/Kredit
- Idee: Hochzins-Spreads weiten sich vor Aktienstress. Verlierer: Aktionäre, die den Anleihenmarkt ignorieren. Einzelregel, anders als H-MA (GA-Merkmal).
- Regel: Tagesschluss: HYG/IEF-Verhältnis fällt unter sein 100-Tage-Minimum der letzten 100 Tage UND 5 Tage Rückgang > 2 %. Dann am nächsten Tag SPY → BIL, bis HYG/IEF wieder über sein 50-Tage-Mittel steigt.
- Daten: HYG (ab 2007), IEF, SPY, BIL; zusätzlich LQD als Gegenprobe.
- Erwartung: Weniger Drawdown in Krisen (2008 nur eingeschränkt, da HYG erst 2007; 2020, 2022). Abbruch: Mehr als 8 Fehlsignale pro Jahr oder Rendite > 1,5 Pp. unter B&H.
- Risiko: Nur ~2 echte Krisen im Datensatz; Schwellen sind Schätzungen, nicht optimiert, aber willkürlich.

### H-NS20 — Dollar-Zyklus: schwacher Dollar = Schwellenländer/Rohstoffe
- Familie: Makro/Währung
- Idee: Mehrjährige Dollar-Zyklen treiben EM-Aktien und Rohstoffe (Dollar-Schulden, Rohstoff-Preisung). Verlierer: Anleger, die Währungstrend nicht in Regionenwahl einbeziehen.
- Regel: Monatsende: DX-Y.NYB unter seinem 12-Monats-Mittel = Dollar schwach: 100 % EEM; sonst 100 % SPY. Zweitvariante nur Test: schwach = 50 % EEM + 50 % DBC.
- Daten: DX-Y.NYB, EEM (ab 2003), SPY, DBC (ab 2006).
- Erwartung: Evtl. Vorteil bei EEM-Zyklen, aber die Rendite vom Trend (MA12 auf EEM selbst) ähnlich. Abbruch: Schlägt weder 50/50 EEM/SPY Buy&Hold noch MA12 auf EEM.
- Risiko: Dollar-Trend ist selbst ein Trendfilter, also vermutlich nicht unabhängig; Zyklen sehr lang (3–4 Zyklen).

### H-NS21 — Kupfer/Gold-Impuls als Duration-Signal (TLT)
- Familie: Makro/Rohstoff-Verhältnis
- Idee/Mechanismus: Fallendes Kupfer/Gold signalisiert Wachstumsangst, Anleihen steigen danach oft (Zinsen fallen). Verlierer: Anleger, die Kupfer nicht als Wachstumsindikator lesen. Einzelregel, nicht als GA-Merkmal (H-MA).
- Regel: Monatsende: 3M-Änderung von HG=F/GC=F < 0 → 100 % TLT; > 0 → 100 % IEF. Sonst nichts (kein Cash).
- Daten: HG=F, GC=F (ab 2000, Roll-Sprünge bereinigen), TLT, IEF (ab 2002).
- Erwartung: Sehr schwach. Abbruch: Hit-Rate "TLT schlägt IEF" in Monaten mit Signal < 55 % oder Sharpe nicht über 50/50 TLT/IEF.
- Risiko: Roll-Sprünge in Yahoo-Futures verfälschen Signale; Scheinzusammenhang wahrscheinlich.

### H-NS22 — Zinssenkungs-Erwartung (SHY-Impuls) als Risiko-Schalter
- Familie: Makro/Liquidität (Proxy, da Fed-Bilanz/M2 gesperrt)
- Idee/Mechanismus: Steigende SHY-Preise = Markt preist Zinssenkungen = lockerere Finanzierungsbedingungen. Verlierer: Anleger, die geldpolitische Wende erst mit Verzögerung einpreisen. Proxy misst Zinserwartung, nicht echte Liquidität.
- Regel: Monatsende: SHY 3M-Preisänderung > 0 → 100 % SPY; sonst 50 % SPY / 50 % BIL.
- Daten: SHY (ab 2002), SPY, BIL.
- Erwartung: Sehr gering. Abbruch: Kein Unterschied zu zufälligem 75 %-Marktzeit-Timing (H14-Placebo).
- Risiko: Datenhürde: bei späterer FRED-Verfügbarkeit mit echter Fed-Bilanz erneut prüfen. Sollte als erste Idee gestrichen werden, wenn Kapazität knapp ist.

### H-NS23 — Ölpreis-Schock-Regel (zweistufig)
- Familie: Makro/Rohstoff-Schocks
- Idee: Starke Ölpreis-Anstiege (>40 % in 12 Monaten) bremsen Konsum und Margen (Hamilton). Verlierer: Aktien in energieintensiven/zyklischen Sektoren.
- Regel: Monatsende: CL=F 12M-Rendite > +40 % UND > 2 Monate in Folge → 20 Handelstage danach nur 50 % SPY, 50 % BIL; Folgemonate normal. Gegenprobe: 12M-Rendite < −40 % = Nachfrage-Schock, ebenfalls 50 %.
- Daten: CL=F (ab 2000), SPY, BIL.
- Erwartung: Wenige Episoden (2008, 2011, 2022, 2020). Abbruch: Keine Verbesserung des Max-Drawdown um mindestens 3 Pp.
- Risiko: Praktisch Einzelfälle; WTI-Negativpreis April 2020 verfälscht Rendite-Berechnung, vorab Reihe von April 2020 bereinigen.

### H-NS24 — Währungs-Carry einfach (AUD gegen Cash, VIX-Filter)
- Familie: Makro/Carry
- Idee/Mechanismus: Hochzins-Währungen verdienen Carry, mit Crash-Risiko in Stress. Verlierer: Spekulanten, die in Krisen zwangsverkaufen. Nur Long-Seite (kein Short im ETF-Depot).
- Regel: Monatsende: ^VIX < 25 → 100 % FXA (AUD), sonst BIL. Vergleich: FXA Buy&Hold, FXY Buy&Hold.
- Daten: FXA, FXY (ab 2006), ^VIX, BIL.
- Erwartung: Niedrig; Carry-Prämie und Crash-Risiko heben sich im Test oft auf. Abbruch: Max-DD > 25 % oder Sharpe < 0,3 nach Kosten.
- Risiko: Ohne Short keine echte Carry-Differenz; DE-Steuer auf Währungsgewinne unklar; FXA-Rendite enthält Zinsertrag nur teilweise.

### H-NS25 — Länder-Rotation nach 6M-Momentum (Top-2)
- Familie: Makro/Länderrotation
- Idee/Mechanismus: Länder-Aktienmärkte verarbeiten Makro-Neuigkeiten träge, Momentum zwischen Ländern (Asness/Moskowitz/Pedersen). Verlierer: träge Allokatoren. Nur eine Querschnitts-Regel (kein Mix wie H-MS1).
- Regel: Monatsende: Rang nach 6M-Rendite (ohne letzten Monat) unter EWG, EWJ, EWC, EWA, EWZ, EWH, EWU, SPY. Top-2 je 50 %, nur wenn 6M-Rendite > 0, sonst Anteil in BIL. Monatlich rebalancieren.
- Daten: Genannte ETFs (ab 2000 verfügbar, Yahoo), BIL.
- Erwartung: Brutto leicht positiv, nach Kosten/Steuer fraglich (hoher Umschlag). Abbruch: Nach Steuern schlechter als 50 % SPY / 50 % BIL, oder > 80 % der Zeit im US-ETF.
- Risiko: Starke Überlappung mit MA12-Korb/Trend, vermutlich nicht unabhängig.

### H-NS26 — Konjunkturzyklus-Sektorrotation per Leading-Proxy (Kurve + Kupfer)
- Familie: Makro/Sektorrotation
- Idee: Zyklische Sektoren (XLI, XLY) laufen früh im Zyklus besser, defensive (XLP, XLU) spät. Phase wird über zwei einfache Proxys bestimmt, nicht per GA: Kurven-Steilheit und 3M-Trend von HG=F. Verlierer: Anleger, die starre Sektorgewichte halten. Abgrenzung zu H31/H28: kein Vorlauf-Modell, keine Saisonalität.
- Regel: Monatsende: Wenn ^TNX−^IRX > 0 UND HG=F 3M > 0 → 50 % XLI + 50 % XLY. Wenn ^TNX−^IRX < 0 UND HG=F 3M < 0 → 50 % XLP + 50 % XLU. Sonst SPY.
- Daten: XLI, XLY, XLP, XLU (ab 1999), ^TNX, ^IRX, HG=F, SPY.
- Erwartung: Gering; höchstens kleiner Drawdown-Vorteil. Abbruch: Sharpe nicht über SPY mit Bootstrap-95 %.
- Risiko: Zwei Proxys, vier Zustände: leicht zufällig. Ohne GA, aber Gefahr der Scheinprämie.

## Fazit
Alle zwölf Ideen sind feste Einzelregeln auf freien Yahoo-Daten, keine Optimierung; die meisten haben wenige Episoden (Zinskurve, Öl, Kredit) und sind daher statistisch dünn, nur H-NS19 (Kredit-Notbremse) und H-NS25 (Länderrotation) haben genug Beobachtungen für belastbare Tests.
Erwartung ehrlich: Die meisten dürften als "kein Edge" oder höchstens Risikopuffer enden; H-NS22 und H-NS21 sind Randkandidaten (schwache Proxys) und sollten zuerst gestrichen werden, wenn Rechenzeit knapp wird.
