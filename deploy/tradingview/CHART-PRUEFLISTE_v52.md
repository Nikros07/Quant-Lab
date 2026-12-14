# Chart-Prüfliste Intraday Guide v5.2 (Lite + Full)

Der Compiler sagt nur „kompiliert“. Das hier prüft, ob es auf **deinem** Chart gut aussieht und stimmt. Pro Punkt: abhaken, wenn du **das Gesehene** siehst. Sonst notiere Symbol, Zeiteinheit und was du siehst. Keine Anlageberatung.

## A. Symbole (je Lite und Full einmal laden, 15 min)
- [ ] **EURUSD:** Tabelle zeigt eine Größe **mit Einheit** (z. B. „0.35 Lot“), keine Warnung „Geldwert fehlt“. Mit Spread 0 warnt Lite „Spread 0 eingetragen“, Full zeigt „OHNE Kosten“.
- [ ] **XAUUSD:** Full-Diagnose (einschalten) oder Lite-Warnzeile sagt „Geldwert 100 je Lot angenommen, beim Broker pruefen“. Ampel kann GRÜN werden.
- [ ] **NQ / MNQ:** Größe in ganzen Kontrakten, mit Einheit („1 Kontrakt“, „3 Kontrakte“). Bei NQ, wenn kein Mini passt, „Micro moeglich: n (MNQ …)“ (Lite).
- [ ] **GER40:** Index-CFD ohne eigenen Geldwert: Ampel höchstens GELB, „Geldwert fehlt“ statt einer Zahl. Nach Eintrag von „Geldwert je 1,0 Kursbewegung fuer 1 Lot“ erscheint eine Größe.

## B. Aussehen
- [ ] **Hell und dunkel** (Chart-Hintergrund wechseln): Tabellen-Hintergrund deckend (keine Kerzen dahinter sichtbar), Schrift in farbigen Zellen lesbar, VWAP- und OR-Linien auf hellem Grund dunkler, nichts „verschwindet“.
- [ ] **Handy:** Lite mit „Grosse Tabellenschrift (Handy)“, Full mit „Tabelle kompakt (Handy)“. Sichtbar: Ampel, Warnung, Grund, Stop/Ziel, Größe, Tagesbudget (Full). Lite hat 9 Zeilen, nichts abgeschnitten, „Heute“ nicht unter dem TradingView-Logo. Full kompakt: Ampel und Warnung **unter** der TradingView-Kopfzeile lesbar (Leerzeilen oben).
- [ ] **5 min und 1 h:** VWAP, OR-Linien und Stop-Abstand liegen auf beiden gleich. Auf 1 h kommen Signale später oder weniger.
- [ ] **Falsche Zeiteinheit:** Lite auf 1 min und 4 h: ROT „nur 5-min- bis 1-h-Charts“. **Full erlaubt bewusst 1 min** (dort normale Ampel); Full auf 4 h und 1 Tag: ROT, Zeile „Grund“: „Nur 1-min- bis 1-h-Charts …“, **kein** „Script exceeded time limit“ (TradingView Gratis).
- [ ] **Labels (R5-11):** Marken-Namen (Vortag H/T, Session-H/T, 6h …) stehen links vom letzten Balken, werden **nicht** an der Preisachse abgeschnitten und überdecken sich nicht unleserlich. Enge Marken stehen in **einer** Zeile.
- [ ] **Status-Leiste (Full):** Tabelle oben rechts → Status-Leiste unten in der Mitte, überdeckt keine Tabellenzeile (vorher lag das Label über „Statistik Chart“ und „Vergleich Muenzwurf“). Mit „Status-Zeile am Kurs statt eigener Leiste“ erscheint wieder das Label am Kurs.
- [ ] **Schmales Fenster (Full):** Browserfenster halb so breit. Die Titelzeile der Tabelle liegt **unter** der TradingView-Kopfzeile (Symbol, Kurse), nicht dahinter. Sonst „Tabelle oben: Leerzeilen davor“ erhöhen und Wert notieren. Mit Prop-Profil ist die Tabelle nicht breiter als der Chart, die linke Spalte ist lesbar.

## C. Prop-Profil (nur Full, eins reicht)
- [ ] „Prop-Profil“ auf z. B. „FTMO 2-Step“ stellen, Konto 100000 USD: Zeile „Prop-Profil“ nennt „Tageslimit 5 %“, „Drawdown statisch 10,000 USD“ (10 % von 100000), „Stand 11/2026 - Regeln pruefen“. FTMO rechnet in **Prozent**, daher kommt hier **nie** „Konto passt nicht zum Profil“.
- [ ] Diese Warnung nur mit einem USD-Profil prüfen (Topstep, Tradeify, MFFU): z. B. „Topstep Combine 50K“ mit Konto 100000 → Warnung „Konto passt nicht zum Profil“, Zeile „Prop-Profil“ orange. Mit Konto 50000 USD verschwindet sie.
- [ ] „Tages-Eingaben gelten fuer“ auf heute: ROT „Tagescheck fehlt (Gruppe 7)“ verschwindet. Vorher darf es sichtbar sein.
- [ ] Zeile „Tagesbudget“ zeigt „… Fehltrades | Prop-Rest …“.

