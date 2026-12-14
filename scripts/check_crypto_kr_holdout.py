"""H-KR3-HO: einmaliger Holdout-Test der Regel ens_voltarget_btc (Kriterien vorab in docs/HYPOTHESEN.md).

Öffnet den Holdout ab 2023-01-01 (Protokoll in results/holdout_log.json). Regel unverändert aus check_crypto_kr.py.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("kr", ROOT / "scripts" / "check_crypto_kr.py")
kr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kr)
from qlab import metrics  # noqa: E402


def main():
    log = ROOT / "results" / "holdout_log.json"
    entries = json.loads(log.read_text()) if log.exists() else []
    entries.append({"opened_at": time.strftime("%Y-%m-%d %H:%M:%S"), "ids": "H-KR3-HO ens_voltarget_btc", "exec": "close_next"})
    log.write_text(json.dumps(entries, indent=2))
    print(f"[holdout] Öffnung #{len(entries)} protokolliert")

    raw = kr.load_coin("btc", refresh=True) if False else None
    import requests
    r = requests.get(kr.CM_URL.format(coin="btc"), timeout=120); r.raise_for_status()
    p = kr.CACHE / "btc_holdout.csv"; p.write_bytes(r.content)
    df = pd.read_csv(p, usecols=["time", "PriceUSD", "CapMVRVCur", "CapMrktCurUSD"], parse_dates=["time"]).set_index("time").sort_index()
    idx = pd.date_range(df.index.min(), df.index[df.PriceUSD.notna()].max(), freq="D")
    close = pd.DataFrame({"btc": df["PriceUSD"].reindex(idx)}).where(lambda x: x > 0)
    panel = kr.KRPanel(close, pd.DataFrame({"btc": df["CapMVRVCur"].reindex(idx)}), pd.DataFrame({"btc": df["CapMrktCurUSD"].reindex(idx)}))
    rf = kr.rf_calendar(idx)
    win = ("2023-01-01", str(idx[-1].date()))
    print("Fenster", win)
    rules = {"regel": lambda q: kr.w_ens_voltarget(q, ("btc",)), "R1_BH": lambda q: kr.w_buyhold(q, ("btc",)),
             "R2_Ens": lambda q: kr.w_ensemble(q, ("btc",))}
    out = {}
    for nm, fn in rules.items():
        for bps in (kr.BASE_BPS, kr.STRESS_BPS):
            res = kr.backtest(panel, fn(panel), win, bps=bps, rf=rf)
            out[(nm, bps)] = metrics.summarize(res.ret, res.rf, res.turnover, res.cost, exposure=res.gross_exposure)
    rows = [dict(regel=n, bps=b, cagr=s["cagr"], vol=s["vol"], sharpe=s["sharpe"], max_dd=s["max_dd"],
                 investiert=s.get("avg_gross"), jahre=s["years"]) for (n, b), s in out.items()]
    tab = pd.DataFrame(rows); print(tab.to_string(index=False)); tab.to_csv(ROOT / "results" / "HKR3_holdout.csv", index=False)
    a, r1, r2 = out[("regel", 20.0)], out[("R1_BH", 20.0)], out[("R2_Ens", 20.0)]
    c1 = a["max_dd"] - r1["max_dd"] >= 0.20
    c2 = a["sharpe"] >= r2["sharpe"]
    c3 = out[("regel", 50.0)]["sharpe"] > out[("R1_BH", 50.0)]["sharpe"]
    print(f"(1) MaxDD-Vorteil >= 20 Pp: {c1} ({a['max_dd']-r1['max_dd']:+.1%}); (2) Sharpe >= R2: {c2} "
          f"({a['sharpe']:.2f} vs {r2['sharpe']:.2f}); (3) 50 bp > B&H: {c3}")
    print("URTEIL:", "bestanden" if (c1 and c2 and c3) else "verworfen (als Vorteil)")


if __name__ == "__main__":
    main()
