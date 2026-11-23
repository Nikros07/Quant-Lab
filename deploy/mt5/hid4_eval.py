"""H-ID4: Auswertung des Vorwaertsfensters ab 2026-11-02 gegen die vorab festgelegten Regeln (HYPOTHESEN.md).

Aufruf: python hid4_eval.py <bis JJJJ.MM.TT> "<Pick-Eingaben>"
Liest die Trades QL_hid4_fw.csv (eval_trades.load) und den Muenzwurf-Bericht QL_hid4_coin.xml (eval_opt.read_rows,
100 Startwerte, InpDirMode=1, gleiche Eingaben, gleiches Fenster) und schreibt results/H-ID4_forward_<JJJJ-MM-TT>.txt.
Bewertet wird nur am Fensterende 2027-05-01. Davor ist jede Ausgabe ein Zwischenstand (nur beschreibend).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from eval_opt import read_rows  # noqa: E402
from eval_trades import load, stats  # noqa: E402

REP = Path(r"C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\E2545764F63985F1684C30ACC04A8B31")
RESULTS = Path(__file__).resolve().parents[2] / "results"
START, END = "2026.11.02", "2027.05.01"
MIN_T_TRADES = 30          # OnTester liefert den t-Wert erst ab 30 Trades


def main(to: str, picks: str) -> str:
    tr = load("hid4_fw") or []
    s = stats(tr)
    lines = [f"H-ID4 Vorwaertstest USDJPY (IG_v5_Full_EA, M5, 1-Minuten-OHLC), Fenster {START} bis {to}",
             f"Pick (fest seit 2026-11-23): {picks}",
             f"Trades {s['n']} | R/Trade {s['mean']:+.3f} | t {s['t']:+.2f} | Trefferquote "
             + (f"{s['win']:.0%}" if s['n'] else "-") + f" | Netto {s['net']:+.0f} USD | MaxDD {s['dd']:.1f} R"]
    coin = REP / "QL_hid4_coin.xml"
    if coin.exists():
        _, rows = read_rows(coin)
        better = sum(1 for r in rows if r.get("Profit", math.nan) < s["net"])
        txt = f"Muenzwurf ({len(rows)} Startwerte): Netto besser als {better} von {len(rows)}"
        if s["n"] >= MIN_T_TRADES and math.isfinite(s["t"]):
            better_t = sum(1 for r in rows if r.get("Custom", math.nan) < s["t"])
            txt += f" | t besser als {better_t} von {len(rows)}"
        else:
            txt += f" | t-Vergleich erst ab {MIN_T_TRADES} Trades"
        lines.append(txt)
    else:
        lines.append("Muenzwurf: Bericht QL_hid4_coin.xml fehlt")
    r1 = s["n"] >= 2 and s["mean"] >= 0.10
    r2 = s["n"] >= 2 and math.isfinite(s["t"]) and s["t"] >= 2.0
    final = to >= END
    lines.append(f"Regel 1 R/Trade >= 0,10: {'ja' if r1 else 'nein'} | Regel 2 t >= 2: {'ja' if r2 else 'nein'}")
    if final:
        lines.append("Status: ENDAUSWERTUNG - " + ("bestanden (nur fuer dieses Fenster)" if r1 and r2 else "verworfen"))
    else:
        lines.append(f"Status: Zwischenstand, nur beschreibend. Bewertung erst am {END}; Eingaben bleiben fest.")
    out = "\n".join(lines) + "\n"
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"H-ID4_forward_{to.replace('.', '-')}.txt").write_text(out, encoding="utf-8")
    return out


if __name__ == "__main__":
    print(main(sys.argv[1], sys.argv[2]), end="")
