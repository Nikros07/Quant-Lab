// Hilfs-EA nur fuer die Mechanik-Pruefung v3.11. Liest nur Symboleigenschaften, handelt nicht.
// Sucht Symbole mit Lot-Schritt < 0.01 (Frage E) und nennt Stop-Level/Lots von US500 (Fragen B/C).
#property version "1.00"
int OnInit()
  {
   int n = SymbolsTotal(false), k = 0;
   PrintFormat("PROBE3 total=%d", n);
   for(int i = 0; i < n; i++)
     {
      string s = SymbolName(i, false);
      if(SymbolInfoInteger(s, SYMBOL_TRADE_MODE) != SYMBOL_TRADE_MODE_FULL)
         continue;
      double st = SymbolInfoDouble(s, SYMBOL_VOLUME_STEP);
      double vmax = SymbolInfoDouble(s, SYMBOL_VOLUME_MAX);
      if(st > 0.0 && st < 0.0099 && vmax > 0.0 && k < 80)
        {
         k++;
         PrintFormat("PROBE3 STEP %s step=%.5f vmin=%.5f vmax=%.2f fill=%d", s, st, SymbolInfoDouble(s, SYMBOL_VOLUME_MIN), vmax, (int)SymbolInfoInteger(s, SYMBOL_FILLING_MODE));
        }
     }
   string u = "US500";
   PrintFormat("PROBE3 US500 stopslevel=%d freeze=%d point=%.5f digits=%d step=%.5f vmin=%.5f",
               (int)SymbolInfoInteger(u, SYMBOL_TRADE_STOPS_LEVEL), (int)SymbolInfoInteger(u, SYMBOL_TRADE_FREEZE_LEVEL),
               SymbolInfoDouble(u, SYMBOL_POINT), (int)SymbolInfoInteger(u, SYMBOL_DIGITS),
               SymbolInfoDouble(u, SYMBOL_VOLUME_STEP), SymbolInfoDouble(u, SYMBOL_VOLUME_MIN));
   PrintFormat("PROBE3 ende STEP=%d", k);
   return(INIT_SUCCEEDED);
  }
void OnTick() {}
