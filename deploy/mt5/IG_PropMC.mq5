//+------------------------------------------------------------------+
//| IG_PropMC.mq5 - Prop-Challenge-Simulation (Quant-Lab, H-ID2g)     |
//| Laeuft im Strategietester im Modus "Math calculations".           |
//| Zieht zufaellig ganze Handelstage aus einer Trade-CSV des          |
//| IG_v5_Full_EA (Common\Files\QL_<Name>.csv, Spalte R) und zaehlt,   |
//| wie oft eine Challenge bestanden wird. Ergebnis: Bestanden-% als   |
//| Optimierungs-Kriterium "Custom max".                               |
//+------------------------------------------------------------------+
#property copyright "Quant-Lab"
#property version   "1.00"

input string InpSrcTag   = "st0";   // Trade-CSV: Common\Files\QL_<Name>.csv
input double InpRiskPct  = 0.5;     // Risiko je Trade in der Challenge (% vom Start)
input bool   InpZeroEdge = false;   // Gegenprobe: Vorteil auf 0 setzen (Mittelwert abziehen)
input double InpTarget   = 10.0;    // Ziel (%)
input double InpMaxDD    = 10.0;    // Max. Verlust vom Startkapital (%)
input double InpDayDD    = 5.0;     // Max. Tagesverlust (%)
input int    InpMaxDays  = 250;     // Zeitlimit (Handelstage)
input int    InpPaths    = 20000;   // Anzahl Simulationen
input int    InpSeed     = 1;       // Zufalls-Startwert

double gR[];          // alle R-Werte, nach Tagen sortiert
int    gDayStart[];   // je Handelstag: erster Index in gR
int    gDayCount[];   // je Handelstag: Anzahl Trades (0 = Tag ohne Trade)
double gMeanR = 0.0;
ulong  gS = 88172645463325252;

ulong Rnd()
{
   gS ^= gS >> 12; gS ^= gS << 25; gS ^= gS >> 27;
   return gS * (ulong)2685821657736338717;
}
int RndInt(const int n) { return (int)(Rnd() % (ulong)n); }

datetime DayOf(const string ts) { return StringToTime(StringSubstr(ts, 0, 10)); }

bool LoadTrades()
{
   int fh = FileOpen("QL_" + InpSrcTag + ".csv", FILE_READ | FILE_CSV | FILE_ANSI | FILE_COMMON, ';');
   if(fh == INVALID_HANDLE) { Print("PropMC: CSV fehlt: QL_", InpSrcTag, ".csv"); return false; }
   string times[]; double rs[];
   int n = 0;
   for(int i = 0; i < 5; i++) FileReadString(fh);           // Kopfzeile: time;dir;net;R;volume
   while(!FileIsEnding(fh))
   {
      string t = FileReadString(fh);
      if(t == "") break;
      FileReadString(fh); FileReadString(fh);
      double r = StringToDouble(FileReadString(fh));
      FileReadString(fh);
      ArrayResize(times, n + 1); ArrayResize(rs, n + 1);
      times[n] = t; rs[n] = r; n++;
   }
   FileClose(fh);
   if(n < 10) { Print("PropMC: zu wenige Trades: ", n); return false; }
   // Handelstage (Mo-Fr) vom ersten bis zum letzten Trade, Tage ohne Trade zaehlen mit
   datetime d0 = DayOf(times[0]), d1 = DayOf(times[n - 1]);
   int days = 0, k = 0;
   ArrayResize(gR, n);
   double sum = 0.0;
   for(datetime d = d0; d <= d1; d += 86400)
   {
      MqlDateTime md; TimeToStruct(d, md);
      if(md.day_of_week == 0 || md.day_of_week == 6) continue;
      ArrayResize(gDayStart, days + 1); ArrayResize(gDayCount, days + 1);
      gDayStart[days] = k; gDayCount[days] = 0;
      // alle Trades bis einschliesslich Tag d (seltene Wochenend-Trades landen im naechsten Werktag)
      while(k < n && DayOf(times[k]) <= d)
      {
         gR[k] = rs[k]; sum += rs[k]; gDayCount[days]++;
         k++;
      }
      days++;
   }
   gMeanR = sum / n;
   PrintFormat("PropMC: %d Trades, %d Handelstage, Schnitt %.3f R", n, days, gMeanR);
   return true;
}

double OnTester()
{
   if(!LoadTrades()) return 0.0;
   gS = (ulong)(InpSeed * 7919 + 104729) * (ulong)0x9E3779B97F4A7C15 + 1;
   int days = ArraySize(gDayCount);
   double shift = InpZeroEdge ? gMeanR : 0.0;
   int pass = 0, fail = 0, timeout = 0;
   long passDaysSum = 0;
   for(int p = 0; p < InpPaths; p++)
   {
      double bal = 0.0;
      int res = 0;
      for(int d = 0; d < InpMaxDays && res == 0; d++)
      {
         int j = RndInt(days);
         double dayPnl = 0.0;
         for(int q = 0; q < gDayCount[j]; q++)
         {
            double pnl = (gR[gDayStart[j] + q] - shift) * InpRiskPct;
            bal += pnl; dayPnl += pnl;
            if(bal <= -InpMaxDD || dayPnl <= -InpDayDD) { res = -1; break; }
            if(bal >= InpTarget) { res = 1; passDaysSum += d + 1; break; }
         }
      }
      if(res == 1) pass++; else if(res == -1) fail++; else timeout++;
   }
   double pp = 100.0 * pass / InpPaths;
   PrintFormat("PropMC %s Risiko %.2f%% Vorteil0=%s: bestanden %.1f%%, gescheitert %.1f%%, Zeit um %.1f%%, Tage bis Ziel %.0f",
               InpSrcTag, InpRiskPct, InpZeroEdge ? "ja" : "nein", pp, 100.0 * fail / InpPaths,
               100.0 * timeout / InpPaths, pass > 0 ? (double)passDaysSum / pass : 0.0);
   int fh = FileOpen(StringFormat("QL_mc_%s_%.2f_%d.csv", InpSrcTag, InpRiskPct, InpZeroEdge ? 1 : 0),
                     FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_COMMON, ';');
   if(fh != INVALID_HANDLE)
   {
      FileWrite(fh, InpSrcTag, DoubleToString(InpRiskPct, 2), InpZeroEdge ? 1 : 0, DoubleToString(pp, 2),
                DoubleToString(100.0 * fail / InpPaths, 2), DoubleToString(100.0 * timeout / InpPaths, 2),
                DoubleToString(pass > 0 ? (double)passDaysSum / pass : 0.0, 1), DoubleToString(gMeanR, 4));
      FileClose(fh);
   }
   return pp;
}

int OnInit() { return INIT_SUCCEEDED; }
void OnTick() {}
