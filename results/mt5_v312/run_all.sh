#!/bin/bash
# run_all.sh: je Lauf ini bauen, MT5 starten (run_mt5.ps1), Log-Zuwachs sichern
cd /c/Users/spide/Desktop/Projekte/Quant-Lab/results/mt5_v312
PY=/c/Users/spide/Desktop/Projekte/Quant-Lab/.venv/Scripts/python.exe
LOG=/c/Users/spide/AppData/Roaming/MetaQuotes/Terminal/E2545764F63985F1684C30ACC04A8B31/Tester/logs/20261130.log
INIDIR='C:\Users\spide\Desktop\Projekte\Quant-Lab\results\mt5_v312'
run() { # name expert from to model extra...
  n=$1; e=$2; f=$3; t=$4; m=$5; shift 5
  $PY mk.py $n $e US500 $f $t 10000 0.0 $m "$@"
  s=$(stat -c %s "$LOG")
  powershell -NoProfile -ExecutionPolicy Bypass -File 'C:\Users\spide\Desktop\Projekte\Quant-Lab\deploy\mt5\run_mt5.ps1' -Ini "$INIDIR\\$n.ini"
  tail -c +$((s+1)) "$LOG" > _full_$n.log
  echo "done $n $(date +%H:%M)"
}
for spec in "$@"; do eval run $spec; done
