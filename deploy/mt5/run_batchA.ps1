# H-ID2 Paket A: Rueckwaerts-Test, Muenzwurf, andere Maerkte, Stress, Market Scanner
$s  = "C:\Users\spide\AppData\Local\Temp\claude\81bdbca1f75f52eb\fd8c6e7d-2582-491e-b8b4-e35ec2d76021\scratchpad\mt5"
$py = "C:\Users\spide\AppData\Local\Programs\Python\Python311\python.exe"
function Run($name, $sym, $mode, [string[]]$extra) {
    & $py "$s\make_ini.py" $name $sym $mode @extra | Out-Null
    & powershell -NoProfile -ExecutionPolicy Bypass -File "$s\run_mt5.ps1" -Ini "$s\ini\$name.ini" | Out-Null
    Write-Output "$name fertig $(Get-Date -Format HH:mm:ss)"
}
Run "back_eu"      EURUSD single @("cand", "InpDumpTag=back_eu", "T:FromDate=2019.01.01", "T:ToDate=2024.11.01")
Run "coin_back_eu" EURUSD coin   @("cand", "T:FromDate=2019.01.01", "T:ToDate=2024.11.01")
Run "cand_jpy"     USDJPY single @("cand", "InpDumpTag=cand_jpy", "T:FromDate=2019.01.01", "T:ToDate=2026.11.01")
Run "cand_xau"     XAUUSD single @("cand", "InpDumpTag=cand_xau", "T:FromDate=2021.01.01", "T:ToDate=2026.11.01")
foreach ($dl in @(@("0","st0"), @("-1","strnd"), @("500","st500"), @("2000","st2000"))) {
    Run $dl[1] EURUSD single @("cand", "InpDumpTag=$($dl[1])", "T:FromDate=2026.03.01", "T:Model=4", "T:ExecutionMode=$($dl[0])")
}
Run "scan" EURUSD scan @("cand")
