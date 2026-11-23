"""Erzeugt MT5-Tester-Konfigurationen (UTF-16) fuer IG_v6_EA (Kopie von make_ini.py).

Aufruf: python make_ini.py <name> <symbol> <mode> [key=value ...]
  mode: single | opt | coin
  Zusaetzliche key=value setzen Eingaben fest (z. B. InpAtrMult=2.0) oder
  Tester-Werte mit Praefix T: (z. B. T:FromDate=2026.03.01 T:Model=4).
"""
import sys
from pathlib import Path

OUT = Path(__file__).parent / "ini"

# Standardwerte des EA (Reihenfolge wie im Quelltext). (wert, start, schritt, stop)
DEFAULTS = [
    ("InpPreset", "0"), ("InpOwnStart", "09:30"), ("InpOwnEnd", "16:00"), ("InpOwnTz", "0"),
    ("InpOwnLunchA", "120"), ("InpOwnLunchB", "240"), ("InpUseLunch", "false"),
    ("InpOrMin", "30"), ("InpMinLeft", "180"), ("InpMaxHold", "240"), ("InpFlatBuf", "10"),
    ("InpEarlyList", ""), ("InpNoTrade", ""), ("InpSrvTz", "0"), ("InpSrvFixed", "2"),
    ("InpSigTf", "5"),
    ("InpNewsTz", "0"), ("InpNewsList", ""), ("InpDaily1On", "false"), ("InpDaily1", "830"),
    ("InpDaily2On", "false"), ("InpDaily2", "1000"), ("InpNewsBuf", "15"), ("InpNewsExit", "true"),
    ("InpEntry", "2"), ("InpBoFresh", "60"), ("InpPbMin", "30"), ("InpMaxExt", "2.0"),
    ("InpGridMin", "30"), ("InpNbDays", "14"), ("InpNbMult", "1.0"),
    ("InpHtfTf", "16385"), ("InpHtfLen", "50"), ("InpDayDir", "0"), ("InpFastMin", "45"),
    ("InpSlowMin", "105"), ("InpBaseTf", "15"), ("InpUseAdx", "false"), ("InpAdxThr", "20.0"),
    ("InpUseBias", "false"), ("InpVwapMode", "0"),
    ("InpAtrLen", "14"), ("InpStopMode", "0"), ("InpAtrMult", "1.5"), ("InpSwingMin", "60"),
    ("InpExitMode", "0"), ("InpRR", "2.0"), ("InpBeAt", "0.0"), ("InpCostPts", "0.0"),
    ("InpCommLot", "0.0"),
    ("InpAcct", "0.0"), ("InpRiskPct", "0.5"), ("InpDayStopPct", "1.0"), ("InpPropDayPct", "5.0"),
    ("InpMaxQty", "0.0"), ("InpMaxSig", "3"), ("InpMaxLoss", "2"),
    ("InpDdMode", "0"), ("InpDdAmt", "0.0"), ("InpDdLock", "true"), ("InpConsOn", "false"),
    ("InpConsPct", "50.0"),
    ("InpDirMode", "0"), ("InpCoinSeed", "0"), ("InpDumpTag", ""), ("InpMagic", "26110901"),
    ("InpWarmDays", "35"), ("InpShowInfo", "false"),
    # v6-Eingaben (Standard AUS, Reihenfolge wie im Quelltext)
    ("InpSweepMode", "0"), ("InpLvDay", "true"), ("InpLvAsia", "true"), ("InpLvLon", "true"),
    ("InpLvNy", "true"),
    ("InpVolOn", "false"), ("InpVolDays", "20"), ("InpVolMin", "1.0"),
    ("InpAdrOn", "false"), ("InpAdrDays", "20"), ("InpAdrFac", "1.0"),
    ("InpLvlRoomOn", "false"), ("InpLvlRoomFac", "1.0"),
]
STRINGS = {"InpOwnStart", "InpOwnEnd", "InpEarlyList", "InpNoTrade", "InpNewsList", "InpDumpTag"}

# Kandidat aus H-ID1-OPT2 (EURUSD London-Ausbruch), fest seit 2026-11-09
CAND = dict(InpAtrMult="2.0", InpRR="1.5", InpEntry="0", InpOrMin="15", InpPreset="1", InpDayDir="2",
            InpMinLeft="240", InpMaxHold="360", InpBoFresh="30", InpPbMin="15", InpMaxExt="3.0",
            InpNbMult="1.0", InpHtfLen="60", InpFastMin="60", InpSlowMin="90", InpUseAdx="false",
            InpAdxThr="20.0", InpUseBias="true", InpVwapMode="0", InpStopMode="1", InpExitMode="0",
            InpBeAt="0.0", InpMaxSig="2", InpUseLunch="false")

# H-ID2c rollende Forward-Optimierung: 3*3*2*2*2*4 = 288 je Fenster (enum laeuft ueber alle Werte)
GRID_WFO = {
    "InpPreset": ("0", "1", "2"), "InpEntry": ("0", "1", "2"), "InpOrMin": ("15", "15", "30"),
    "InpAtrMult": ("1.5", "0.5", "2.0"), "InpRR": ("1.5", "0.5", "2.0"), "InpDayDir": ("0", "1", "3"),
}
# H-ID2e Nachbarschaft um den Kandidaten (Plateau-Pruefung): 3*4*4*3*3*2 = 864
GRID_NB = {
    "InpAtrMult": ("1.5", "0.5", "2.5"), "InpRR": ("1.25", "0.25", "2.0"), "InpOrMin": ("10", "5", "25"),
    "InpMaxSig": ("1", "1", "3"), "InpMinLeft": ("180", "60", "300"), "InpStopMode": ("0", "1", "1"),
}

