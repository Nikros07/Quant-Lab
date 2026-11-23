# Wartet auf Paket A, dann Paket B, Prop-Simulation (Math calculations) und Visual-Test.
# Haelt den PC per SetThreadExecutionState wach, solange dieses Skript laeuft (keine Systemeinstellung).
Add-Type -Name P -Namespace W -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[W.P]::SetThreadExecutionState([uint32]"0x80000001") | Out-Null
$s  = "C:\Users\spide\AppData\Local\Temp\claude\81bdbca1f75f52eb\fd8c6e7d-2582-491e-b8b4-e35ec2d76021\scratchpad\mt5"
$py = "C:\Users\spide\AppData\Local\Programs\Python\Python311\python.exe"
$oA = "C:\Users\spide\AppData\Local\Temp\claude\81bdbca1f75f52eb\fd8c6e7d-2582-491e-b8b4-e35ec2d76021\tasks\b3ro0ua0z.output"

& powershell -NoProfile -ExecutionPolicy Bypass -File "$s\run_batchB.ps1"

# Walk-forward-Trades je Symbol zu einer Datei zusammenfuegen (fuer die Prop-Simulation)
& $py -c @"
from pathlib import Path
c = Path(r'C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\Common\Files')
for t in ('eu', 'jpy', 'xau'):
    rows = []
    for f in sorted(c.glob(f'QL_wfo_{t}_*.csv')):
        if f.name.endswith('_all.csv'):
            continue
        rows += f.read_text(encoding='ascii').splitlines()[1:]
    rows.sort()
    (c / f'QL_wfo_{t}_all.csv').write_text('time;dir;net;R;volume\n' + '\n'.join(rows) + '\n', encoding='ascii')
    print(t, len(rows), 'Trades')
"@

# Prop-Challenge-Simulation im Modus "Math calculations" (Model=3)
foreach ($src in 'back_eu', 'st0', 'wfo_eu_all', 'wfo_jpy_all') {
    $ini = "$s\ini\mc_$src.ini"
    @"
;QuantLab Prop-Simulation $src
[Tester]
Expert=QuantLab\IG_PropMC.ex5
Symbol=EURUSD
Period=M5
Optimization=1
Model=3
FromDate=2026.01.01
ToDate=2026.01.02
ForwardMode=0
Deposit=100000
Currency=USD
Leverage=1:100
OptimizationCriterion=6
Report=QL_mc_$src
ReplaceReport=1
ShutdownTerminal=1
UseLocal=1
UseRemote=0
UseCloud=0
[TesterInputs]
InpSrcTag=$src
InpRiskPct=0.5||0.25||0.25||2.0||Y
InpZeroEdge=false||false||0||true||Y
InpTarget=10.0||10.0||1||10.0||N
InpMaxDD=10.0||10.0||1||10.0||N
InpDayDD=5.0||5.0||1||5.0||N
InpMaxDays=250||250||1||250||N
InpPaths=20000||20000||1||20000||N
InpSeed=1||1||1||1||N
"@ | Out-File -FilePath $ini -Encoding Unicode
    & powershell -NoProfile -ExecutionPolicy Bypass -File "$s\run_mt5.ps1" -Ini $ini | Out-Null
    Write-Output "mc_$src fertig $(Get-Date -Format HH:mm:ss)"
}

# Visueller Einzeltest (bleibt offen): Kandidat EURUSD, Oktober 2026
& $py "$s\make_ini.py" visual EURUSD single cand "T:FromDate=2026.10.01" "T:ToDate=2026.10.31" "T:Visual=1" "T:ShutdownTerminal=0" "InpShowInfo=true" | Out-Null
Start-Process -FilePath "C:\Users\spide\AppData\Roaming\MetaTrader 5\terminal64.exe" -ArgumentList "/config:`"$s\ini\visual.ini`""
Write-Output "ALLES FERTIG $(Get-Date -Format HH:mm:ss)"
