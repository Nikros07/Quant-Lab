# H-ID2 Paket B: rollende Forward-Optimierung (c), Plateau (e), genetisch USDJPY (f)
$s   = "C:\Users\spide\AppData\Local\Temp\claude\81bdbca1f75f52eb\fd8c6e7d-2582-491e-b8b4-e35ec2d76021\scratchpad\mt5"
$py  = "C:\Users\spide\AppData\Local\Programs\Python\Python311\python.exe"
$rep = "C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\E2545764F63985F1684C30ACC04A8B31"
$log = "$s\wfo_picks.log"
function Run($name, $sym, $mode, [string[]]$extra) {
    & $py "$s\make_ini.py" $name $sym $mode @extra | Out-Null
    & powershell -NoProfile -ExecutionPolicy Bypass -File "$s\run_mt5.ps1" -Ini "$s\ini\$name.ini" | Out-Null
}
$end = [datetime]"2026-11-01"
foreach ($cfg in @(@("EURUSD","eu","2019-01-01",14), @("USDJPY","jpy","2019-01-01",14), @("XAUUSD","xau","2023-01-01",6))) {
    $sym = $cfg[0]; $tag = $cfg[1]; $start = [datetime]$cfg[2]
    for ($k = 0; $k -lt $cfg[3]; $k++) {
        $isA = $start.AddMonths(6 * $k); $fwA = $isA.AddMonths(12); $fwB = $fwA.AddMonths(6)
        if ($fwB -gt $end) { $fwB = $end }
        $f = { param($d) $d.ToString("yyyy.MM.dd") }
        $nm = "wfo_${tag}_$k"
        if (Test-Path "C:\Users\spide\AppData\Roaming\MetaQuotes\Terminal\Common\Files\QL_$nm.csv") { continue }
        Run $nm $sym wfo @("T:FromDate=$(& $f $isA)", "T:ToDate=$(& $f $fwA)")
        $picks = (& $py "$s\wfo_pick.py" "$rep\QL_$nm" $log).Trim() -split ' '
        Run "${nm}_fw" $sym single (@("InpDumpTag=$nm", "T:FromDate=$(& $f $fwA)", "T:ToDate=$(& $f $fwB)") + $picks)
        Write-Output "$nm fertig $(Get-Date -Format HH:mm:ss) | $($picks -join ' ')"
    }
}
Run "nb_eu" EURUSD nb @("cand")
Write-Output "nb_eu fertig $(Get-Date -Format HH:mm:ss)"
Run "opt2_jpy" USDJPY opt2 @()
Write-Output "opt2_jpy fertig $(Get-Date -Format HH:mm:ss)"
