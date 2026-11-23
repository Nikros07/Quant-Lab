# H-ID4 Vorwaertstest: fester Pick (Zeile QL_wfo_jpy_hid4 in wfo_picks.log) auf 2026-11-02 bis -To (Standard: heute).
# Laeuft den Tester zweimal (Strategie mit Trade-Liste, dann 100 Muenzwurf-Startwerte) und schreibt
# results\H-ID4_forward_<Datum>.txt. Zwischenstaende sind nur beschreibend; Bewertung erst am 2027-05-01.
# Aufruf: powershell -ExecutionPolicy Bypass -File deploy\mt5\hid4_forward.ps1 [-To 2026.12.31]
param([string]$To = (Get-Date -Format "yyyy.MM.dd"))
$ErrorActionPreference = "Stop"
$d  = $PSScriptRoot
$py = "C:\Users\spide\AppData\Local\Programs\Python\Python311\python.exe"
$line = Get-Content "$d\wfo_picks.log" | Where-Object { $_ -like "QL_wfo_jpy_hid4*" } | Select-Object -Last 1
if (-not $line) { throw "Kein H-ID4-Pick in wfo_picks.log - zuerst hid4_pick.ps1 laufen lassen" }
$pickTxt = ($line -split "`t")[-1].Trim()
$picks = $pickTxt -split ' '
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[W.P]::SetThreadExecutionState([uint32]2147483649) | Out-Null   # PC wach halten
$win = @("T:FromDate=2026.11.02", "T:ToDate=$To")
$ini = (& $py "$d\make_ini.py" hid4_fw USDJPY single (@("InpDumpTag=hid4_fw") + $win + $picks)).Trim()
& powershell -NoProfile -ExecutionPolicy Bypass -File "$d\run_mt5.ps1" -Ini $ini
$ini = (& $py "$d\make_ini.py" hid4_coin USDJPY coin ($win + $picks)).Trim()
& powershell -NoProfile -ExecutionPolicy Bypass -File "$d\run_mt5.ps1" -Ini $ini
& $py "$d\hid4_eval.py" $To $pickTxt
[W.P]::SetThreadExecutionState([uint32]2147483648) | Out-Null
