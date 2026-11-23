# H-ID4: einmalige Neu-Optimierung USDJPY auf dem In-Sample-Fenster 2025-11-01 bis 2026-11-01
# (Raster GRID_WFO, 288 Laeufe, wie H-ID2c). Bester In-Sample-t -> wfo_picks.log und IG_USDJPY_HID4.set.
# Sieht KEINE Daten nach 2026-11-01. Lief am 2026-11-23 (HYPOTHESEN.md, H-ID4, Nachtrag).
$ErrorActionPreference = "Stop"
$d   = $PSScriptRoot
$py  = "C:\Users\spide\AppData\Local\Programs\Python\Python311\python.exe"
$rep = "C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\E2545764F63985F1684C30ACC04A8B31"
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[W.P]::SetThreadExecutionState([uint32]2147483649) | Out-Null   # PC wach halten, solange der Tester laeuft
$ini = (& $py "$d\make_ini.py" wfo_jpy_hid4 USDJPY wfo "T:FromDate=2025.11.01" "T:ToDate=2026.11.01").Trim()
& powershell -NoProfile -ExecutionPolicy Bypass -File "$d\run_mt5.ps1" -Ini $ini
$picks = (& $py "$d\wfo_pick.py" "$rep\QL_wfo_jpy_hid4" "$d\wfo_picks.log").Trim()
Write-Output "PICK $picks"
[W.P]::SetThreadExecutionState([uint32]2147483648) | Out-Null
