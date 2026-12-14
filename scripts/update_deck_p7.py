"""Deck-Update P7 (einmalig): neue Folie 16 "Gleicher Verlust, mehr Rendite?" nach der P6-Folie.

Alle Zahlen stammen aus results/SUMMARY_p7_risikogleich.md (nichts wird neu gerechnet).
Aufruf: .venv/Scripts/python.exe scripts/update_deck_p7.py
Nicht idempotent: vorher Quant-Lab_Performance_2026-12-12_vor-P7.pptx zurückkopieren, wenn erneut gelaufen werden soll.
"""
import copy
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
PPTX = ROOT / "docs" / "praesentation" / "Quant-Lab_Performance.pptx"


def set_para(sh, idx, text):
    runs = sh.text_frame.paragraphs[idx].runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def main():
    prs = Presentation(PPTX)
    src = list(prs.slides)[14]  # P6-Folie (Tabelle mit 6 Spalten)
    new = prs.slides.add_slide(src.slide_layout)
    for ph in list(new.placeholders):
        ph._element.getparent().remove(ph._element)
    for sh in src.shapes:
        new.shapes._spTree.append(copy.deepcopy(sh._element))
    tbl = [sh for sh in new.shapes if sh.has_table][0].table
    widths = [2400000, 1200000, 1100000, 1200000, 1100000, 1229600]
    for c, w in zip(tbl.columns, widths):
        c.width = w
    rows = [
        ["Vergleich, Zeitraum", "Gleicher größter Verlust", "Korb p. a.", "Vergleich p. a.", "Differenz", "Sharpe Korb / Vergl."],
        ["US mit Dividenden, 1991–2022", "−16,0 %", "8,06 %", "4,64 %", "+3,42 Pp.", "0,71 / 0,49"],
        ["S&P 500 Preis, 1991–2022", "−16,0 %", "8,06 %", "3,94 %", "+4,13 Pp.", "0,71 / 0,37"],
        ["MSCI World Preis, 1991–2022", "−16,0 %", "8,06 %", "3,16 %", "+4,90 Pp.", "0,71 / 0,26"],
        ["US mit Dividenden, 1991–2006", "−15,2 %", "10,77 %", "6,61 %", "+4,17 Pp.", "0,84 / 0,53"],
        ["US mit Dividenden, 2007–2022", "−16,0 %", "5,46 %", "3,36 %", "+2,10 Pp.", "0,58 / 0,47"],
    ]
    for r, vals in zip(tbl.rows, rows):
        for cell, v in zip(r.cells, vals):
            runs = cell.text_frame.paragraphs[0].runs
            runs[0].text = v
            for extra in runs[1:]:
                extra._r.getparent().remove(extra._r)
    for sh in new.shapes:
        if sh.has_text_frame and sh.shape_id == 2:
            set_para(sh, 0, "Gleicher Verlust: Korb vorn")
        if sh.has_text_frame and sh.shape_id == 4:
            set_para(sh, 0,
                     "P7, vorab festgelegt. Der Vergleich wird mit Anteil w im Markt und Rest Cash so skaliert, dass sein größter Verlust "
                     "dem des Korbs entspricht (Hauptsicht: w = 0,27). Alle 27 Zellen positiv, aber nur beschreibend: gleiche Daten wie die "
                     "Entwicklung, der größte Verlust hängt an einem Ereignis (meist 2008), keine Steuer. Kein Beleg, keine Anlageberatung.")
    lst = prs.slides._sldIdLst
    el = list(lst)[-1]
    lst.remove(el)
    lst.insert(15, el)
    prs.save(PPTX)
    print("gespeichert:", PPTX, "Folien:", len(prs.slides))


if __name__ == "__main__":
    main()
