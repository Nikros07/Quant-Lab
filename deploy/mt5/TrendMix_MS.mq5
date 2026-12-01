//+------------------------------------------------------------------+
//|                                                  TrendMix_MS.mq5 |
//|  Quant-Lab H-MS1: Multi-Symbol-Trend-Mix (D1, langfristig)        |
//|                                                                  |
//|  Ein EA auf EINEM Chart handelt den ganzen Korb:                  |
//|   - Signal je Symbol: Mittel aus sign(Rendite lb_a Monate) und    |
//|     sign(Rendite lb_b Monate), optional gemischt mit dem Rang     |
//|     innerhalb der Anlageklasse (w_xs).                            |
//|   - Größe: Risikobudget je Klasse (oder je Symbol) / eigene Vol.  |
//|   - Portfolio auf Ziel-Volatilität skaliert (EWMA-Kovarianz),     |
//|     Brutto-Hebel gedeckelt.                                       |
//|   - Rebalancing am ersten D1-Bar der Woche (5) oder des Monats    |
//|     (21), Entscheidung auf dem abgeschlossenen Vortages-Bar.      |
//|                                                                  |
//|  Python-Referenz: qlab/trendmix.py (target_weights). Abweichung:  |
//|  Backtest führt zum Schluss t+1 aus, der EA zur Eröffnung t+1.    |
//|                                                                  |
//|  NUR DEMOKONTO. Auf Echtgeld-Konten verweigert der EA den Handel. |
//|  Keine Anlageberatung. H-MS1-Ergebnis: docs/HYPOTHESEN.md.        |
//+------------------------------------------------------------------+
#property copyright "Quant-Lab"
#property version   "1.00"

#include <Trade/Trade.mqh>

//--- Korb (Komma-getrennt, gleiche Länge). Klassen: E=Index, F=FX, B=Anleihe, C=Rohstoff/Metall
input string InpSymbols   = "US500,USTEC,US30,DE40,UK100,FRA40,JP225,HK50,AUS200,EU50,EURUSD,GBPUSD,USDJPY,AUDUSD,USDCAD,USDCHF,NZDUSD,XAUUSD,XAGUSD,USOIL,NATGAS";
input string InpClasses   = "E,E,E,E,E,E,E,E,E,E,F,F,F,F,F,F,F,C,C,C,C";
input string InpSuffix    = "";        // Broker-Suffix, z. B. ".cash" oder "m"
//--- Strategie-Parameter (Werte aus der .set-Datei, GA-Endlauf 2000-2022)
input int    InpLbA       = 6;         // Rückblick A in Monaten (21 Handelstage je Monat)
input int    InpLbB       = 12;        // Rückblick B in Monaten
input double InpWxs       = 0.0;       // Anteil Querschnitts-Rang (0 = nur Zeitreihen-Momentum)
input int    InpVolHL     = 40;        // Halbwertszeit der Symbol-Vol (Tage)
input double InpPortVol   = 10.0;      // Ziel-Volatilität des Korbs in % p. a.
input double InpMaxGross  = 2.0;       // Höchster Brutto-Nominalwert / Kontostand
input bool   InpShortEq   = true;      // Indizes dürfen short
input int    InpRebal     = 21;        // 5 = wöchentlich, 21 = monatlich
input bool   InpClassRisk = true;      // true = gleiches Risiko je Klasse, false = je Symbol
input int    InpCovSpan   = 120;       // Spanne der EWMA-Kovarianz (Tage)
//--- Betrieb
input double InpCapitalPct = 100.0;    // Anteil des Kontostands, der als Kapital gilt (%)
input long   InpMagic     = 20261130;
input int    InpSlippage  = 50;        // Punkte
input bool   InpTradingOn = true;      // false = nur Zielgewichte ins Journal/CSV
input bool   InpLogCsv    = true;
input bool   InpRebalNow  = false;     // beim Start sofort einmal rebalancieren (Test)

#define MONTH_BARS 21
#define TD 252.0

CTrade   g_trade;
string   g_sym[];
int      g_cls[];          // 0=E,1=F,2=B,3=C
int      g_n = 0;
datetime g_lastBar = 0;
bool     g_pending = false; // Rebalancing fällig, noch nicht vollständig ausgeführt
int      g_tries = 0;

