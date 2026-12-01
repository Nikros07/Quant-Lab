# Nachtrag zur Vorab-Festlegung H-RK (2026-12-01, vor dem vollen Lauf)

Der Schnelllauf (`--quick`, 200 Pfade, 20 Zufallsportfolios) wurde am 2026-12-01 einmal angesehen. Dabei fiel die
Gegenprobe durch: `base1x` im neuen Rahmen wich bis 2e-2 je Tag vom H12-Korb ab. Ursache waren zwei Fehler im Rahmen,
nicht in den Regeln:
1. Ein Feiertag am Entscheidungstag (Monatsende) strich den Sleeve für den ganzen Folgemonat.
2. Fehlt ein Sleeve an einem Tag, wurde seine Rendite als 0 gezählt statt das Mittel über die vorhandenen zu nehmen.

Behoben in `qlab/risk_portfolio.py` (Gültigkeit = Wert in den letzten 10 Zeilen; fehlende Sleeves werden auf die
vorhandenen verteilt) mit neuem Test. Nach der Korrektur weicht `base1x` an 46 von 8046 Tagen ab (nur Tage, an denen ein
neuer Markt mitten im Monat startet und erst zum nächsten Entscheidungstag Gewicht bekommt), im Mittel 1,6e-6, maximal 1,4e-3.

**Unverändert:** alle Regeln, Werte, Varianten, Kalibrierung, Bootstrap, Seeds und Annahmekriterien aus der Vorab-Festlegung.
Es wurde nichts an Parametern gedreht. Die Zahlen des Schnelllaufs vor der Korrektur zählen nicht und werden nicht verwendet.
Ehrlich dazu: Ich habe sie gesehen (`rk_alle` hielt dort alle Regeln). Das Ergebnis des vollen Laufs gilt trotzdem nur als
Hinweis, bis ein Vorwärtstest vorliegt, genau wie in der Vorab-Festlegung steht.