# Vorab festgelegtes Raster (HYPOTHESEN.md, H-ID1-OPT): start, schritt, stop
GRID = {
    "InpAtrMult": ("1.0", "0.5", "2.5"),
    "InpRR": ("1.5", "0.5", "3.0"),
    "InpEntry": ("0", "1", "2"),
    "InpOrMin": ("15", "15", "60"),
    "InpPreset": ("0", "2", "2"),   # 0 = US, 2 = London
    "InpDayDir": ("0", "3", "3"),   # 0 = laufend, 3 = aus
}
COIN = {"InpCoinSeed": ("1", "1", "100")}

# Breite Suche (H-ID1-OPT2, genetisch): fast alle Stellschrauben, feste Fakten bleiben fest
GRID2 = {
    "InpPreset": ("0", "2", "2"), "InpOrMin": ("15", "15", "60"),
    "InpMinLeft": ("120", "60", "240"), "InpMaxHold": ("120", "60", "360"),
    "InpEntry": ("0", "1", "3"), "InpBoFresh": ("30", "30", "90"), "InpPbMin": ("15", "15", "45"),
    "InpMaxExt": ("1.0", "1.0", "3.0"), "InpNbMult": ("0.8", "0.2", "1.4"),
    "InpHtfLen": ("20", "40", "100"), "InpDayDir": ("0", "1", "3"),
    "InpFastMin": ("30", "15", "60"), "InpSlowMin": ("90", "30", "150"),
    "InpUseAdx": ("false", "0", "true"), "InpAdxThr": ("15", "5", "30"),
    "InpUseBias": ("false", "0", "true"), "InpVwapMode": ("0", "1", "1"),
    "InpStopMode": ("0", "1", "1"), "InpAtrMult": ("1.0", "0.5", "3.0"),
    "InpExitMode": ("0", "1", "1"), "InpRR": ("1.0", "0.5", "3.0"), "InpBeAt": ("0.0", "0.5", "1.0"),
    "InpMaxSig": ("1", "1", "3"), "InpUseLunch": ("false", "0", "true"),
}


def line(key, val, rng=None):
    if key in STRINGS:
        return f"{key}={val}"
    if rng:
        return f"{key}={val}||{rng[0]}||{rng[1]}||{rng[2]}||Y"
    if val in ("true", "false"):
        return f"{key}={val}||false||0||true||N"
    return f"{key}={val}||{val}||1||{val}||N"


def build(name, symbol, mode, extra):
    tester = {
        "Expert": r"QuantLab\IG_v6_EA.ex5", "Symbol": symbol, "Period": "M5",
        "Optimization": {"single": "0", "opt2": "2", "scan": "3"}.get(mode, "1"), "Model": "1",
        "FromDate": "2024.11.01", "ToDate": "2026.11.01",
        "ForwardMode": "4" if mode in ("opt", "opt2", "nb") else "0", "ForwardDate": "2026.03.01",
        "Deposit": "100000", "Currency": "USD", "ProfitInPips": "0", "Leverage": "1:100",
        "ExecutionMode": "0", "OptimizationCriterion": "6", "Visual": "0",
        "UseLocal": "1", "UseRemote": "0", "UseCloud": "0",
        "Report": f"QL_{name}", "ReplaceReport": "1", "ShutdownTerminal": "1",
    }
    if mode not in ("opt", "opt2", "nb"):
        tester.pop("ForwardDate")
    inputs = dict(DEFAULTS)
    if "cand" in extra:
        inputs.update(CAND)
        extra = [e for e in extra if e != "cand"]
    for kv in extra:
        k, v = kv.split("=", 1)
        if k.startswith("T:"):
            tester[k[2:]] = v
        else:
            inputs[k] = v
    ranges = {"opt": GRID, "opt2": GRID2, "coin": COIN, "wfo": GRID_WFO, "nb": GRID_NB}.get(mode, {})
    if mode == "coin":
        inputs["InpDirMode"] = "1"
    rows = [f";QuantLab {name}: {symbol} {mode}", "[Tester]"]
    rows += [f"{k}={v}" for k, v in tester.items()]
    rows.append("[TesterInputs]")
    for k, _ in DEFAULTS:
        rows.append(line(k, inputs[k], ranges.get(k)))
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{name}.ini"
    path.write_text("\r\n".join(rows) + "\r\n", encoding="utf-16")
    print(path)


if __name__ == "__main__":
    # long = Einlage 1.000.000 USD, InpAcct=100000 (Risiko bleibt 500 USD je Trade)
    _args = sys.argv[1:]
    _extra = _args[3:]
    if "long" in _extra:
        _extra = ["T:Deposit=1000000", "InpAcct=100000.0"] + [e for e in _extra if e != "long"]
    build(_args[0], _args[1], _args[2], _extra)