double NormalizeVolume(string sym, double v)
{
   double step = SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP);
   double vmax = SymbolInfoDouble(sym, SYMBOL_VOLUME_MAX);
   v = MathFloor(v / step + 1e-9) * step;
   return MathMin(v, vmax);
}

double Sgn(double x) { return (x > 0) ? 1.0 : ((x < 0) ? -1.0 : 0.0); }

//+------------------------------------------------------------------+
int ClassId(string c)
{
   StringTrimLeft(c); StringTrimRight(c); StringToUpper(c);
   if(c == "E") return 0;
   if(c == "F") return 1;
   if(c == "B") return 2;
   if(c == "C") return 3;
   return -1;
}

//+------------------------------------------------------------------+
int OnInit()
{
   string s[], c[];
   int ns = StringSplit(InpSymbols, ',', s);
   int nc = StringSplit(InpClasses, ',', c);
   if(ns <= 0 || ns != nc)
   {
      Print("TrendMix: InpSymbols und InpClasses brauchen gleich viele Einträge (", ns, " vs ", nc, ")");
      return INIT_PARAMETERS_INCORRECT;
   }
   if(InpLbA < 1 || InpLbB < 1 || InpVolHL < 1 || InpPortVol <= 0 || InpMaxGross <= 0 ||
      (InpRebal != 5 && InpRebal != 21) || InpWxs < 0 || InpWxs > 1)
   {
      Print("TrendMix: ungültige Parameter");
      return INIT_PARAMETERS_INCORRECT;
   }
   ArrayResize(g_sym, 0); ArrayResize(g_cls, 0); g_n = 0;
   for(int i = 0; i < ns; i++)
   {
      string sym = s[i];
      StringTrimLeft(sym); StringTrimRight(sym);
      sym = sym + InpSuffix;
      int cid = ClassId(c[i]);
      if(cid < 0) { Print("TrendMix: unbekannte Klasse '", c[i], "'"); return INIT_PARAMETERS_INCORRECT; }
      if(!SymbolSelect(sym, true))
      {
         Print("TrendMix: Symbol ", sym, " beim Broker nicht gefunden - wird übersprungen");
         continue;
      }
      ArrayResize(g_sym, g_n + 1); ArrayResize(g_cls, g_n + 1);
      g_sym[g_n] = sym; g_cls[g_n] = cid; g_n++;
   }
   if(g_n == 0) return INIT_FAILED;
   g_trade.SetExpertMagicNumber(InpMagic);
   g_trade.SetDeviationInPoints(InpSlippage);
   EventSetTimer(60);
   PrintFormat("TrendMix v1.00: %d Symbole, lbA=%d lbB=%d wxs=%.2f hl=%d vol=%.1f%% gross<=%.2f shortEq=%d rebal=%d classRisk=%d",
               g_n, InpLbA, InpLbB, InpWxs, InpVolHL, InpPortVol, InpMaxGross, InpShortEq, InpRebal, InpClassRisk);
   if(InpRebalNow) g_pending = true;
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason) { EventKillTimer(); }

//+------------------------------------------------------------------+
bool IsDemo()
{
   ENUM_ACCOUNT_TRADE_MODE m = (ENUM_ACCOUNT_TRADE_MODE)AccountInfoInteger(ACCOUNT_TRADE_MODE);
   return (m == ACCOUNT_TRADE_MODE_DEMO || m == ACCOUNT_TRADE_MODE_CONTEST);
}

//+------------------------------------------------------------------+
//| Neuer D1-Bar auf dem ersten Symbol? Rebalancing-Tag?             |
//+------------------------------------------------------------------+
void OnTimer()
{
   datetime t0 = iTime(g_sym[0], PERIOD_D1, 0);
   if(t0 == 0) return;
   if(t0 != g_lastBar)
   {
      datetime prev = g_lastBar;
      g_lastBar = t0;
      if(prev != 0)
      {
         MqlDateTime a, b;
         TimeToStruct(prev, a); TimeToStruct(t0, b);
         bool newPeriod;
         if(InpRebal == 21) newPeriod = (a.mon != b.mon);
         else               newPeriod = (b.day_of_week < a.day_of_week) || (t0 - prev >= 7 * 86400);
         if(newPeriod) { g_pending = true; g_tries = 0; }
      }
   }
   if(g_pending && g_tries < 12)
   {
      g_tries++;
      if(Rebalance()) g_pending = false;
   }
}

