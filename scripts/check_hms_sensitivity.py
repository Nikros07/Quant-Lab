"""H-MS1-Nachtrag (beschreibend): Kostenempfindlichkeit und EA-Universum. Keine Auswahl, kein Kandidat.

Aufruf: python scripts/check_hms_sensitivity.py   (braucht results/HMS_ms1_result.json)
"""
import json
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import pandas as pd

import check_hms_trendmix as h
from qlab import trendmix as tm

EA_DROP = ["IEF", "TLT", "DBA", "DBB", "DBC"]


def main():
    close, ex, rf = h.load_universe()
    res = json.loads((ROOT / "results" / "HMS_ms1_result.json").read_text(encoding="utf-8"))
    params = {"default": tm.DEFAULT_MS1, "ga_end": tm.Params(**{k: res["endparameter"][k] for k in tm.GENES})}
    rows = []
    for uni in ["voll_26", "ea_21"]:
        cols = [c for c in close.columns if uni == "voll_26" or c not in EA_DROP]
        u = tm.Universe(close[cols], ex[cols], {c: h.CLASSES[c] for c in cols}, rf)
        for markup in [0.0, 0.005, 0.01, 0.02]:
            costs = replace(tm.COSTS_MS1, carry_pa=markup)
            for name, p in params.items():
                r = tm.run(u, p, costs)["excess"]
                for win, a, b in [("2011-2022", "2011-01-01", "2022-12-31"), ("2000-2022", "2000-01-01", "2022-12-31")]:
                    s = h.summarize(h.sl(r, a, b), rf, False)
                    rows.append({"universum": uni, "aufschlag_pa": markup, "parameter": name, "fenster": win,
                                 **{k: round(v, 4) for k, v in s.items()}})
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "HMS_ms1_sensitivity.csv", index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