## D. Alarme und Sonderfälle
- [ ] **Alarmtest in Echtzeit (R1-20):** Alarm „Beliebiger alert()-Aufruf“ für **nur eine** Version, „Einmal pro Kerzenschluss“. Im Live-Markt auf ein Signal warten. Du siehst genau **eine** Meldung „IG v5.2: LONG/SHORT … Stop-Abstand … Groesse …“, keine doppelte, und bei Full ohne Tagescheck vorn „TAGESCHECK FEHLT: “.
- [ ] **Sonntagskerze (R3-11)** (Forex/Gold, sonntags nach Marktöffnung): Die Session-Hochs/-Tiefs (Asien/London/NY) werden nicht aus der Sonntagskerze gebildet. Tabelle zeigt bei Handelstage Mo-Fr „Markt geschlossen“.
- [ ] **Beide auf einem Chart:** Full oben rechts, Lite unten links, Full-Status-Leiste unten Mitte; bei rund 620 px Charthöhe überlagern sich die Tabellen nicht. Linien/Labels doppelt (erwartet). Gleiche Konto-Werte → beide nennen dieselbe Größe.

## E. Nachtrag 2026-11-30 (vor dem Chart-Test)
- [ ] **Compiler:** Lite und Full neu einfügen, „Zum Chart hinzufügen“: 0 Fehler, 0 Warnungen. Diese Fassung ist ungeprüft im Compiler.
- [ ] **Full auf Gold 1 h** (brach vor der Basis-Historie am Zeitlimit ab): läuft ohne Abbruch, auch nach fünf Einstellungsänderungen. Bricht es weiter ab: „Basis-Historie“ auf 4000 stellen und Ergebnis notieren. (Profiler im Gratis-Plan nicht nutzbar, er bricht selbst ab.)
- [ ] **Full auf 4 h:** Ampel „ROT - Zeiteinheit (1 min bis 1 h)“, nicht „Tagescheck fehlt“.
- [ ] **Alarmtext:** Größe mit Einheit („Groesse 0.35 Lot“ bzw. „Groesse 2 Kontrakte“).

Ergebnis (Datum, Gerät, Auffälligkeiten): ______________________

## E. v5.3 Lite
- [ ] **Gruppen:** Eingaben zeigen genau zwei Gruppen: „1 · Start (das Wichtigste)“ (9 Eingaben, zuletzt „Kompakte Tabelle (5 Zeilen)“) und „2 · Feinheiten (nur bei Bedarf)“ (26 Eingaben).
- [ ] **Kompakte Tabelle:** Standard zeigt genau 5 Zeilen: Ampel (mit Grund, ggf. Warnung), Bias / Druck, Größe / Risiko, Stop / Ziel, Tag. Nichts abgeschnitten, auch mit „Grosse Tabellenschrift (Handy)“.
- [ ] **Umschalten:** „Kompakte Tabelle“ aus: Tabelle mit 9 Zeilen, Inhalt gleich v5.2 (Vergleich mit `Intraday_Guide_v52_Lite_alt.pine` auf demselben Chart).
- [ ] **Größe identisch zu v5.2:** Gleiche Eingaben, gleiches Symbol und Zeitpunkt: Größe, Risiko, Ampel-Farbe und Stop/Ziel stimmen mit v5.2 überein; Signale (Zeitpunkt, Richtung) sind gleich.
- [ ] **6-h-Linien aus:** Standard zeichnet keine 6-h-Hoch/Tief-Linien; nach Einschalten von „Hoch/Tief der letzten fertigen Kerze“ erscheinen sie wieder, auch die Zeiteinheit daneben lässt sich wählen.
- [ ] **Weniger Zeichnungen:** Nur die letzten rund 80 Labels bleiben; ältere Signal-Labels verschwinden, Linien und Tabelle unverändert. Keine Compiler-Warnung zu Label-Grenzen.
- [ ] **Kompiliert:** Skript lädt im Pine-Editor ohne Fehler (Titel „Intraday Guide v5.3 Lite“, Kurzname „IG Lite“).
- [ ] **Alte Fassung:** `Intraday_Guide_v52_Lite_alt.pine` ist unverändert vorhanden; Full ist unverändert.