void OnTick() {}

//+------------------------------------------------------------------+
//| Tagesschlüsse (abgeschlossene Bars, ältester zuerst)             |
//+------------------------------------------------------------------+
bool Closes(string sym, int need, double &out[], datetime &times[])
{
   double c[]; datetime t[];
   ArraySetAsSeries(c, false); ArraySetAsSeries(t, false);
   int got = CopyClose(sym, PERIOD_D1, 1, need, c);
   int gt  = CopyTime(sym, PERIOD_D1, 1, need, t);
   if(got < need || gt < need) return false;
   ArrayCopy(out, c); ArrayCopy(times, t);
   return true;
}

//+------------------------------------------------------------------+
//| Wert von 1 Lot Nominal in Kontowährung                           |
//+------------------------------------------------------------------+
double LotValue(string sym)
{
   double tv = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE);
   double ts = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE);
   double px = SymbolInfoDouble(sym, SYMBOL_BID);
   if(tv <= 0 || ts <= 0 || px <= 0) return 0.0;
   return px / ts * tv;
}

//+------------------------------------------------------------------+
//| Netto-Lots dieses EAs auf einem Symbol (+ long, - short)         |
//+------------------------------------------------------------------+
double NetLots(string sym)
{
   double v = 0.0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong tk = PositionGetTicket(i);
      if(tk == 0 || !PositionSelectByTicket(tk)) continue;
      if(PositionGetString(POSITION_SYMBOL) != sym || PositionGetInteger(POSITION_MAGIC) != InpMagic) continue;
      double vol = PositionGetDouble(POSITION_VOLUME);
      v += (PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY) ? vol : -vol;
   }
   return v;
}

//+------------------------------------------------------------------+
//| Positionen gegen die Richtung `dir` bis `vol` Lots schließen      |
//+------------------------------------------------------------------+
double ReduceSide(string sym, int closeType, double vol)
{
   double done = 0.0;
   for(int i = PositionsTotal() - 1; i >= 0 && vol - done > 1e-9; i--)
   {
      ulong tk = PositionGetTicket(i);
      if(tk == 0 || !PositionSelectByTicket(tk)) continue;
      if(PositionGetString(POSITION_SYMBOL) != sym || PositionGetInteger(POSITION_MAGIC) != InpMagic) continue;
      if(PositionGetInteger(POSITION_TYPE) != closeType) continue;
      double pv = PositionGetDouble(POSITION_VOLUME);
      double take = MathMin(pv, vol - done);
      bool ok = (take >= pv - 1e-9) ? g_trade.PositionClose(tk) : g_trade.PositionClosePartial(tk, take);
      if(ok) done += take;
      else PrintFormat("TrendMix: Schließen %s fehlgeschlagen (%d)", sym, g_trade.ResultRetcode());
   }
   return done;
}

