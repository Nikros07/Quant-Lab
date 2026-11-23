param([Parameter(Mandatory=$true)][ValidateSet('parity','is','oos')][string]$Phase, [switch]$Force)
# H-ID3: Testlaeufe fuer IG_v6_EA. Reihenfolge: parity -> is -> oos. Regeln: docs/HYPOTHESEN.md, Block H-ID3.
# Vorhandene Trade-CSVs werden uebersprungen (Fortsetzen nach Abbruch). -Force rechnet alles neu
# (PFLICHT nach jedem neuen Kompilieren von IG_v6_EA).
Add-Type -Name P -Namespace W -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[W.P]::SetThreadExecutionState([uint32]"0x80000001") | Out-Null
$T   = $PSScriptRoot
$py  = "C:\Users\spide\AppData\Local\Programs\Python\Python311\python.exe"
$com = "C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\Common\Files"
$dat = "C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\E2545764F63985F1684C30ACC04A8B31"
# us5 (US500) entfernt: Tester haengt auf Tick-Warnungen 2017 (>20 Min je Lauf, 2 Versuche). Als fehlend gemeldet.
$syms = [ordered]@{ eu='EURUSD'; gbp='GBPUSD'; jpy='USDJPY'; aud='AUDUSD'; cad='USDCAD'; chf='USDCHF'; xau='XAUUSD' }
$vars = [ordered]@{ base=@(); f1s=@('InpSweepMode=2'); f1a=@('InpSweepMode=1'); f2=@('InpVolOn=true'); f3=@('InpAdrOn=true'); f4=@('InpLvlRoomOn=true') }
$IS  = @('T:FromDate=2015.01.01', 'T:ToDate=2022.01.01')
$OOS = @('T:FromDate=2022.01.01', 'T:ToDate=2026.11.01')
$t0 = Get-Date

function Run-Ini([string]$name) {
    & powershell -NoProfile -ExecutionPolicy Bypass -File "$T\run_mt5.ps1" -Ini "$T\ini\$name.ini" | Out-Null
}

# Einzeltest mit Trade-CSV. $tag = Name von ini, Bericht und CSV.
function Run-Single([string]$tag, [string]$sym, [string[]]$extra) {
    $csv = "$com\QL_$tag.csv"
    if ((Test-Path $csv) -and -not $Force) { Write-Output "${tag}: vorhanden, uebersprungen"; return }
    if (Test-Path $csv) { Remove-Item $csv -Confirm:$false }
    $a = @("$T\make_ini_v6.py", $tag, $sym, 'single', 'long', "InpDumpTag=$tag") + $extra
    & $py @a | Out-Null
    Run-Ini $tag
    $n = if (Test-Path $csv) { (Get-Content $csv | Measure-Object -Line).Lines - 1 } else { 'KEINE CSV' }
    Write-Output ("{0}: {1} Trades ({2:N0} s gesamt)" -f $tag, $n, ((Get-Date) - $t0).TotalSeconds)
}

if ($Phase -eq 'parity') {
    # v5 und v6 mit Standardwerten, Standard-Tester (100000 USD, 2024-11..2026-11): Trade-Listen muessen gleich sein
    foreach ($x in @(@('v6par_v5', 'make_ini.py'), @('v6par_v6', 'make_ini_v6.py'))) {
        $csv = "$com\QL_$($x[0]).csv"
        if (Test-Path $csv) { Remove-Item $csv -Confirm:$false }
        & $py "$T\$($x[1])" $x[0] EURUSD single "InpDumpTag=$($x[0])" | Out-Null
        Run-Ini $x[0]
    }
    & $py "$T\eval_trades.py" v6par_v5 v6par_v6
    $a = "$com\QL_v6par_v5.csv"; $b = "$com\QL_v6par_v6.csv"
    if ((Test-Path $a) -and (Test-Path $b) -and ((Get-FileHash $a).Hash -eq (Get-FileHash $b).Hash)) { Write-Output "PARITAET OK" }
    else { Write-Output "PARITAET FEHLER - nicht weiter testen" }
}

if ($Phase -eq 'is') {
    foreach ($v in $vars.Keys) { foreach ($s in $syms.Keys) { Run-Single "v6_is_${v}_$s" $syms[$s] ($vars[$v] + $IS) } }
    & $py "$T\eval_v6.py" is
    $combo = (Get-Content "$T\v6_combo.txt" -TotalCount 1).Trim()
    if ($combo -ne 'none') {
        foreach ($s in $syms.Keys) { Run-Single "v6_is_combo_$s" $syms[$s] ($combo.Split(' ') + $IS) }
    }
    & $py "$T\eval_v6.py" pick
}

if ($Phase -eq 'oos') {
    if (-not (Test-Path "$T\v6_pick.txt")) { Write-Output "v6_pick.txt fehlt - erst Phase is"; exit 1 }
    $pick = @((Get-Content "$T\v6_pick.txt")[1].Trim().Split(' ') | Where-Object { $_ })
    foreach ($s in $syms.Keys) { Run-Single "v6_oos_base_$s" $syms[$s] $OOS }
    foreach ($s in $syms.Keys) { Run-Single "v6_oos_pick_$s" $syms[$s] ($pick + $OOS) }
    foreach ($s in $syms.Keys) {
        $name = "v6_coin_$s"; $xml = "$dat\QL_$name.xml"
        if ((Test-Path $xml) -and -not $Force) { Write-Output "${name}: vorhanden, uebersprungen"; continue }
        if (Test-Path $xml) { Remove-Item $xml -Confirm:$false }
        $a = @("$T\make_ini_v6.py", $name, $syms[$s], 'coin', 'long') + $pick + $OOS
        & $py @a | Out-Null
        Run-Ini $name
        Write-Output ("{0}: {1} ({2:N0} s gesamt)" -f $name, $(if (Test-Path $xml) { 'fertig' } else { 'KEIN BERICHT' }), ((Get-Date) - $t0).TotalSeconds)
    }
    & $py "$T\eval_v6.py" oos
}
Write-Output ("Phase $Phase fertig nach {0:N0} s" -f ((Get-Date) - $t0).TotalSeconds)
