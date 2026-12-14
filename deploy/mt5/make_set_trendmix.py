"""Erzeugt TrendMix_MS_*.set (UTF-16LE wie MT5) aus results/HMS_ms1_result.json.

Aufruf: python deploy/mt5/make_set_trendmix.py
Schreibt zwei Dateien: GA-Endparameter und Lehrbuch-Default (bewertet wird laut H-MS1, was im Test besser war).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SYMBOLS = "US500,USTEC,US30,DE40,UK100,FRA40,JP225,HK50,AUS200,EU50,EURUSD,GBPUSD,USDJPY,AUDUSD,USDCAD,USDCHF,NZDUSD,XAUUSD,XAGUSD,USOIL,NATGAS"
CLASSES = "E,E,E,E,E,E,E,E,E,E,F,F,F,F,F,F,F,C,C,C,C"
DEFAULT = {"lb_a": 6, "lb_b": 12, "w_xs": 0.0, "vol_hl": 40, "port_vol": 0.10, "max_gross": 2.0, "short_eq": 1,
           "rebal": 21, "cw": 1}


def set_text(p: dict, title: str) -> str:
    rows = [f"; {title}",
            f"InpSymbols={SYMBOLS}", f"InpClasses={CLASSES}", "InpSuffix=",
            f"InpLbA={p['lb_a']}", f"InpLbB={p['lb_b']}", f"InpWxs={p['w_xs']}", f"InpVolHL={p['vol_hl']}",
            f"InpPortVol={p['port_vol'] * 100:.1f}", f"InpMaxGross={p['max_gross']}",
            f"InpShortEq={'true' if p['short_eq'] else 'false'}", f"InpRebal={p['rebal']}",
            f"InpClassRisk={'true' if p['cw'] else 'false'}", "InpCovSpan=120", "InpCapitalPct=100.0",
            "InpMagic=20261130", "InpSlippage=50", "InpTradingOn=true", "InpLogCsv=true", "InpRebalNow=false"]
    return "\r\n".join(rows) + "\r\n"


def main():
    res = json.loads((ROOT / "results" / "HMS_ms1_result.json").read_text(encoding="utf-8"))
    out = ROOT / "deploy" / "mt5"
    for name, p, title in [("TrendMix_MS_GA.set", res["endparameter"], "TrendMix MS v1.00 - GA-Endlauf 2000-2022 (H-MS1), nur Demo"),
                           ("TrendMix_MS_Default.set", DEFAULT, "TrendMix MS v1.00 - Lehrbuch-Default (H-MS1), nur Demo")]:
        (out / name).write_bytes(b"\xff\xfe" + set_text(p, title).encode("utf-16-le"))
        print("geschrieben:", out / name)


if __name__ == "__main__":
    main()
