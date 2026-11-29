// Hilfs-EA nur fuer die Mechanik-Pruefung (Kopie/Erweiterung von QL_ProbeSymbols). Liest nur Symboleigenschaften, handelt nicht.
// Findet: (S) Handelssitzung beginnt spaeter als Kurssitzung (Ablehnung erst, dann Erfolg), (F) Fuellmodus 0, (C) nur Schliessen.
#property version "2.00"
int OnInit()
  {
   int n = SymbolsTotal(false);
   PrintFormat("PROBE2 total=%d", n);
   int nS = 0, nF = 0, nC = 0;
   for(int i = 0; i < n; i++)
     {
      string s = SymbolName(i, false);
      long tm = SymbolInfoInteger(s, SYMBOL_TRADE_MODE);
      if(tm == SYMBOL_TRADE_MODE_DISABLED)
         continue;
      long fm = SymbolInfoInteger(s, SYMBOL_FILLING_MODE);
      double vmax = SymbolInfoDouble(s, SYMBOL_VOLUME_MAX);
      double vmin = SymbolInfoDouble(s, SYMBOL_VOLUME_MIN);
      if(vmax <= 0.0)
         continue;
      if(tm == SYMBOL_TRADE_MODE_CLOSEONLY && nC < 60)
        {
         nC++;
         PrintFormat("PROBE2 C %s mode=%d fill=%d vmin=%.3f vmax=%.2f", s, (int)tm, (int)fm, vmin, vmax);
        }
      if(tm == SYMBOL_TRADE_MODE_FULL && fm == 0 && nF < 60)
        {
         nF++;
         PrintFormat("PROBE2 F %s mode=%d fill=%d vmin=%.3f vmax=%.2f", s, (int)tm, (int)fm, vmin, vmax);
        }
      if(tm == SYMBOL_TRADE_MODE_FULL && nS < 150)
        {
         // erste Sitzung Montag bis Freitag: Handelssitzung beginnt spaeter als Kurssitzung?
         for(int d = 1; d <= 5; d++)
           {
            datetime qf, qt, tf, tt;
            if(!SymbolInfoSessionQuote(s, (ENUM_DAY_OF_WEEK)d, 0, qf, qt))
               continue;
            if(!SymbolInfoSessionTrade(s, (ENUM_DAY_OF_WEEK)d, 0, tf, tt))
               continue;
            long diff = (long)(tf - qf);
            if(diff > 0 && diff <= 3600)
              {
               nS++;
               PrintFormat("PROBE2 S %s day=%d quote=%s-%s trade=%s-%s diff=%d s vmin=%.3f vmax=%.2f fill=%d",
                           s, d, TimeToString(qf, TIME_MINUTES), TimeToString(qt, TIME_MINUTES),
                           TimeToString(tf, TIME_MINUTES), TimeToString(tt, TIME_MINUTES), (int)diff, vmin, vmax, (int)fm);
               break;
              }
           }
        }
     }
   PrintFormat("PROBE2 ende S=%d F=%d C=%d", nS, nF, nC);
   return INIT_FAILED;
  }
