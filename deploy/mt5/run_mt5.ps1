param([Parameter(Mandatory=$true)][string]$Ini)
# Startet MT5 mit einer Tester-Konfiguration und wartet, bis der Tester fertig ist
# (ShutdownTerminal=1 schliesst MT5 danach). Ein laufendes MT5 wird vorher normal geschlossen.
$term = "C:\Users\spide\AppData\Roaming\MetaTrader 5\terminal64.exe"
$p = Get-Process terminal64 -ErrorAction SilentlyContinue
if ($p) {
    foreach ($x in $p) { $x.CloseMainWindow() | Out-Null }
    foreach ($x in $p) { if (-not $x.WaitForExit(60000)) { Write-Output "MT5 schliesst nicht - Abbruch"; exit 1 } }
    Start-Sleep -Seconds 2
}
$t0 = Get-Date
$proc = Start-Process -FilePath $term -ArgumentList "/config:`"$Ini`"" -PassThru
$proc.WaitForExit()
Write-Output ("fertig nach {0:N0} s" -f ((Get-Date) - $t0).TotalSeconds)
