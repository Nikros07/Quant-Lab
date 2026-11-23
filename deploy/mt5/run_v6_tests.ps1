# H-ID3: Gesamtlauf parity -> is -> oos fuer IG_v6_EA. Haelt den PC wach, schreibt Log nach $PSScriptRoot\run_v6_tests.log.
# Bei PARITAET FEHLER wird gestoppt. Vorhandene CSVs werden uebersprungen (Fortsetzen moeglich).
Add-Type -Name P -Namespace W -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[W.P]::SetThreadExecutionState([uint32]"0x80000001") | Out-Null
$T   = $PSScriptRoot
$log = "$T\run_v6_tests.log"
$py  = "C:\Users\spide\AppData\Local\Programs\Python\Python311\python.exe"

function Log([string]$m) { Add-Content -Path $log -Value ("{0} {1}" -f (Get-Date -Format HH:mm:ss), $m) -Encoding UTF8 }

Log "START parity"
$out = & powershell -NoProfile -ExecutionPolicy Bypass -File "$T\run_v6.ps1" -Phase parity 2>&1
$out | ForEach-Object { Log $_ }
if (($out -join "`n") -notmatch 'PARITAET OK') { Log "STOPP: Paritaet nicht OK"; Log "ALLES FERTIG (gestoppt)"; exit 1 }

Log "START is"
& powershell -NoProfile -ExecutionPolicy Bypass -File "$T\run_v6.ps1" -Phase is 2>&1 | ForEach-Object { Log $_ }

Log "START oos"
& powershell -NoProfile -ExecutionPolicy Bypass -File "$T\run_v6.ps1" -Phase oos 2>&1 | ForEach-Object { Log $_ }

Log "ALLES FERTIG"
