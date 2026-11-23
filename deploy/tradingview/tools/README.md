# Pine-Compiler-Check (ohne TradingView-Konto)

1. `.venv/Scripts/python deploy/tradingview/tools/pine_send.py` (optional Dateinamen, sonst alle `*.pine` hier)
2. Im eingebauten Browser von Claude Code: `preview_start` mit Namen `pine-send` (Eintrag in `Desktop/.claude/launch.json`, Port 8767, liefert `tools/_send/` aus)
3. `browser_batch`: navigate `http://localhost:8767/send.html`, dann Schnipsel 1 und nach 4 s Schnipsel 2 aus `pine_check.js`
4. Server wieder stoppen (`preview_stop`)

Geprüft werden nur Syntax und Typen (TradingView-Endpunkt `translate_light`, Gast). Laufzeitfehler und Optik auf dem Chart zeigt nur TradingView selbst. `curl` ohne Browser bekommt 403 (nicht umgehen).