//+------------------------------------------------------------------+
//| Zielgewichte berechnen und Positionen angleichen                  |
//+------------------------------------------------------------------+
bool Rebalance()
{
   int lbMax = MathMax(InpLbA, InpLbB) * MONTH_BARS;
   int need  = MathMax(lbMax + 2, 300);
   int covN  = 260;

   double mA[], mB[], sig[], sgn[], w[];
   bool   ok[];
   ArrayResize(mA, g_n); ArrayResize(mB, g_n); ArrayResize(sig, g_n);
   ArrayResize(sgn, g_n); ArrayResize(w, g_n); ArrayResize(ok, g_n);

   // Renditematrix auf dem Datumsraster des ersten Symbols (für die Kovarianz)
   datetime grid[];
   double dummy[];
   if(!Closes(g_sym[0], covN + 1, dummy, grid)) { Print("TrendMix: zu wenig Historie auf ", g_sym[0]); return false; }
   double R[];  ArrayResize(R, covN * g_n); ArrayInitialize(R, 0.0);

   double alphaV = 1.0 - MathPow(0.5, 1.0 / InpVolHL);
   for(int i = 0; i < g_n; i++)
   {
      ok[i] = false; w[i] = 0.0; sgn[i] = 0.0;
      double c[]; datetime t[];
      if(!Closes(g_sym[i], need, c, t)) { PrintFormat("TrendMix: %s zu wenig D1-Historie (%d nötig)", g_sym[i], need); continue; }
      int last = need - 1;
      double pA = c[last - InpLbA * MONTH_BARS], pB = c[last - InpLbB * MONTH_BARS];
      if(pA <= 0 || pB <= 0 || c[last] <= 0) continue;
      mA[i] = c[last] / pA - 1.0;
      mB[i] = c[last] / pB - 1.0;
      // EWMA-Vol über die ganze geladene Historie
      double v = 0.0;
      for(int k = 1; k <= last; k++)
      {
         double r = (c[k - 1] > 0) ? c[k] / c[k - 1] - 1.0 : 0.0;
         v = (1.0 - alphaV) * v + alphaV * r * r;
      }
      sig[i] = MathSqrt(v * TD);
      if(sig[i] <= 0) continue;
      // Renditen auf das Raster legen (fehlender Tag = 0)
      for(int g = 1; g <= covN; g++)
      {
         int s1 = iBarShift(g_sym[i], PERIOD_D1, grid[g], true);
         int s0 = iBarShift(g_sym[i], PERIOD_D1, grid[g - 1], true);
         if(s1 < 0 || s0 < 0) continue;
         double c1 = iClose(g_sym[i], PERIOD_D1, s1), c0 = iClose(g_sym[i], PERIOD_D1, s0);
         if(c0 > 0 && c1 > 0) R[(g - 1) * g_n + i] = c1 / c0 - 1.0;
      }
      ok[i] = true;
   }

   // Signal: Zeitreihe + Querschnitts-Rang je Klasse
   for(int i = 0; i < g_n; i++)
   {
      if(!ok[i]) continue;
      double ts = 0.5 * (Sgn(mA[i]) + Sgn(mB[i]));
      double xs = 0.0;
      if(InpWxs > 0)
      {
         int cnt = 0, below = 0;
         for(int j = 0; j < g_n; j++)
            if(ok[j] && g_cls[j] == g_cls[i]) { cnt++; if(mB[j] < mB[i]) below++; }
         if(cnt >= 3) xs = 2.0 * below / (cnt - 1) - 1.0;
      }
      double s = (1.0 - InpWxs) * ts + InpWxs * xs;
      if(!InpShortEq && g_cls[i] == 0) s = MathMax(s, 0.0);
      sgn[i] = s;
   }

   // Risikobudget
   int nCls = 0, nOk = 0;
   int clsCnt[4];
   ArrayInitialize(clsCnt, 0);
   for(int i = 0; i < g_n; i++) if(ok[i]) { clsCnt[g_cls[i]]++; nOk++; }
   for(int k = 0; k < 4; k++) if(clsCnt[k] > 0) nCls++;
   if(nOk == 0) { Print("TrendMix: kein Symbol auswertbar"); return false; }
   for(int i = 0; i < g_n; i++)
   {
      if(!ok[i]) continue;
      double b = InpClassRisk ? 1.0 / nCls / clsCnt[g_cls[i]] : 1.0 / nOk;
      w[i] = sgn[i] * b / sig[i];
   }

   // Portfolio-Vol mit EWMA-Kovarianz (Spanne InpCovSpan)
   double a = 2.0 / (InpCovSpan + 1.0);
   double C[]; ArrayResize(C, g_n * g_n); ArrayInitialize(C, 0.0);
   for(int g = 0; g < covN; g++)
      for(int i = 0; i < g_n; i++)
         for(int j = 0; j < g_n; j++)
            C[i * g_n + j] = (1.0 - a) * C[i * g_n + j] + a * R[g * g_n + i] * R[g * g_n + j];
   double pv = 0.0;
   for(int i = 0; i < g_n; i++)
      for(int j = 0; j < g_n; j++)
         pv += w[i] * w[j] * C[i * g_n + j] * TD;
   pv = MathSqrt(MathMax(pv, 0.0));
   double scale = (pv > 0) ? (InpPortVol / 100.0) / pv : 0.0;
   double gross = 0.0;
   for(int i = 0; i < g_n; i++) { w[i] *= scale; gross += MathAbs(w[i]); }
   if(gross > InpMaxGross) for(int i = 0; i < g_n; i++) w[i] *= InpMaxGross / gross;

   // Ausführen
   double cap = AccountInfoDouble(ACCOUNT_EQUITY) * InpCapitalPct / 100.0;
   bool canTrade = InpTradingOn && IsDemo() && TerminalInfoInteger(TERMINAL_TRADE_ALLOWED);
   if(InpTradingOn && !IsDemo()) Print("TrendMix: KEIN Demokonto - Handel gesperrt (nur Protokoll).");
   bool allDone = true;
   int fh = INVALID_HANDLE;
   if(InpLogCsv)
   {
      fh = FileOpen("TrendMix_MS_log.csv", FILE_READ | FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_SHARE_READ, ';');
      if(fh != INVALID_HANDLE)
      {
         if(FileSize(fh) == 0) FileWrite(fh, "zeit", "symbol", "signal", "sigma", "gewicht", "ziel_lots", "ist_lots");
         FileSeek(fh, 0, SEEK_END);
      }
   }
   for(int i = 0; i < g_n; i++)
   {
      string sym = g_sym[i];
      double lv = LotValue(sym);
      double step = SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP);
      double vmin = SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN);
      double vmax = SymbolInfoDouble(sym, SYMBOL_VOLUME_MAX);
      double target = 0.0;
      if(ok[i] && lv > 0 && step > 0)
      {
         double raw = w[i] * cap / lv;
         target = MathFloor(MathAbs(raw) / step + 1e-9) * step;
         if(target < vmin) target = 0.0;          // zu klein für dieses Konto: lieber nicht handeln
         if(target > vmax) target = vmax;
         if(raw < 0) target = -target;
      }
      double cur = NetLots(sym);
      if(fh != INVALID_HANDLE)
         FileWrite(fh, TimeToString(TimeCurrent()), sym, DoubleToString(sgn[i], 3), DoubleToString(ok[i] ? sig[i] : 0, 4),
                   DoubleToString(w[i], 4), DoubleToString(target, 2), DoubleToString(cur, 2));
      PrintFormat("TrendMix %s: Signal %.2f Gewicht %.3f Ziel %.2f Lots, ist %.2f", sym, sgn[i], w[i], target, cur);
      if(!canTrade) continue;
      double diff = target - cur;
      if(MathAbs(diff) < step * 0.5) continue;
      if(!SymbolInfoInteger(sym, SYMBOL_TRADE_MODE)) { allDone = false; continue; }
      // erst Gegenseite abbauen, dann aufbauen (funktioniert für Netting und Hedging)
      if(diff > 0)
      {
         double need_ = diff;
         if(cur < 0) need_ -= ReduceSide(sym, POSITION_TYPE_SELL, MathMin(-cur, diff));
         if(need_ >= vmin - 1e-9 && !g_trade.Buy(NormalizeVolume(sym, need_), sym)) allDone = false;
      }
      else
      {
         double need_ = -diff;
         if(cur > 0) need_ -= ReduceSide(sym, POSITION_TYPE_BUY, MathMin(cur, -diff));
         if(need_ >= vmin - 1e-9 && !g_trade.Sell(NormalizeVolume(sym, need_), sym)) allDone = false;
      }
      if(MathAbs(NetLots(sym) - target) >= step * 0.5) allDone = false;
   }
   if(fh != INVALID_HANDLE) FileClose(fh);
   PrintFormat("TrendMix: Rebalancing %s, Brutto %.2f, Port-Vol vor Skalierung %.1f%%",
               allDone ? "fertig" : "unvollständig (neuer Versuch in 60 s)", MathMin(gross * scale, InpMaxGross), pv * 100.0);
   return allDone || !canTrade;
}

//+------------------------------------------------------------------+
