"""Deck-Update 2026-12-12 (einmalig): Datum, P5-Zahlen, DSR, EA v3.12, neue Folie P6.

Alle Zahlen stammen aus results/SUMMARY_p5_dd_perzentile.md, results/SUMMARY_p6_exposure_dd.md,
results/SUMMARY_basket_dsr_pbo.md und docs/FREIGABE-CHECKLISTE.md. Nichts wird neu gerechnet.
Aufruf: .venv/Scripts/python.exe scripts/update_deck_2026_12_12.py
"""
import copy
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData

ROOT = Path(__file__).resolve().parents[1]
PPTX = ROOT / "docs" / "praesentation" / "Quant-Lab_Performance.pptx"


def shape(slide, sid):
    for sh in slide.shapes:
        if sh.shape_id == sid:
            return sh
    raise KeyError(sid)


def set_para(sh, idx, text):
    """Text eines Absatzes ersetzen, Format des ersten Runs bleibt."""
    runs = sh.text_frame.paragraphs[idx].runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def add_para_like(sh, src_idx, text):
    src = sh.text_frame.paragraphs[src_idx]._p
    new = copy.deepcopy(src)
    src.getparent().append(new)
    n = len(sh.text_frame.paragraphs) - 1
    set_para(sh, n, text)


def main():
    prs = Presentation(PPTX)
    s = list(prs.slides)

    # Folie 1: Stand
    set_para(shape(s[0], 4), 0, "Quant-Lab · Stand 2026-12-12 · Stichprobe 1991–2022 · Nur Demokonto, keine Anlageberatung")

    # Folie 2: P5-Bootstrap statt alter 2 000-Ziehungen-Zahl
    set_para(shape(s[1], 15), 1,
             "Erwartet werden eher −21 % (Bootstrap-Median) bis −31 % (5-%-Fall) als der historische Wert von −16 %.")

    # Folie 14: P5 (10 000 Pfade), Diagramm nachziehen
    set_para(shape(s[13], 4), 1,
             "Bootstrap mit 10 000 Pfaden (P5, volle Länge): Median −21,2 %, in 5 % der Fälle schlechter als −31,5 %, "
             "in 1 % schlechter als −37,8 %. Mit mittlerer Blocklänge 63 Tage: −20,5 %, −30,1 %, −35,2 %. "
             "In 55–59 % der Pfade fällt der Verlust unter −20 %.")
    for sh in s[13].shapes:
        if sh.has_chart:
            cd = CategoryChartData()
            cd.categories = ["Historisch (korrigiert)", "Historisch (alte Messung)", "Median (Bootstrap)",
                             "5-%-Fall (Bootstrap)", "S&P 500 historisch"]
            cd.add_series("Größter Verlust", [16.0, 14.75, 21.15, 31.46, 56.78])
            sh.chart.replace_data(cd)

    # Folie 16: DSR statt "kein Deflated Sharpe"
    set_para(shape(s[15], 5), 0,
             "Regel und Auswertung nutzen dieselben Jahre. Etwa 144 gezählte Versuche auf denselben Daten; "
             "Deflated Sharpe des Korbs 0,77 (vorsichtige Varianz): nicht bestanden.")

    # Folie 17: EA v3.12, Stand Phase 6/7, DSR
    nb = shape(s[16], 8)
    add_para_like(nb, 1, "Statistische Absicherung (Tor 6.8): Deflated Sharpe 0,77, nicht bestanden. Der Renditevorteil bleibt unbelegt.")
    ns = shape(s[16], 11)
    set_para(ns, 0, "Demo mit EA v3.12 im MetaTrader (nicht gestartet), Pine auf dem Chart prüfen.")
    add_para_like(ns, 1, "Offen für Nick: Entscheidungsbogen (Startkapital, Broker, Not-Aus).")

    # Neue Folie 15: P6, Kopie von Folie 9 (Tabelle + Beschriftung)
    src = s[8]
    new = prs.slides.add_slide(src.slide_layout)
    for ph in list(new.placeholders):
        ph._element.getparent().remove(ph._element)
    for sh in src.shapes:
        new.shapes._spTree.append(copy.deepcopy(sh._element))
    t_shape = [sh for sh in new.shapes if sh.has_table][0]
    tbl = t_shape.table
    # Zeilen 7..10 entfernen -> Kopf + 5 Datenzeilen
    for r in list(tbl._tbl.tr_lst)[6:]:
        tbl._tbl.remove(r)
    widths = [1900000, 1250000, 1250000, 1250000, 1350000, 1229600]
    for c, w in zip(tbl.columns, widths):
        c.width = w
    rows = [
        ["Anteil im Markt f", "p95, 10 Jahre", "p99, 10 Jahre", "Anteil < −20 %", "Median-Rendite p. a.", "Hist. größter Verlust"],
        ["f = 1,0 (voll)", "−26,4 %", "−32,2 %", "22,9 %", "8,0 %", "−16,0 %"],
        ["f = 0,8", "−21,6 %", "−26,6 %", "8,3 %", "6,4 %", "−12,9 %"],
        ["f = 0,7", "−19,1 %", "−23,7 %", "3,7 %", "5,6 %", "−11,4 %"],
        ["f = 0,6", "−16,6 %", "−20,6 %", "1,3 %", "4,8 %", "−9,8 %"],
        ["f = 0,5", "−14,0 %", "−17,5 %", "0,3 %", "4,0 %", "−8,2 %"],
    ]
    for r, vals in zip(tbl.rows, rows):
        for cell, v in zip(r.cells, vals):
            runs = cell.text_frame.paragraphs[0].runs
            runs[0].text = v
            for extra in runs[1:]:
                extra._r.getparent().remove(extra._r)
    for sh in new.shapes:
        if sh.has_text_frame and sh.shape_id == 2:
            set_para(sh, 0, "Weniger Exposure: kleinerer Verlust")
        if sh.has_text_frame and sh.shape_id == 4:
            set_para(sh, 0,
                     "P6, vorab festgelegt. Anteil f der Strategie im Markt, Rest Cash ohne Zins (vorsichtig). 10 000 Bootstrap-Pfade, "
                     "10 Jahre, mittlere Blocklänge 21 Tage (bei 63 Tagen: p95 bei f = 0,7 −18,4 %). "
                     "Beschreibung, keine Empfehlung, keine Anlageberatung. Daten 1991–2022, vor Steuern.")
    # Folie an Position 15 verschieben
    lst = prs.slides._sldIdLst
    ids = list(lst)
    el = ids[-1]
    lst.remove(el)
    lst.insert(14, el)
    prs.save(PPTX)
    print("gespeichert:", PPTX, "Folien:", len(prs.slides))


if __name__ == "__main__":
    main()
