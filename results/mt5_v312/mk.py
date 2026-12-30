import sys
# mk.py name expert (v3.12: dazu Modell als 8. Argument)  name expert symbol from to deposit fixedlots [key=val ...]
name, expert, sym, fr, to, dep, lots, model = sys.argv[1:9]
extra = dict(kv.split("=",1) for kv in sys.argv[9:])
inp = {"InpSymbol":"","InpMaMonths":"12","InpExposure":"1.0","InpFixedLots":lots,"InpMagic":"20261013","InpSlippage":"30",
"InpTradingOn":"true","InpLogCsv":"true","InpUseVol":"false","InpTargetVol":"15.0","InpMaxLev":"1.0","InpUseTrail":"false",
"InpTrailMode":"1","InpTrailMult":"2.0","InpUseRR":"false","InpRR":"3.0","InpStopMode":"0","InpPivotK":"10","InpZoneBuf":"0.5",
"InpZoneLookback":"120","InpDrawZones":"false"}
inp.update(extra)
rows=[f";Mechaniktest {name}","[Tester]",f"Expert=QuantLab\\{expert}",f"Symbol={sym}","Period=D1",f"Model={model}",f"FromDate={fr}",f"ToDate={to}",
"ForwardMode=0",f"Deposit={dep}","Currency=USD","Leverage=1:100","ExecutionMode=0","Optimization=0",f"Report=QLMech_{name}","ReplaceReport=1","ShutdownTerminal=1","Visual=0","[TesterInputs]"]
for k,v in inp.items():
    if k=="InpSymbol": rows.append(f"{k}={v}")
    elif v in("true","false"): rows.append(f"{k}={v}||false||0||true||N")
    else: rows.append(f"{k}={v}||{v}||1||{v}||N")
open(f"{name}.ini","w",encoding="utf-16").write("\r\n".join(rows)+"\r\n")
