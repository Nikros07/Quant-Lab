// Hilfs-EA nur fuer die Mechanik-Pruefung: listet Symbole, bei denen ein Kauf abgelehnt werden koennte. Handelt nicht.
#property version "1.00"
int OnInit()
  {
   int n = SymbolsTotal(false);
   PrintFormat("PROBE total=%d", n);
   int shown = 0;
   for(int i = 0; i < n; i++)
     {
      string s = SymbolName(i, false);
      long tm = SymbolInfoInteger(s, SYMBOL_TRADE_MODE);
      long fm = SymbolInfoInteger(s, SYMBOL_FILLING_MODE);
      double lim = SymbolInfoDouble(s, SYMBOL_VOLUME_LIMIT);
      double vmax = SymbolInfoDouble(s, SYMBOL_VOLUME_MAX);
      bool odd = (tm == SYMBOL_TRADE_MODE_SHORTONLY || tm == SYMBOL_TRADE_MODE_CLOSEONLY || tm == SYMBOL_TRADE_MODE_DISABLED
                  || (fm & SYMBOL_FILLING_FOK) == 0 || lim > 0.0);
      if(odd && shown < 400)
        {
         PrintFormat("PROBE %s mode=%d fill=%d limit=%.2f vmax=%.2f calc=%d", s, (int)tm, (int)fm, lim, vmax, (int)SymbolInfoInteger(s, SYMBOL_TRADE_CALC_MODE));
         shown++;
        }
     }
   return INIT_FAILED;
  }
