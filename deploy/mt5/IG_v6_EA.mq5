//+------------------------------------------------------------------+
//| IG_v6_EA.mq5 - Intraday Guide v6 (v5 + Sweep, Volumen, ADR, Marken) |
//| Quant-Lab, 2026-11-09. Keine Anlageberatung.                      |
//| Nicht auf Gewinn getestet: Hypothese H-ID1 in docs/HYPOTHESEN.md. |
//| Regeln wie der TradingView-Indikator (Pine v6), mit den           |
//| Korrekturen aus der Pruefung vom 2026-11-07.                      |
//|                                                                    |
//| Ablauf: Kern (Session, Opening Range, VWAP, Ausbruch, Beruehrung, |
//| EMAs) auf festen 5-min-Kerzen. Signale zum Schluss jeder Kerze der |
//| Signal-Zeiteinheit (5/15/30/60 min). Einstieg sofort zum Markt,    |
//| Stop und Ziel beim Broker. Zeitstopp, Glattstellen, News-Ausstieg  |
//| auf 5-min-Raster.                                                  |
//| Tester: Modell "Jeder Tick basierend auf echten Ticks", Chart M5.  |
//+------------------------------------------------------------------+
#property copyright   "Quant-Lab"
#property version     "6.01"
#property description "Intraday Guide v6: Opening-Range-Ausbruch/Ruecksetzer mit 1h-Trend, Vortagesschluss und VWAP. Ungetestet, keine Anlageberatung."

#include <Trade/Trade.mqh>

#define NA EMPTY_VALUE

enum ENUM_IG_PRESET { P_US = 0,  // US-Indizes 09:30-16:00 New York
                      P_DE = 1,  // DAX 09:00-17:30 Berlin
                      P_LN = 2,  // London 08:00-16:30 (Gold, EURUSD)
                      P_OWN = 3  // Eigene Session
                    };
enum ENUM_IG_TZ     { TZ_NY = 0,  // New York
                      TZ_LON = 1, // London
                      TZ_BER = 2  // Berlin
                    };
enum ENUM_IG_SRV    { SRV_NYCLOSE = 0, // GMT+2/+3 mit US-Sommerzeit (die meisten Broker)
                      SRV_EU = 1,      // GMT+1/+2 mit EU-Sommerzeit
                      SRV_UTC = 2,     // GMT+0
                      SRV_FIXED = 3    // Fester Versatz (Stunden unten)
                    };
enum ENUM_IG_ENTRY  { E_BO = 0,   // Ausbruch (Opening Range)
                      E_PB = 1,   // Ruecksetzer (EMA/VWAP)
                      E_BOTH = 2, // Ausbruch + Ruecksetzer
                      E_NB = 3    // Noise-Band (Zarattini u. a. 2024)
                    };
enum ENUM_IG_DAYDIR { D_RUN = 0,  // laufend (Vortagesschluss bis jetzt)
                      D_OPEN = 1, // Eroeffnungsphase (bis Ende OR)
                      D_EMA = 2,  // EMA schnell ueber/unter langsam
                      D_OFF = 3   // aus
                    };
enum ENUM_IG_VWAP   { VM_TICK = 0, // Tick-Volumen
                      VM_EQ = 1    // Ohne Volumen (TWAP)
                    };
enum ENUM_IG_STOP   { SM_ATR = 0,  // ATR
                      SM_WIDE = 1  // Weiter von ATR und Swing
                    };
enum ENUM_IG_EXIT   { X_TP = 0,    // Ziel (CRV) + Zeitstopp
                      X_TRAIL = 1  // Band/VWAP-Trail zum Raster + Zeitstopp
                    };
enum ENUM_IG_DD     { DD_OFF = 0,  // aus
                      DD_ST = 1,   // statisch (Startkapital minus Betrag)
                      DD_EOD = 2,  // trailing (hoechster Tagesbeginn-Stand)
                      DD_ID = 3    // trailing intraday (hoechster Stand)
                    };
enum ENUM_IG_DIR    { DIR_SIGNAL = 0, // Signal-Richtung
                      DIR_COIN = 1    // Muenzwurf (Kontrolle: gleiche Zeiten, zufaellige Richtung)
                    };
enum ENUM_IG_SIGTF  { SIG5 = 5,   // 5 min
                      SIG15 = 15, // 15 min
                      SIG30 = 30, // 30 min
                      SIG60 = 60  // 60 min
                    };

input group "1 Session und Zeit"
input ENUM_IG_PRESET InpPreset    = P_US;          // Markt / Session
input string         InpOwnStart  = "09:30";       // Eigene Session: Beginn (HH:MM)
input string         InpOwnEnd    = "16:00";       // Eigene Session: Ende (HH:MM)
input ENUM_IG_TZ     InpOwnTz     = TZ_NY;         // Eigene Session: Zeitzone
input int            InpOwnLunchA = 120;           // Eigene Mittagsflaute ab (Min nach Open)
input int            InpOwnLunchB = 240;           // Eigene Mittagsflaute bis (Min nach Open)
input bool           InpUseLunch  = false;         // Keine neuen Trades in der Mittagsflaute
input int            InpOrMin     = 30;            // Opening Range (Minuten)
input int            InpMinLeft   = 180;           // Neuer Trade nur, wenn bis Schluss noch (Min)
input int            InpMaxHold   = 240;           // Zeitstopp: max. Haltedauer (Min)
input int            InpFlatBuf   = 10;            // Vor Schluss glattstellen (Min)
input string         InpEarlyList = "";            // Fruehschluss-Tage: JJJJ-MM-TT HH:MM; getrennt mit ;
input string         InpNoTrade   = "";            // Kein-Handel-Tage: JJJJ-MM-TT; getrennt mit ;
input ENUM_IG_SRV    InpSrvTz     = SRV_NYCLOSE;   // Zeitzone des Broker-Servers
input int            InpSrvFixed  = 2;             // Fester Server-Versatz zu GMT (Stunden)
input ENUM_IG_SIGTF  InpSigTf     = SIG5;          // Signal-Zeiteinheit (wie Chart im Indikator)

input group "2 Termine und News-Sperre"
input ENUM_IG_TZ     InpNewsTz    = TZ_NY;         // Zeitzone der Termine
input string         InpNewsList  = "";            // Termine: JJJJ-MM-TT HH:MM; getrennt mit ;
input bool           InpDaily1On  = false;         // Taeglich Termin 1
input int            InpDaily1    = 830;           // Taeglich Termin 1 (HHMM)
input bool           InpDaily2On  = false;         // Taeglich Termin 2
input int            InpDaily2    = 1000;          // Taeglich Termin 2 (HHMM)
input int            InpNewsBuf   = 15;            // Sperre +- Minuten
input bool           InpNewsExit  = true;          // Trade vor Termin schliessen

input group "3 Einstieg"
input ENUM_IG_ENTRY  InpEntry     = E_BOTH;        // Einstiegsart
input int            InpBoFresh   = 60;            // Ausbruch gilt bis (Min nach erstem Bruch)
input int            InpPbMin     = 30;            // Ruecksetzer: Beruehrung hoechstens (Min alt)
input double         InpMaxExt    = 2.0;           // Max. Abstand zum VWAP fuer Einstieg (ATR)
input int            InpGridMin   = 30;            // Noise-Band: Entscheidungsraster (Min)
input int            InpNbDays    = 14;            // Noise-Band: Tage fuer den Mittelwert
input double         InpNbMult    = 1.0;           // Noise-Band: Faktor

input group "4 Filter"
input ENUM_TIMEFRAMES InpHtfTf    = PERIOD_H1;     // Uebergeordneter Trend: Zeiteinheit
input int            InpHtfLen    = 50;            // Uebergeordneter Trend: EMA-Laenge
input ENUM_IG_DAYDIR InpDayDir    = D_RUN;         // Tagesrichtung
input int            InpFastMin   = 45;            // Schneller EMA (Minuten, auch Ruecksetzer-Linie)
input int            InpSlowMin   = 105;           // Langsamer EMA (Minuten)
input ENUM_TIMEFRAMES InpBaseTf   = PERIOD_M15;    // Basis fuer ATR und ADX
input bool           InpUseAdx    = false;         // ADX als Sperre (ohne Beleg)
input double         InpAdxThr    = 20.0;          // ADX mindestens
input bool           InpUseBias   = false;         // Nicht gegen den Tages-Bias handeln (ungetestet)
input ENUM_IG_VWAP   InpVwapMode  = VM_TICK;       // VWAP-Gewichtung

input group "5 Stop, Ausstieg, Kosten"
input int            InpAtrLen    = 14;            // ATR-Laenge (Basis-Zeiteinheit)
input ENUM_IG_STOP   InpStopMode  = SM_ATR;        // Stop-Art
input double         InpAtrMult   = 1.5;           // Stop = ATR x
input int            InpSwingMin  = 60;            // Swing-Fenster (Minuten)
input ENUM_IG_EXIT   InpExitMode  = X_TP;          // Ausstieg
input double         InpRR        = 2.0;           // Ziel = Risiko x (CRV)
input double         InpBeAt      = 0.0;           // Stop auf Einstand ab +R (0 = aus)
input double         InpCostPts   = 0.0;           // Zusaetzliche Slippage fuer die Groesse (Kurs-Einheiten)
input double         InpCommLot   = 0.0;           // Gebuehr je Lot hin und zurueck fuer die Groesse (Kontowaehrung)

input group "6 Konto und Tageslimits"
input double         InpAcct      = 0.0;           // Kontogroesse laut Prop-Firm (0 = Kontostand beim Start)
input double         InpRiskPct   = 0.5;           // Risiko pro Trade (%)
input double         InpDayStopPct = 1.0;          // Eigener Tagesstopp (%)
input double         InpPropDayPct = 5.0;          // Tageslimit der Prop-Firm (%)
input double         InpMaxQty    = 0.0;           // Max. Lots (0 = aus)
input int            InpMaxSig    = 3;             // Max. Trades pro Tag
input int            InpMaxLoss   = 2;             // Nach so vielen Verlust-Trades Schluss
input bool           InpGuardOn   = false;         // Konto-Tagesschutz: Equity aller Positionen (Prop-Tageslimit)
input double         InpGuardPct  = 4.0;           // Schutz: Equity hoechstens so weit unter Tagesbeginn-Saldo (% vom Konto)
input ENUM_IG_TZ     InpGuardTz   = TZ_BER;        // Schutz: Tageswechsel 00:00 in Zeitzone (FTMO: Berlin = Prag)
input double         InpMaxSpreadR = 0.0;          // Max. Spread als Anteil des Stop-Abstands (0 = aus, z. B. 0.15)

input group "7 Drawdown-Grenze und Konsistenz"
input ENUM_IG_DD     InpDdMode    = DD_OFF;        // Drawdown-Art
input double         InpDdAmt     = 0.0;           // Max. Drawdown als Betrag (Kontowaehrung)
input bool           InpDdLock    = true;          // Trailing-Grenze steigt nicht ueber Startkapital
input bool           InpConsOn    = false;         // Konsistenz-Regel beachten
input double         InpConsPct   = 50.0;          // Bester Tag hoechstens (% des Gesamtgewinns)

input group "8 Kontrolle und Technik"
input ENUM_IG_DIR    InpDirMode   = DIR_SIGNAL;    // Richtung (Muenzwurf = Vergleichslauf)
input int            InpCoinSeed  = 0;             // Muenzwurf-Startwert (fuer Vergleichsreihen)
input string         InpDumpTag   = "";            // Tester: Trades als CSV in Common\Files speichern (Name, leer = aus)
input long           InpMagic     = 26112301;      // Magic-Nummer (v6; v5 = 26110901, nie gleich, sonst verwalten sich beide EAs gegenseitig die Positionen)
input int            InpWarmDays  = 35;            // Vorlauf in Tagen (fuer OR-Median, Noise-Band)
input bool           InpShowInfo  = true;          // Info-Text im Chart
input bool           InpTzCheck   = true;          // Live: Server-Zeitzone pruefen, bei Abweichung kein neuer Trade

input group "9 v6 Session-Liquiditaet"
input int            InpSweepMode = 0;             // Sweep-Einstieg: 0 = aus, 1 = zusaetzlich, 2 = nur Sweep
input bool           InpLvDay     = true;          // Marke: Vortag Hoch/Tief (Server-Tag)
input bool           InpLvAsia    = true;          // Marke: Asien 00:00-06:00 UTC
input bool           InpLvLon     = true;          // Marke: London 08:00-13:00 London
input bool           InpLvNy      = true;          // Marke: New York 09:30-16:00 NY

input group "10 v6 Volumen"
input bool           InpVolOn     = false;         // Volumen-Filter (relatives Tick-Volumen)
input int            InpVolDays   = 20;            // Vergleich: gleiche Uhrzeit der letzten N Tage
input double         InpVolMin    = 1.0;           // Mindestens ueblich x

input group "11 v6 Tagesspanne (ADR)"
input bool           InpAdrOn     = false;         // ADR-Filter: Ziel muss in die uebliche Tagesspanne passen
input int            InpAdrDays   = 20;            // ADR: Mittel der letzten N Server-Tage
input double         InpAdrFac    = 1.0;           // Benoetigter Platz = Zielabstand x

input group "12 v6 Marken als Hindernis"
input bool           InpLvlRoomOn  = false;        // Kein Einstieg, wenn eine offene Session-Marke vor dem Ziel liegt
input double         InpLvlRoomFac = 1.0;          // Geprueft wird bis Zielabstand x

CTrade trade;

//--------------------------- Hilfen: na, Datum, Zeitzonen ---------------------------
bool IsNa(const double x) { return x == NA || !MathIsValidNumber(x); }

datetime MakeDate(const int y, const int m, const int d)
{
   MqlDateTime s;
   ZeroMemory(s);
   s.year = y; s.mon = m; s.day = d;
   return StructToTime(s);
}

datetime NthSunday(const int y, const int m, const int n)
{
   datetime first = MakeDate(y, m, 1);
   MqlDateTime s;
   TimeToStruct(first, s);
   int add = (7 - s.day_of_week) % 7;
   return first + (datetime)((add + 7 * (n - 1)) * 86400);
}

datetime LastSunday(const int y, const int m)
{
   datetime nextFirst = (m == 12) ? MakeDate(y + 1, 1, 1) : MakeDate(y, m + 1, 1);
   datetime last = nextFirst - 86400;
   MqlDateTime s;
   TimeToStruct(last, s);
   return last - (datetime)(s.day_of_week * 86400);
}

int      gDstYear = -1;
datetime gUsS, gUsE, gEuS, gEuE;
void DstCache(const int y)
{
   if(y == gDstYear) return;
   gDstYear = y;
   gUsS = NthSunday(y, 3, 2) + 7 * 3600;   // 02:00 EST = 07:00 UTC
   gUsE = NthSunday(y, 11, 1) + 6 * 3600;  // 02:00 EDT = 06:00 UTC
   gEuS = LastSunday(y, 3) + 3600;         // 01:00 UTC
   gEuE = LastSunday(y, 10) + 3600;
}
bool UsDst(const datetime utc) { MqlDateTime s; TimeToStruct(utc, s); DstCache(s.year); return utc >= gUsS && utc < gUsE; }
bool EuDst(const datetime utc) { MqlDateTime s; TimeToStruct(utc, s); DstCache(s.year); return utc >= gEuS && utc < gEuE; }

int SrvOffset(const datetime srv)
{
   if(InpSrvTz == SRV_NYCLOSE) return (2 + (UsDst(srv - 7200) ? 1 : 0)) * 3600;
   if(InpSrvTz == SRV_EU)      return (1 + (EuDst(srv - 3600) ? 1 : 0)) * 3600;
   if(InpSrvTz == SRV_UTC)     return 0;
   return InpSrvFixed * 3600;
}
datetime ToUtc(const datetime srv) { return srv - SrvOffset(srv); }
datetime ToSrv(const datetime utc) { return utc + SrvOffset(utc + 7200); }

int TzOff(const int tz, const datetime utc)
{
   if(tz == TZ_NY)  return (-5 + (UsDst(utc) ? 1 : 0)) * 3600;
   if(tz == TZ_LON) return (EuDst(utc) ? 1 : 0) * 3600;
   return (1 + (EuDst(utc) ? 1 : 0)) * 3600;
}
datetime ToLoc(const datetime utc, const int tz) { return utc + TzOff(tz, utc); }
datetime LocToUtc(const datetime loc, const int tz)
{
   datetime u0 = loc - TzOff(tz, loc);
   return loc - TzOff(tz, u0);
}

string DateStr(const datetime t)
{
   string s = TimeToString(t, TIME_DATE);
   StringReplace(s, ".", "-");
   return s;
}

int HhMm(string s)
{
   StringReplace(s, ":", "");
   StringReplace(s, " ", "");
   if(StringLen(s) < 4) return -1;
   return (int)StringToInteger(StringSubstr(s, 0, 2)) * 60 + (int)StringToInteger(StringSubstr(s, 2, 2));
}

int VolDigits(double step)
{
   int d = 0;
   while(step < 1.0 - 1e-12 && d < 8) { step *= 10.0; d++; }
   return d;
}

double Median(const double &a[], const int n)
{
   double b[];
   ArrayResize(b, n);
   for(int i = 0; i < n; i++) b[i] = a[i];
   ArraySort(b);
   return (n % 2 == 1) ? b[n / 2] : 0.5 * (b[n / 2 - 1] + b[n / 2]);
}

//--------------------------- Session-Einstellungen ---------------------------
int gStartMin = 570, gSessLen = 390, gLunchA = 120, gLunchB = 240, gTz = TZ_NY;
int gSessLenE = 390;

bool SetupSession()
{
   string a = "09:30", b = "16:00";
   gTz = TZ_NY; gLunchA = 120; gLunchB = 240;
   if(InpPreset == P_DE)      { a = "09:00"; b = "17:30"; gTz = TZ_BER; gLunchA = 180; gLunchB = 300; }
   else if(InpPreset == P_LN) { a = "08:00"; b = "16:30"; gTz = TZ_LON; gLunchA = 210; gLunchB = 300; }
   else if(InpPreset == P_OWN){ a = InpOwnStart; b = InpOwnEnd; gTz = InpOwnTz; gLunchA = InpOwnLunchA; gLunchB = InpOwnLunchB; }
   gStartMin = HhMm(a);
   int e = HhMm(b);
   if(gStartMin < 0 || e < 0) return false;
   gSessLen = e - gStartMin;
   if(gSessLen <= 0) gSessLen += 1440;
   gSessLenE = gSessLen;
   return true;
}

//--------------------------- Listen (Termine, Fruehschluss, Kein-Handel) ---------------------------
datetime gNews[];
string   gNewsDays[];
string   gEarly[];
string   gNoDays[];

int SplitList(string txt, string &out[])
{
   StringReplace(txt, ",", ";");
   StringReplace(txt, "\n", ";");
   string parts[];
   int n = StringSplit(txt, ';', parts);
   ArrayResize(out, 0);
   for(int i = 0; i < n; i++)
   {
      string s = parts[i];
      StringReplace(s, " ", "");
      if(StringLen(s) >= 10)
      {
         int k = ArraySize(out);
         ArrayResize(out, k + 1);
         out[k] = s;
      }
   }
   return ArraySize(out);
}

// "JJJJ-MM-TTHH:MM" (ohne Leerzeichen) -> lokale Zeit; -1 wenn ungueltig
datetime ParseDateTime(const string s)
{
   if(StringLen(s) < 13) return -1;
   int y  = (int)StringToInteger(StringSubstr(s, 0, 4));
   int mo = (int)StringToInteger(StringSubstr(s, 5, 2));
   int d  = (int)StringToInteger(StringSubstr(s, 8, 2));
   string rest = StringSubstr(s, 10);
   StringReplace(rest, ":", "");
   StringReplace(rest, ".", "");
   int L = StringLen(rest);
   if(y < 2000 || mo < 1 || mo > 12 || d < 1 || d > 31 || L < 3 || L > 4) return -1;
   int hh = (int)StringToInteger(StringSubstr(rest, 0, L - 2));
   int mi = (int)StringToInteger(StringSubstr(rest, L - 2, 2));
   return MakeDate(y, mo, d) + hh * 3600 + mi * 60;
}

void ParseLists()
{
   string rows[];
   int n = SplitList(InpNewsList, rows);
   ArrayResize(gNews, 0);
   ArrayResize(gNewsDays, 0);
   for(int i = 0; i < n; i++)
   {
      int k = ArraySize(gNewsDays);
      ArrayResize(gNewsDays, k + 1);
      gNewsDays[k] = StringSubstr(rows[i], 0, 10);
      datetime loc = ParseDateTime(rows[i]);
      if(loc > 0)
      {
         int j = ArraySize(gNews);
         ArrayResize(gNews, j + 1);
         gNews[j] = LocToUtc(loc, InpNewsTz);
      }
      else
         PrintFormat("IG: Termin ohne gueltige Uhrzeit, nur als Termin-Tag genutzt: %s", rows[i]);
   }
   SplitList(InpEarlyList, gEarly);
   SplitList(InpNoTrade, gNoDays);
}

//--------------------------- Kern auf 5 min ---------------------------
bool     cInS = false, cOD = false;
datetime cOpenT = 0;
double   cS0 = 0, cS1 = 0, cE0 = 0, cE1 = 0;
double   cOH = NA, cOL = NA, cOC = NA, cSO = NA, cLastC = NA, cPC = NA;
bool     cOOk = false, cOW = false, cBUp = false, cBDn = false;
datetime cTUp = 0, cTDn = 0, cTcU = 0, cTcD = 0;
double   cEmaF = NA, cEmaS = NA, cVwap = NA;
double   gRngs[];
int      gRngN = 0;
double   gAF = 0.1, gAS = 0.05;

void CoreStep(const MqlRates &r)
{
   datetime utc = ToUtc(r.time);
   datetime loc = ToLoc(utc, gTz);
   MqlDateTime s;
   TimeToStruct(loc, s);
   int bm    = s.hour * 60 + s.min;
   int mOpen = (bm - gStartMin + 1440) % 1440;
   bool inS  = mOpen < gSessLen;
   datetime openT = utc - mOpen * 60;
   bool newS = inS && (!cInS || openT != cOpenT);
   double w = (InpVwapMode == VM_EQ) ? 1.0 : (double)r.tick_volume;
   double p = (r.high + r.low + r.close) / 3.0;

   cEmaF = IsNa(cEmaF) ? r.close : cEmaF + gAF * (r.close - cEmaF);
   cEmaS = IsNa(cEmaS) ? r.close : cEmaS + gAS * (r.close - cEmaS);

   if(newS)
   {
      cPC = cLastC;
      cS0 = 0; cS1 = 0; cE0 = 0; cE1 = 0;
      cOH = r.high; cOL = r.low; cOC = r.close;
      cOOk = mOpen < InpOrMin;
      cOW = false;
      cSO = r.open;
      cBUp = false; cBDn = false;
      cTUp = 0; cTDn = 0; cTcU = 0; cTcD = 0;
   }
   else if(inS && mOpen < InpOrMin)
   {
      cOH = MathMax(cOH, r.high);
      cOL = MathMin(cOL, r.low);
      cOC = r.close;
   }
   if(inS)
   {
      cS0 += w; cS1 += w * p;
      cE0 += 1.0; cE1 += p;
      cLastC = r.close;
   }
   bool oD = inS && cOOk && mOpen >= InpOrMin;
   if(oD && !cOD)
   {
      double rg = cOH - cOL;
      cOW = (gRngN >= 5) ? rg >= Median(gRngs, gRngN) : false;
      if(gRngN < 20) { gRngs[gRngN] = rg; gRngN++; }
      else { for(int i = 0; i < 19; i++) gRngs[i] = gRngs[i + 1]; gRngs[19] = rg; }
   }
   cVwap = cS0 > 0 ? cS1 / cS0 : (cE0 > 0 ? cE1 / cE0 : NA);
   datetime tClose = utc + 300;
   if(oD && r.close > cOH && !cBUp) { cBUp = true; cTUp = tClose; }
   if(oD && r.close < cOL && !cBDn) { cBDn = true; cTDn = tClose; }
   double vw = IsNa(cVwap) ? cEmaF : cVwap;
   double zU = MathMax(cEmaF, vw);
   double zD = MathMin(cEmaF, vw);
   if(cBUp && tClose > cTUp && r.low <= zU)  cTcU = tClose;
   if(cBDn && tClose > cTDn && r.high >= zD) cTcD = tClose;

   cInS = inS;
   cOpenT = openT;
   cOD = oD;
}

//--------------------------- Daten der Basis-/Tageszeiteinheiten ---------------------------
int hAtr = INVALID_HANDLE, hAdx = INVALID_HANDLE, hHtf = INVALID_HANDLE;
int hD20 = INVALID_HANDLE, hD50 = INVALID_HANDLE, hDAtr = INVALID_HANDLE;

// Schift der letzten zur Zeit tSrv FERTIGEN Kerze der Zeiteinheit tf (plus back Kerzen weiter zurueck)
int DoneShift(const ENUM_TIMEFRAMES tf, const datetime tSrv, const int back)
{
   int s = iBarShift(_Symbol, tf, tSrv - 1, false);
   if(s < 0) return -1;
   if(iTime(_Symbol, tf, s) + PeriodSeconds(tf) > tSrv) s++;
   return s + back;
}

double BufAt(const int h, const int buf, const ENUM_TIMEFRAMES tf, const datetime tSrv, const int back)
{
   if(h == INVALID_HANDLE) return NA;
   int s = DoneShift(tf, tSrv, back);
   if(s < 0) return NA;
   double v[];
   if(CopyBuffer(h, buf, s, 1, v) != 1) return NA;
   if(v[0] == EMPTY_VALUE || v[0] == 0.0) return NA;
   return v[0];
}

double CloseAt(const ENUM_TIMEFRAMES tf, const datetime tSrv, const int back)
{
   int s = DoneShift(tf, tSrv, back);
   if(s < 0) return NA;
   double c = iClose(_Symbol, tf, s);
   return c > 0 ? c : NA;
}

//--------------------------- Position ---------------------------
int      gPosDir = 0;
double   gPosEntry = 0, gPosRisk = 0;
datetime gPosOpenUtc = 0, gPosSess = 0;
bool     gPosBe = false;

ulong FindPos()
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong tk = PositionGetTicket(i);
      if(tk == 0) continue;
      if(PositionGetString(POSITION_SYMBOL) == _Symbol && PositionGetInteger(POSITION_MAGIC) == InpMagic)
         return tk;
   }
   return 0;
}

// Beginn (UTC) der Session, in der die Server-Zeit srv liegt (wie CoreStep, auf 5 min gerundet)
datetime SessOpenOf(const datetime srv)
{
   datetime b = srv - (srv % 300);
   datetime utc = ToUtc(b);
   MqlDateTime s;
   TimeToStruct(ToLoc(utc, gTz), s);
   int mOpen = (s.hour * 60 + s.min - gStartMin + 1440) % 1440;
   return utc - mOpen * 60;
}

// Laufende Position nach Neustart wieder einlesen
void SyncPos()
{
   ulong tk = FindPos();
   if(tk == 0) { gPosDir = 0; return; }
   if(gPosDir != 0) return;
   gPosDir   = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
   gPosEntry = PositionGetDouble(POSITION_PRICE_OPEN);
   double sl = PositionGetDouble(POSITION_SL);
   gPosRisk  = sl > 0 ? MathAbs(gPosEntry - sl) : 0;
   gPosBe    = sl > 0 && MathAbs(sl - gPosEntry) < _Point;
   gPosOpenUtc = ToUtc((datetime)PositionGetInteger(POSITION_TIME));
   gPosSess  = SessOpenOf((datetime)PositionGetInteger(POSITION_TIME));   // Fix 2026-11-30: nicht cOpenT
}

// Geldwert von 1 Lot bei 1,0 Kursbewegung (Kontowaehrung).
// Zuerst direkt per OrderCalcProfit (Broker-Rechnung), nur als Ersatz Tick-Wert / Tick-Groesse.
double PointValue()
{
   double px = SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double pr = 0.0;
   if(px > 0 && OrderCalcProfit(ORDER_TYPE_SELL, _Symbol, 1.0, px + 1.0, px, pr) && pr > 0)
      return pr;
   double ts = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   double tv = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE_LOSS);
   if(tv <= 0) tv = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE);
   return (ts > 0 && tv > 0) ? tv / ts : 0.0;
}

bool gPvLogged = false;
void LogPointValue()
{
   if(gPvLogged) return;
   gPvLogged = true;
   PrintFormat("IG: %s Punktwert=%.4f (Tick %.5f / Wert %.5f / Verlust-Wert %.5f, Kontrakt %.2f)",
               _Symbol, PointValue(), SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE),
               SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE),
               SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE_LOSS),
               SymbolInfoDouble(_Symbol, SYMBOL_TRADE_CONTRACT_SIZE));
}

double OpenRisk()
{
   ulong tk = FindPos();
   if(tk == 0) return 0.0;
   double sl = PositionGetDouble(POSITION_SL);
   double op = PositionGetDouble(POSITION_PRICE_OPEN);
   double vol = PositionGetDouble(POSITION_VOLUME);
   int d = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
   if(sl <= 0) return gPosRisk * vol * PointValue();
   double lossPts = (op - sl) * d;
   return MathMax(0.0, lossPts) * vol * PointValue();
}

// true = keine Position mehr offen. Bei Fehler bleibt der Zustand, neuer Versuch spaeter (Fix 2026-11-30)
bool ClosePos(const string why)
{
   ulong tk = FindPos();
   if(tk == 0) { gPosDir = 0; return true; }
   if(trade.PositionClose(tk) && (trade.ResultRetcode() == TRADE_RETCODE_DONE || trade.ResultRetcode() == TRADE_RETCODE_PLACED))
   {
      PrintFormat("IG: Ausstieg %s", why);
      gPosDir = 0;
      return true;
   }
   PrintFormat("IG: Schliessen fehlgeschlagen (%s): %d - neuer Versuch spaeter", why, trade.ResultRetcode());
   return false;
}

//--------------------------- Konto-Tagesschutz und Hoechststand (Fix 2026-11-30) ---------------------------
// Prop-Tageslimits zaehlen das ganze Konto auf Equity, Referenz = Saldo zum Tageswechsel der Firma.
string   gGuardDay = "";
double   gGuardStartBal = 0;
bool     gGuardHit = false, gTzBad = false;
datetime gGuardNextTry = 0;
double   gAcct = 0, gPeakEod = 0, gPeakId = 0;

datetime GuardDayStartSrv(const datetime srvNow)
{
   datetime loc = ToLoc(ToUtc(srvNow), InpGuardTz);
   datetime day0 = loc - (loc % 86400);
   return ToSrv(LocToUtc(day0, InpGuardTz));
}

// Saldo zum Tageswechsel = Saldo jetzt minus alle Handels-Deals seit dem Wechsel (auch nach Neustart richtig)
void GuardUpdate()
{
   if(!InpGuardOn) return;
   datetime now = TimeCurrent();
   datetime d0 = GuardDayStartSrv(now);
   string key = TimeToString(d0, TIME_DATE | TIME_MINUTES);
   if(key == gGuardDay) return;
   double since = 0;
   if(HistorySelect(d0, now + 60))
   {
      int n = HistoryDealsTotal();
      for(int i = 0; i < n; i++)
      {
         ulong tk = HistoryDealGetTicket(i);
         if(tk == 0) continue;
         long ty = HistoryDealGetInteger(tk, DEAL_TYPE);
         if(ty != DEAL_TYPE_BUY && ty != DEAL_TYPE_SELL) continue;
         since += HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_SWAP) +
                  HistoryDealGetDouble(tk, DEAL_COMMISSION) + HistoryDealGetDouble(tk, DEAL_FEE);
      }
   }
   gGuardStartBal = AccountInfoDouble(ACCOUNT_BALANCE) - since;
   gGuardDay = key;
   gGuardHit = false;
}

double GuardRoom()
{
   if(!InpGuardOn || gGuardDay == "") return NA;
   return AccountInfoDouble(ACCOUNT_EQUITY) - (gGuardStartBal - gAcct * InpGuardPct / 100.0);
}

void GuardTick()
{
   if(!InpGuardOn) return;
   GuardUpdate();
   double room = GuardRoom();
   if(!gGuardHit && !IsNa(room) && room <= 0)
   {
      gGuardHit = true;
      PrintFormat("IG: Konto-Tagesschutz ausgeloest (Equity %.2f, Saldo Tagesbeginn %.2f, Grenze %.1f %%) - heute kein neuer Trade",
                  AccountInfoDouble(ACCOUNT_EQUITY), gGuardStartBal, InpGuardPct);
   }
   if(gGuardHit && TimeCurrent() >= gGuardNextTry && FindPos() != 0)
      if(!ClosePos("Konto-Tagesschutz")) gGuardNextTry = TimeCurrent() + 10;
}

// Trailing-Hoechststand ueber Neustarts behalten (je Konto und Magic, nur live)
string PeakKey(const string s) { return StringFormat("IG_%I64d_%I64d_%s", AccountInfoInteger(ACCOUNT_LOGIN), InpMagic, s); }
void PeakSave()
{
   if(MQLInfoInteger(MQL_TESTER)) return;
   GlobalVariableSet(PeakKey("pe"), gPeakEod);
   GlobalVariableSet(PeakKey("pi"), gPeakId);
}
void PeakLoad()
{
   if(MQLInfoInteger(MQL_TESTER)) return;
   if(GlobalVariableCheck(PeakKey("pe"))) gPeakEod = MathMax(gPeakEod, GlobalVariableGet(PeakKey("pe")));
   if(GlobalVariableCheck(PeakKey("pi"))) gPeakId  = MathMax(gPeakId,  GlobalVariableGet(PeakKey("pi")));
}

// Geplantes Risiko je Position (fuer R in der Trade-CSV statt des Soll-Risikos)
long     gRkPos[];
double   gRkAmt[];
void RiskRemember(const long pid, const double amt)
{
   int k = ArraySize(gRkPos);
   ArrayResize(gRkPos, k + 1); ArrayResize(gRkAmt, k + 1);
   gRkPos[k] = pid; gRkAmt[k] = amt;
}
double RiskOf(const long pid)
{
   for(int i = ArraySize(gRkPos) - 1; i >= 0; i--) if(gRkPos[i] == pid) return gRkAmt[i];
   return 0.0;
}

// Tagesbilanz aus der Historie (nur eigene Deals): Ergebnis, Einstiege, Verluste
void DayDeals(const datetime fromSrv, double &realized, int &entries, int &losses)
{
   realized = 0; entries = 0; losses = 0;
   if(!HistorySelect(fromSrv, TimeCurrent() + 60)) return;
   int n = HistoryDealsTotal();
   for(int i = 0; i < n; i++)
   {
      ulong tk = HistoryDealGetTicket(i);
      if(tk == 0) continue;
      if(HistoryDealGetInteger(tk, DEAL_MAGIC) != InpMagic) continue;
      if(HistoryDealGetString(tk, DEAL_SYMBOL) != _Symbol) continue;
      long en = HistoryDealGetInteger(tk, DEAL_ENTRY);
      double pr = HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_SWAP) + HistoryDealGetDouble(tk, DEAL_COMMISSION);
      realized += pr;
      if(en == DEAL_ENTRY_IN) entries++;
      else if((en == DEAL_ENTRY_OUT || en == DEAL_ENTRY_INOUT || en == DEAL_ENTRY_OUT_BY) && pr < 0) losses++;
   }
}

//--------------------------- Termine ---------------------------
double gNextNewsMin = NA;
bool   gNewsBlock = false;

datetime DailyTs(const int hhmm, const datetime utcRef)
{
   datetime loc = ToLoc(utcRef, InpNewsTz);
   datetime day0 = loc - (loc % 86400);
   return LocToUtc(day0 + (hhmm / 100) * 3600 + (hhmm % 100) * 60, InpNewsTz);
}

void NewsCheck(const datetime ts, const datetime openUtc, const datetime closeUtc)
{
   if(closeUtc >= ts - InpNewsBuf * 60 && openUtc <= ts + InpNewsBuf * 60) gNewsBlock = true;
   double dm = (double)(ts - closeUtc) / 60.0;
   if(dm >= 0 && (IsNa(gNextNewsMin) || dm < gNextNewsMin)) gNextNewsMin = dm;
}

void NewsScan(const datetime openUtc, const datetime closeUtc)
{
   gNewsBlock = false;
   gNextNewsMin = NA;
   for(int i = 0; i < ArraySize(gNews); i++) NewsCheck(gNews[i], openUtc, closeUtc);
   if(InpDaily1On) NewsCheck(DailyTs(InpDaily1, closeUtc), openUtc, closeUtc);
   if(InpDaily2On) NewsCheck(DailyTs(InpDaily2, closeUtc), openUtc, closeUtc);
}

//--------------------------- v6: Session-Marken (Liquiditaet) ---------------------------
// Fenster w: 0 = Server-Tag, 1 = Asien 00:00-06:00 UTC, 2 = London 08:00-13:00 London, 3 = New York 09:30-16:00 NY
// Marke 2*w = Hoch, 2*w+1 = Tief der letzten FERTIGEN Fenster-Instanz. Nur fertige 5-min-Kerzen.
bool     gLwIn[4];
long     gLwKey[4];
double   gLwH[4], gLwL[4];
double   gLvP[8];
bool     gLvLive[8];
datetime cSwUpT = 0, cSwDnT = 0;     // Schlusszeit (UTC) der letzten Sweep-Kerze: Up = Hoch geholt, Dn = Tief geholt
double   cSwUpX = NA, cSwDnX = NA;   // Extrem dieser Kerze (Hoch bzw. Tief)

bool LvUse(const int w)
{
   if(w == 0) return InpLvDay;
   if(w == 1) return InpLvAsia;
   if(w == 2) return InpLvLon;
   return InpLvNy;
}

// v6 ADR: Mittel der Spannen (Hoch - Tief) der letzten fertigen Server-Tage
double   gAdrRing[];
int      gAdrCnt = 0, gAdrPos = 0;
double   cAdr = NA;

void AdrPush(const double rg)
{
   int n = ArraySize(gAdrRing);
   if(n < 1 || rg <= 0) return;
   gAdrRing[gAdrPos] = rg;
   gAdrPos = (gAdrPos + 1) % n;
   if(gAdrCnt < n) gAdrCnt++;
   double s = 0;
   for(int k = 0; k < gAdrCnt; k++) s += gAdrRing[k];
   cAdr = gAdrCnt >= MathMin(10, n) ? s / gAdrCnt : NA;
}

void LevelStep(const MqlRates &r)
{
   datetime utc = ToUtc(r.time);
   datetime lon = ToLoc(utc, TZ_LON);
   datetime ny  = ToLoc(utc, TZ_NY);
   int mU = (int)((utc % 86400) / 60);
   int mL = (int)((lon % 86400) / 60);
   int mN = (int)((ny % 86400) / 60);
   bool wIn[4];
   long wKey[4];
   wIn[0] = true;                   wKey[0] = (long)(r.time / 86400);
   wIn[1] = mU < 360;               wKey[1] = (long)(utc / 86400);
   wIn[2] = mL >= 480 && mL < 780;  wKey[2] = (long)(lon / 86400);
   wIn[3] = mN >= 570 && mN < 960;  wKey[3] = (long)(ny / 86400);

   // 1) Fertige Fenster veroeffentlichen (Werte stammen nur aus frueheren Kerzen)
   for(int w = 0; w < 4; w++)
   {
      bool ended = gLwIn[w] && (!wIn[w] || wKey[w] != gLwKey[w]);
      if(ended)
      {
         if(w == 0) AdrPush(gLwH[0] - gLwL[0]);   // fertiger Tag -> ADR
         gLvP[2 * w] = gLwH[w];      gLvLive[2 * w] = true;
         gLvP[2 * w + 1] = gLwL[w];  gLvLive[2 * w + 1] = true;
         gLwIn[w] = false;
      }
   }
   // 2) Diese fertige Kerze gegen die offenen Marken pruefen
   datetime tClose = utc + 300;
   for(int i = 0; i < 8; i++)
   {
      if(!gLvLive[i] || IsNa(gLvP[i]) || !LvUse(i / 2)) continue;
      double P = gLvP[i];
      if(i % 2 == 0)
      {
         if(r.close > P) gLvLive[i] = false;                       // jenseits geschlossen = Marke erledigt
         else if(r.high > P && r.close < P) { cSwUpT = tClose; cSwUpX = r.high; gLvLive[i] = false; }
      }
      else
      {
         if(r.close < P) gLvLive[i] = false;
         else if(r.low < P && r.close > P) { cSwDnT = tClose; cSwDnX = r.low; gLvLive[i] = false; }
      }
   }
   // 3) Laufende Fenster fortschreiben
   for(int w = 0; w < 4; w++)
   {
      if(!wIn[w]) continue;
      if(!gLwIn[w]) { gLwIn[w] = true; gLwKey[w] = wKey[w]; gLwH[w] = r.high; gLwL[w] = r.low; }
      else { gLwH[w] = MathMax(gLwH[w], r.high); gLwL[w] = MathMin(gLwL[w], r.low); }
   }
}

// v6: liegt in Richtung d (1 = long, -1 = short) eine offene Marke zwischen Kurs und Kurs +- reach?
bool LvlBlocked(const int d, const double px, const double reach)
{
   for(int i = 0; i < 8; i++)
   {
      if(!gLvLive[i] || IsNa(gLvP[i]) || !LvUse(i / 2)) continue;
      if(d == 1  && i % 2 == 0 && gLvP[i] > px && gLvP[i] < px + reach) return true;
      if(d == -1 && i % 2 == 1 && gLvP[i] < px && gLvP[i] > px - reach) return true;
   }
   return false;
}

//--------------------------- v6: relatives Tick-Volumen ---------------------------
// Je 5-min-Uhrzeit (Server-Zeit, 288 Slots) die letzten InpVolDays Volumina. Mittel OHNE die aktuelle Kerze.
double   gVolRing[];
int      gVolCnt[288], gVolPos[288];
double   cVol = 0, cVolAvg = NA;       // letzte fertige M5-Kerze: Volumen und Uhrzeit-Mittel
double   cRvUp = NA, cRvDn = NA;       // relatives Volumen der Ausbruchskerze oben/unten
double   gAV = 0, gAVA = 0;            // Signal-Kerze: Summe Volumen, Summe Uhrzeit-Mittel
bool     gAVok = true;

void VolStep(const MqlRates &r)
{
   int slot = (int)((r.time % 86400) / 300);
   int n = gVolCnt[slot];
   double s = 0;
   for(int k = 0; k < n; k++) s += gVolRing[slot * InpVolDays + k];
   cVol = (double)r.tick_volume;
   cVolAvg = (n >= MathMin(10, InpVolDays) && s > 0) ? s / n : NA;
   double rv = IsNa(cVolAvg) ? NA : cVol / cVolAvg;
   datetime tClose = ToUtc(r.time) + 300;
   if(cBUp && cTUp == tClose) cRvUp = rv;   // diese Kerze war der erste Schluss ueber der Opening Range
   if(cBDn && cTDn == tClose) cRvDn = rv;
   gVolRing[slot * InpVolDays + gVolPos[slot]] = cVol;
   gVolPos[slot] = (gVolPos[slot] + 1) % InpVolDays;
   if(gVolCnt[slot] < InpVolDays) gVolCnt[slot]++;
}

//--------------------------- Signal-Zustand ---------------------------
bool     gWarm = true;
bool     gSigPrevInS = false;
datetime gSigPrevOpenT = 0;
bool     gBoTakenL = false, gBoTakenS = false, gUsedL = false, gUsedS = false;
bool     gPrevPbL = false, gPrevPbS = false;
datetime gPbUsedU = 0, gPbUsedD = 0;
bool     gDayBlocked = false;
double   gDayStartBal = 0;
string   gInfo = "";

// Noise-Band
int      gNBk = 0, gNbSlot = -1, gPrevGridKf = -1;
double   gNbHist[];
double   gNbUB = NA, gNbLB = NA;

double SigmaAt(const int k)
{
   double s = 0; int n = 0;
   for(int dd = 0; dd < InpNbDays; dd++)
   {
      if(dd == gNbSlot) continue;
      double v = gNbHist[dd * gNBk + k];
      if(!IsNa(v)) { s += v; n++; }
   }
   return n >= 3 ? s / n : NA;
}

int Coin(const datetime t)
{
   // splitmix64: Zeit + Startwert -> unabhaengige Zufallsrichtung je Signal
   ulong g = 0x9E3779B97F4A7C15;
   ulong x = (ulong)(t / 60) + (ulong)(InpCoinSeed + 1) * g;
   x = (x ^ (x >> 30)) * (ulong)0xBF58476D1CE4E5B9;
   x = (x ^ (x >> 27)) * (ulong)0x94D049BB133111EB;
   x ^= (x >> 31);
   return ((x >> 63) == 1) ? 1 : -1;
}

// Signal-Kerze (aus 5-min-Kerzen gebaut)
double   gAO = 0, gAH = 0, gAL = 0, gAC = 0;
datetime gAggStart = 0;
bool     gAggDone = true;

double QtyFor(const double dist, const double riskEff)
{
   double pv = PointValue();
   if(pv <= 0 || dist <= 0 || riskEff <= 0) return 0.0;
   double raw  = riskEff / ((dist + InpCostPts) * pv + InpCommLot);
   double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   double vmin = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double vmax = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   if(step <= 0) step = 0.01;
   double q = MathFloor(raw / step + 1e-9) * step;
   if(InpMaxQty > 0) q = MathMin(q, InpMaxQty);
   if(vmax > 0) q = MathMin(q, vmax);
   if(q < vmin) return 0.0;
   return NormalizeDouble(q, VolDigits(step));
}

bool OpenTrade(const int d, const double dist, const double q, const string kind)
{
   double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK), bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double spread = ask - bid;
   // Fix 2026-11-30: Spread-Sperre; Mindestabstand gilt ab der Gegenseite (Bid fuer Long-SL) und inkl. Freeze-Level
   if(InpMaxSpreadR > 0 && spread > InpMaxSpreadR * dist)
   { PrintFormat("IG: Spread %s ueber %.0f %% des Stop-Abstands - kein Trade", DoubleToString(spread, _Digits), InpMaxSpreadR * 100); return false; }
   double minD = (double)MathMax(SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL), SymbolInfoInteger(_Symbol, SYMBOL_TRADE_FREEZE_LEVEL)) * _Point;
   if(dist - spread <= minD) { Print("IG: Stop naeher als der Mindestabstand des Brokers - kein Trade"); return false; }
   double qq = q;
   double vstep = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP), vmin = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   if(vstep <= 0) vstep = 0.01;
   double mg = 0.0, fm = AccountInfoDouble(ACCOUNT_MARGIN_FREE);
   if(OrderCalcMargin(d == 1 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, _Symbol, qq, d == 1 ? ask : bid, mg) && mg > 0 && mg > 0.9 * fm)
   {
      double q2 = NormalizeDouble(MathFloor(qq * 0.9 * fm / mg / vstep + 1e-9) * vstep, VolDigits(vstep));
      if(q2 < vmin) { Print("IG: Margin reicht nicht - kein Trade"); return false; }
      PrintFormat("IG: Margin knapp - Groesse %.2f -> %.2f", qq, q2);
      qq = q2;
   }
   for(int att = 0; att < 2; att++)
   {
      double price = d == 1 ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
      double sl = NormalizeDouble(price - d * dist, _Digits);
      double tp = InpExitMode == X_TP ? NormalizeDouble(price + d * InpRR * dist, _Digits) : 0.0;
      bool ok = d == 1 ? trade.Buy(qq, _Symbol, price, sl, tp, "IG v6 " + kind) : trade.Sell(qq, _Symbol, price, sl, tp, "IG v6 " + kind);
      uint rc = trade.ResultRetcode();
      if(ok && (rc == TRADE_RETCODE_DONE || rc == TRADE_RETCODE_PLACED || rc == TRADE_RETCODE_DONE_PARTIAL))
      {
         gPosDir = d;
         gPosEntry = trade.ResultPrice() > 0 ? trade.ResultPrice() : price;
         gPosRisk = dist;
         gPosOpenUtc = ToUtc(TimeCurrent());
         gPosSess = cOpenT;
         gPosBe = false;
         RiskRemember((long)trade.ResultOrder(), qq * ((dist + InpCostPts) * PointValue() + InpCommLot));
         PrintFormat("IG: %s %s %.2f Lot, Stop-Abstand %s", d == 1 ? "LONG" : "SHORT", kind, qq, DoubleToString(dist, _Digits));
         return true;
      }
      PrintFormat("IG: Order abgelehnt: %d %s", rc, trade.ResultRetcodeDescription());
      if(rc != TRADE_RETCODE_REQUOTE && rc != TRADE_RETCODE_PRICE_CHANGED && rc != TRADE_RETCODE_PRICE_OFF) break;
      Sleep(200);   // eine Wiederholung zum frischen Kurs, gleiche Groesse und gleicher Abstand
   }
   return false;
}

// Laufenden Trade auf 5-min-Raster verwalten: neue Session, Session-Ende, Termin, Zeitstopp, Einstand
void ManageM5(const MqlRates &r)
{
   if(FindPos() == 0) { gPosDir = 0; return; }
   SyncPos();
   datetime closeUtc = ToUtc(r.time) + 300;
   bool inSess = cInS && (closeUtc - cOpenT) / 60.0 <= gSessLenE;
   double minsLeft = inSess ? gSessLenE - (closeUtc - cOpenT) / 60.0 : NA;
   if(cOpenT != gPosSess) { ClosePos("Schluss (neue Session)"); return; }
   if(!inSess) { ClosePos("Zeit (Session zu)"); return; }
   if(minsLeft - 5.0 < InpFlatBuf) { ClosePos("Zeit (vor Schluss glattstellen)"); return; }
   if(InpNewsExit)
   {
      NewsScan(ToUtc(r.time), closeUtc);
      if(!IsNa(gNextNewsMin) && gNextNewsMin - 5.0 < InpNewsBuf) { ClosePos("News"); return; }
   }
   if((closeUtc - gPosOpenUtc) / 60.0 >= InpMaxHold) { ClosePos("Zeit (Zeitstopp)"); return; }
   if(InpBeAt > 0 && !gPosBe && gPosRisk > 0)
   {
      double fav = gPosDir == 1 ? r.high - gPosEntry : gPosEntry - r.low;
      if(fav >= InpBeAt * gPosRisk)
      {
         ulong tk = FindPos();
         double tp = PositionGetDouble(POSITION_TP);
         if(trade.PositionModify(tk, NormalizeDouble(gPosEntry, _Digits), tp))
         {
            gPosBe = true;
            Print("IG: Stop auf Einstand");
         }
      }
   }
}

// Auswertung zum Schluss einer Signal-Kerze (entspricht einer Chart-Kerze im Indikator)
void SignalStep(const datetime closeSrv, const datetime openSrv)
{
   datetime closeUtc = ToUtc(closeSrv), openUtc = ToUtc(openSrv);
   double close = gAC, open = gAO;
   bool inSRaw = cInS;
   datetime sOpenT = cOpenT;
   bool newSess = inSRaw && (!gSigPrevInS || sOpenT != gSigPrevOpenT);
   double minsIn = inSRaw ? (closeUtc - sOpenT) / 60.0 : NA;
   // Datum der laufenden Session, vor dem Open das Datum der kommenden (Korrektur 2026-11-07)
   string sessDate = inSRaw ? DateStr(ToLoc(sOpenT, gTz)) : DateStr(ToLoc(closeUtc, gTz));

   if(newSess)
   {
      gSessLenE = gSessLen;
      for(int i = 0; i < ArraySize(gEarly); i++)
         if(StringSubstr(gEarly[i], 0, 10) == sessDate)
         {
            datetime t = ParseDateTime(gEarly[i]);
            if(t > 0) { MqlDateTime s; TimeToStruct(t, s); gSessLenE = (s.hour * 60 + s.min - gStartMin + 1440) % 1440; }
         }
      gDayBlocked = false;
      for(int i = 0; i < ArraySize(gNoDays); i++)
         if(StringSubstr(gNoDays[i], 0, 10) == sessDate) gDayBlocked = true;
      gBoTakenL = false; gBoTakenS = false;
      gPbUsedU = 0; gPbUsedD = 0;
      gNbSlot = (gNbSlot + 1) % InpNbDays;
      for(int k = 0; k < gNBk; k++) gNbHist[gNbSlot * gNBk + k] = NA;
      gNbUB = NA; gNbLB = NA;
      double bal = AccountInfoDouble(ACCOUNT_BALANCE);
      gDayStartBal = bal;
      gPeakEod = MathMax(gPeakEod, bal);
      PeakSave();
   }
   bool inSess = inSRaw && minsIn <= gSessLenE;
   double minsLeft = inSess ? gSessLenE - minsIn : NA;
   bool orDone = inSess && cOD;
   int sigTf = (int)InpSigTf;

   // Termine (Ausstieg eine Kerze frueher, damit er auch auf 30/60 min rechtzeitig kommt)
   NewsScan(openUtc, closeUtc);
   bool newsCut  = InpNewsExit && !IsNa(gNextNewsMin) && gNextNewsMin - sigTf < InpNewsBuf;
   bool newsSoon = !IsNa(gNextNewsMin) && gNextNewsMin <= InpNewsBuf + sigTf;

   // Basisdaten zur Zeit des Kerzenschlusses (nur fertige Kerzen)
   double atr  = BufAt(hAtr, 0, InpBaseTf, closeSrv, 0);
   double adx  = BufAt(hAdx, 0, InpBaseTf, closeSrv, 0);
   double hE   = BufAt(hHtf, 0, InpHtfTf, closeSrv, 0);
   double hE2  = BufAt(hHtf, 0, InpHtfTf, closeSrv, 1);
   double dC1  = CloseAt(PERIOD_D1, closeSrv, 0);
   double dS20 = BufAt(hD20, 0, PERIOD_D1, closeSrv, 0);
   double dS50 = BufAt(hD50, 0, PERIOD_D1, closeSrv, 0);
   double dAtr = BufAt(hDAtr, 0, PERIOD_D1, closeSrv, 0);
   if(IsNa(atr)) atr = 0.0;

   // Noise-Band nur zu Raster-Zeiten: ein Rasterpunkt wurde in dieser Kerze ueberschritten (Korrektur fuer 1h)
   double minsClose = inSess ? (closeUtc - sOpenT) / 60.0 : NA;
   int gridKf = inSess ? (int)MathFloor(minsClose / InpGridMin + 1e-9) : -1;
   bool gridNow = inSess && gridKf >= 1 && (newSess || gridKf != gPrevGridKf);
   if(gridNow && gridKf < gNBk && gNbSlot >= 0 && !IsNa(cSO) && cSO > 0)
   {
      double sg = SigmaAt(gridKf);
      double ref = IsNa(cPC) ? cSO : cPC;
      double refHi = MathMax(cSO, ref), refLo = MathMin(cSO, ref);
      gNbUB = IsNa(sg) ? NA : refHi * (1 + InpNbMult * sg);
      gNbLB = IsNa(sg) ? NA : refLo * (1 - InpNbMult * sg);
      gNbHist[gNbSlot * gNBk + gridKf] = MathAbs(close / cSO - 1);
   }
   bool useNB = InpEntry == E_NB, useBO = InpEntry == E_BO || InpEntry == E_BOTH, usePB = InpEntry == E_PB || InpEntry == E_BOTH;
   bool trailOn = InpExitMode == X_TRAIL;
   bool nbL = orDone && gridNow && !IsNa(gNbUB) && close > gNbUB;
   bool nbS = orDone && gridNow && !IsNa(gNbLB) && close < gNbLB;
   double trailL = IsNa(gNbUB) ? cVwap : MathMax(gNbUB, IsNa(cVwap) ? gNbUB : cVwap);
   double trailS = IsNa(gNbLB) ? cVwap : MathMin(gNbLB, IsNa(cVwap) ? gNbLB : cVwap);

   // Tages-Bias (R8): Luecke + Tagestrend + Richtung der Opening Range (wenn breit); Termin-Tag = neutral
   bool isEvent = false;
   for(int i = 0; i < ArraySize(gNewsDays); i++) if(gNewsDays[i] == sessDate) isEvent = true;
   double gapNow = inSess ? (IsNa(cPC) || IsNa(cSO) ? NA : cSO - cPC) : (IsNa(cLastC) ? NA : close - cLastC);
   int bGap = (IsNa(dAtr) || dAtr <= 0 || IsNa(gapNow)) ? 0 : gapNow >= 0.25 * dAtr ? 1 : gapNow <= -0.25 * dAtr ? -1 : 0;
   bool trendOk = !IsNa(dC1) && !IsNa(dS20) && !IsNa(dS50);
   int bTrend = !trendOk ? 0 : (dC1 > dS20 && dS20 > dS50) ? 1 : (dC1 < dS20 && dS20 < dS50) ? -1 : 0;
   int bOr = (inSess && orDone && cOW) ? (cOC > cSO ? 1 : cOC < cSO ? -1 : 0) : 0;
   int bias = isEvent ? 0 : bGap + bTrend + bOr;

   // Filter
   bool htfUp = !IsNa(hE) && !IsNa(hE2) && close > hE && hE > hE2;
   bool htfDn = !IsNa(hE) && !IsNa(hE2) && close < hE && hE < hE2;
   double dRef = !IsNa(cPC) ? cPC : (!IsNa(cSO) ? cSO : close);
   double openRef = IsNa(cPC) ? cSO : cPC;
   double openRet = (orDone && !IsNa(openRef)) ? cOC - openRef : 0.0;
   bool dUp = InpDayDir == D_OFF ? true : InpDayDir == D_EMA ? cEmaF > cEmaS : InpDayDir == D_OPEN ? openRet > 0 : close > dRef;
   bool dDn = InpDayDir == D_OFF ? true : InpDayDir == D_EMA ? cEmaF < cEmaS : InpDayDir == D_OPEN ? openRet < 0 : close < dRef;
   bool vUp = inSess && !IsNa(cVwap) && close > cVwap;
   bool vDn = inSess && !IsNa(cVwap) && close < cVwap;
   bool adxOk = !InpUseAdx || (!IsNa(adx) && adx >= InpAdxThr);
   bool filtL = htfUp && dUp && vUp && adxOk && (!InpUseBias || bias > -2);
   bool filtS = htfDn && dDn && vDn && adxOk && (!InpUseBias || bias < 2);

   // Ausloeser (Ereignisse aus der 5-min-Basis)
   if(newSess) { gBoTakenL = false; gBoTakenS = false; }
   bool lastUp = cBUp && (!cBDn || cTUp > cTDn);
   bool lastDn = cBDn && (!cBUp || cTDn > cTUp);
   bool boL = orDone && cBUp && !cBDn && !gBoTakenL && close > cOH && (closeUtc - cTUp) <= InpBoFresh * 60;
   bool boS = orDone && cBDn && !cBUp && !gBoTakenS && close < cOL && (closeUtc - cTDn) <= InpBoFresh * 60;
   int pbWin = MathMax(InpPbMin, sigTf);   // mindestens eine Signal-Kerze (Korrektur fuer 1h)
   bool pbL = orDone && lastUp && cTcU > gPbUsedU && (closeUtc - cTcU) <= pbWin * 60 && close > open && close > cEmaF;
   bool pbS = orDone && lastDn && cTcD > gPbUsedD && (closeUtc - cTcD) <= pbWin * 60 && close < open && close < cEmaF;
   // v6 Volumen-Filter: Ausbruch = Volumen der Ausbruchskerze, sonst Volumen der Signal-Kerze
   double rvSig = (gAVok && gAVA > 0) ? gAV / gAVA : NA;
   bool vSigOk = !InpVolOn || (!IsNa(rvSig) && rvSig >= InpVolMin);
   if(InpVolOn)
   {
      boL = boL && !IsNa(cRvUp) && cRvUp >= InpVolMin;
      boS = boS && !IsNa(cRvDn) && cRvDn >= InpVolMin;
      pbL = pbL && vSigOk; pbS = pbS && vSigOk;
      nbL = nbL && vSigOk; nbS = nbS && vSigOk;
   }
   double extAtr = (atr > 0 && !IsNa(cVwap)) ? (close - cVwap) / atr : 0.0;
   bool extOkL = extAtr <= InpMaxExt;
   bool extOkS = -extAtr <= InpMaxExt;
   bool trigL = (useBO && boL) || (usePB && pbL) || (useNB && nbL);
   bool trigS = (useBO && boS) || (usePB && pbS) || (useNB && nbS);
   if(InpSweepMode == 2) { trigL = false; trigS = false; }   // v6: nur Sweep

   bool inLunch  = InpUseLunch && inSess && minsIn >= gLunchA && minsIn < gLunchB;
   bool gateTime = inSess && orDone && !inLunch && minsLeft >= InpMinLeft && !gNewsBlock && !newsSoon && !gDayBlocked;
   bool tfOk = sigTf <= 60 && (!(useNB || trailOn) || InpGridMin >= sigTf);

   // Risiko und Tageslimits aus den eigenen Deals der laufenden Session
   double realized = 0; int entries = 0, losses = 0;
   if(!gWarm && inSRaw) DayDeals(ToSrv(sOpenT), realized, entries, losses);
   double openRisk = gWarm ? 0.0 : OpenRisk();
   double pnlEff   = MathMin(realized, 0.0);
   double ownRoom  = gAcct * InpDayStopPct / 100.0 + pnlEff - openRisk;
   double propRoom = gAcct * InpPropDayPct / 100.0 + pnlEff - openRisk;
   double bal      = AccountInfoDouble(ACCOUNT_BALANCE);
   double floorDD  = NA;
   if(InpDdMode != DD_OFF && InpDdAmt > 0)
   {
      double peak = InpDdMode == DD_ID ? MathMax(gPeakId, gAcct) : MathMax(gPeakEod, gAcct);
      floorDD = InpDdMode == DD_ST ? gAcct - InpDdAmt : peak - InpDdAmt;
      if(InpDdMode != DD_ST && InpDdLock) floorDD = MathMin(floorDD, gAcct);
   }
   double ddRoom   = IsNa(floorDD) ? NA : bal - floorDD - openRisk;
   double dayBudget = MathMin(ownRoom, propRoom);
   if(!IsNa(ddRoom)) dayBudget = MathMin(dayBudget, ddRoom);
   double guardRoom = gWarm ? NA : GuardRoom();          // Konto-Tagesschutz (alle Positionen, Equity)
   if(!IsNa(guardRoom)) dayBudget = MathMin(dayBudget, guardRoom);
   double riskWanted = gAcct * InpRiskPct / 100.0;
   double kDD = InpDdMode == DD_ID ? InpRR + 1.0 : 1.0;
   double riskCap = IsNa(ddRoom) ? riskWanted : ddRoom / (kDD * InpMaxLoss + 1.0);
   double riskEff = MathMax(0.0, MathMin(MathMin(riskWanted, riskCap), dayBudget));
   bool consHit = false;
   if(InpConsOn)
   {
      double cF = InpConsPct / 100.0, totProf = gDayStartBal - gAcct;
      if(totProf > 0 && cF < 1.0) consHit = realized >= cF * totProf / (1.0 - cF);
   }
   bool riskOk = dayBudget > 0 && riskEff > 0 && entries < InpMaxSig && losses < InpMaxLoss && !consHit && !gGuardHit && !gTzBad;
   bool gates  = tfOk && atr > 0 && gateTime && riskOk;
   bool readyL = gates && filtL && trigL && extOkL;
   bool readyS = gates && filtS && trigS && extOkS;

   // Stop-Abstand: ATR oder weiter von ATR und Swing, immer 0,5-4 ATR
   double atrDist = InpAtrMult * atr;
   double distL = atrDist, distS = atrDist;
   if(InpStopMode == SM_WIDE)
   {
      int n = MathMax(2, InpSwingMin / 5);
      int s0 = iBarShift(_Symbol, PERIOD_M5, closeSrv - 300, false);
      if(s0 >= 0)
      {
         int lo = iLowest(_Symbol, PERIOD_M5, MODE_LOW, n, s0);
         int hi = iHighest(_Symbol, PERIOD_M5, MODE_HIGH, n, s0);
         if(lo >= 0) distL = MathMax(atrDist, close - iLow(_Symbol, PERIOD_M5, lo) + 0.1 * atr);
         if(hi >= 0) distS = MathMax(atrDist, iHigh(_Symbol, PERIOD_M5, hi) - close + 0.1 * atr);
      }
   }
   distL = MathMin(MathMax(distL, 0.5 * atr), 4.0 * atr);
   distS = MathMin(MathMax(distS, 0.5 * atr), 4.0 * atr);

   // v6 Sweep: eine 5-min-Kerze in dieser Signal-Kerze hat eine Marke geholt und wieder innerhalb geschlossen -> Gegenrichtung
   bool swL = InpSweepMode > 0 && !IsNa(cSwDnX) && cSwDnT > openUtc && cSwDnT <= closeUtc;
   bool swS = InpSweepMode > 0 && !IsNa(cSwUpX) && cSwUpT > openUtc && cSwUpT <= closeUtc;
   if(swL && swS) { swL = false; swS = false; }
   double swDistL = swL ? MathMin(MathMax(close - cSwDnX + 0.1 * atr, 0.5 * atr), 4.0 * atr) : atrDist;
   double swDistS = swS ? MathMin(MathMax(cSwUpX - close + 0.1 * atr, 0.5 * atr), 4.0 * atr) : atrDist;
   bool swReadyL = gates && swL && extOkL && vSigOk;
   bool swReadyS = gates && swS && extOkS && vSigOk;

   // v6 ADR-Filter: Long braucht Platz bis Tagestief + ADR, Short bis Tageshoch - ADR
   if(InpAdrOn)
   {
      bool haveAdr = !IsNa(cAdr) && cAdr > 0 && gLwIn[0];
      double roomL = haveAdr ? gLwL[0] + cAdr - close : 0.0;
      double roomS = haveAdr ? close - (gLwH[0] - cAdr) : 0.0;
      double need = InpAdrFac * InpRR;
      if(!haveAdr || roomL < need * distL)   readyL = false;
      if(!haveAdr || roomS < need * distS)   readyS = false;
      if(!haveAdr || roomL < need * swDistL) swReadyL = false;
      if(!haveAdr || roomS < need * swDistS) swReadyS = false;
   }

   // v6 Marken als Hindernis: offene Hoch-Marke vor dem Long-Ziel bzw. Tief-Marke vor dem Short-Ziel
   if(InpLvlRoomOn)
   {
      double fRoom = InpLvlRoomFac * InpRR;
      if(LvlBlocked(1, close, fRoom * distL))     readyL = false;
      if(LvlBlocked(-1, close, fRoom * distS))    readyS = false;
      if(LvlBlocked(1, close, fRoom * swDistL))   swReadyL = false;
      if(LvlBlocked(-1, close, fRoom * swDistS))  swReadyS = false;
   }

   // Laufender Trade: neue Session, Termin, Trail zum Raster
   bool hasPos = !gWarm && FindPos() != 0;
   if(hasPos)
   {
      SyncPos();
      if(newSess) hasPos = !ClosePos("Schluss (neue Session)");
      else if(newsCut) hasPos = !ClosePos("News");
      else if(trailOn && gridNow && ((gPosDir == 1 && !IsNa(trailL) && close < trailL) || (gPosDir == -1 && !IsNa(trailS) && close > trailS)))
      hasPos = !ClosePos("Trail");
   }

   // Neues Signal: eine Lage gibt nur ein Signal, bis sie endet; ein neuer Ruecksetzer darf neu ausloesen
   if(!readyL) gUsedL = false;
   if(!readyS) gUsedS = false;
   bool newPbL = usePB && pbL && !gPrevPbL;
   bool newPbS = usePB && pbS && !gPrevPbS;
   bool canSig = !hasPos && !newsCut;
   bool sigL = canSig && readyL && (!gUsedL || newPbL);
   bool sigS = canSig && readyS && (!gUsedS || newPbS) && !sigL;
   // v6 Sweep nur, wenn diese Kerze kein v5-Signal hat
   bool isSw = false;
   if(canSig && !sigL && !sigS)
   {
      if(swReadyL)      { sigL = true; isSw = true; }
      else if(swReadyS) { sigS = true; isSw = true; }
   }
   string status = "";
   if(sigL || sigS)
   {
      int d = sigL ? 1 : -1;
      bool isBo = !isSw && (sigL ? (useBO && boL) : (useBO && boS));
      bool isNb = !isSw && (sigL ? (useNB && nbL) : (useNB && nbS));
      string kind = isSw ? "Sweep" : isBo ? "Ausbruch" : isNb ? "Noise-Band" : "Ruecksetzer";
      if(!isSw)
      {
         if(sigL) { gUsedL = true; gPbUsedU = cTcU; if(isBo) gBoTakenL = true; }
         else     { gUsedS = true; gPbUsedD = cTcD; if(isBo) gBoTakenS = true; }
      }
      if(!gWarm)
      {
         int td = InpDirMode == DIR_COIN ? Coin(closeSrv) : d;
         double dist = isSw ? (d == 1 ? swDistL : swDistS) : (td == 1 ? distL : distS);
         double q = QtyFor(dist, riskEff);
         if(q > 0) OpenTrade(td, dist, q, kind + (InpDirMode == DIR_COIN ? " (Muenzwurf)" : ""));
         else PrintFormat("IG: Signal %s, aber Groesse 0 (Stop zu weit fuer das Risiko %.2f)", kind, riskEff);
      }
      status = (sigL ? "SIGNAL LONG " : "SIGNAL SHORT ") + kind;
   }
   else if(hasPos) status = "LAEUFT";
   else if(!tfOk) status = "ROT - Signal-Zeiteinheit passt nicht";
   else if(gTzBad) status = "ROT - Server-Zeitzone pruefen (InpSrvTz)";
   else if(gGuardHit) status = "ROT - Konto-Tagesschutz";
   else if(!inSess) status = "ROT - ausserhalb der Session";
   else if(!orDone) status = "ROT - Opening Range laeuft";
   else if(minsLeft < InpMinLeft) status = "ROT - zu spaet fuer 3-4 h";
   else if(gNewsBlock || newsSoon) status = "ROT - Termin";
   else if(gDayBlocked) status = "ROT - Kein-Handel-Tag";
   else if(!riskOk) status = "ROT - Tageslimit / Risiko";
   else if(!filtL && !filtS) status = "ROT - keine klare Richtung";
   else status = "GELB - warten auf Ausloeser";

   if(InpShowInfo && !gWarm && !MQLInfoInteger(MQL_OPTIMIZATION))
   {
      string bt = bias >= 2 ? "BULLISCH" : bias <= -2 ? "BAERISCH" : "NEUTRAL";
      gInfo = StringFormat("IG v6 EA | %s\nBias heute: %s (%d) | Luecke %d Trend %s OR %d%s\nStatus: %s\nATR(15) %s | Risiko %.0f %s | Trades %d/%d Verluste %d/%d\nNaechster Termin: %s",
                           InpDirMode == DIR_COIN ? "MUENZWURF-KONTROLLE" : "Signal-Richtung",
                           bt, bias, bGap, trendOk ? IntegerToString(bTrend) : "?", bOr, isEvent ? " | Termin-Tag" : "",
                           status, DoubleToString(atr, _Digits), riskEff, AccountInfoString(ACCOUNT_CURRENCY),
                           entries, InpMaxSig, losses, InpMaxLoss,
                           IsNa(gNextNewsMin) ? "-" : StringFormat("in %.0f min", gNextNewsMin));
      Comment(gInfo);
   }

   gSigPrevInS = inSRaw;
   gSigPrevOpenT = sOpenT;
   gPrevPbL = pbL;
   gPrevPbS = pbS;
   gPrevGridKf = gridKf;
}

void AggStep(const MqlRates &r)
{
   int sec = (int)InpSigTf * 60;
   datetime start = r.time - (r.time % sec);
   if(start != gAggStart)
   {
      // Luecke in den Daten: die vorige Signal-Kerze wurde nie fertig gemeldet -> jetzt auswerten
      if(!gAggDone && gAggStart > 0) SignalStep(gAggStart + sec, gAggStart);
      gAggStart = start;
      gAO = r.open; gAH = r.high; gAL = r.low;
      gAggDone = false;
      gAV = 0; gAVA = 0; gAVok = true;
   }
   else
   {
      gAH = MathMax(gAH, r.high);
      gAL = MathMin(gAL, r.low);
   }
   gAV += cVol;
   if(IsNa(cVolAvg)) gAVok = false; else gAVA += cVolAvg;
   gAC = r.close;
   if((r.time + 300) % sec == 0)
   {
      SignalStep(r.time + 300, start);
      gAggDone = true;
   }
}

//--------------------------- Ereignisse ---------------------------
datetime gLastM5 = 0, gCurM5 = 0;

bool EnsureHandles()
{
   if(hAtr  == INVALID_HANDLE) hAtr  = iATR(_Symbol, InpBaseTf, InpAtrLen);
   if(hAdx  == INVALID_HANDLE) hAdx  = iADX(_Symbol, InpBaseTf, InpAtrLen);
   if(hHtf  == INVALID_HANDLE) hHtf  = iMA(_Symbol, InpHtfTf, InpHtfLen, 0, MODE_EMA, PRICE_CLOSE);
   if(hD20  == INVALID_HANDLE) hD20  = iMA(_Symbol, PERIOD_D1, 20, 0, MODE_SMA, PRICE_CLOSE);
   if(hD50  == INVALID_HANDLE) hD50  = iMA(_Symbol, PERIOD_D1, 50, 0, MODE_SMA, PRICE_CLOSE);
   if(hDAtr == INVALID_HANDLE) hDAtr = iATR(_Symbol, PERIOD_D1, 14);
   return hAtr != INVALID_HANDLE && hAdx != INVALID_HANDLE && hHtf != INVALID_HANDLE &&
          hD20 != INVALID_HANDLE && hD50 != INVALID_HANDLE && hDAtr != INVALID_HANDLE;
}

// Optimierungs-Kriterium "Custom max": t-Wert des Netto-Ergebnisses je Trade
// (Mittelwert / Standardabweichung * Wurzel(Anzahl)). Unter 30 Trades = 0.
// Bevorzugt stabile Ergebnisse statt einzelner Gluecks-Treffer.
double OnTester()
{
   if(!HistorySelect(0, TimeCurrent())) return 0.0;
   int n = 0;
   double s = 0.0, s2 = 0.0;
   int total = HistoryDealsTotal();
   for(int i = 0; i < total; i++)
   {
      ulong tk = HistoryDealGetTicket(i);
      if(tk == 0) continue;
      long ty = HistoryDealGetInteger(tk, DEAL_TYPE);
      if(ty != DEAL_TYPE_BUY && ty != DEAL_TYPE_SELL) continue;
      long en = HistoryDealGetInteger(tk, DEAL_ENTRY);
      if(en != DEAL_ENTRY_OUT && en != DEAL_ENTRY_INOUT && en != DEAL_ENTRY_OUT_BY) continue;
      double p = HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_SWAP) +
                 HistoryDealGetDouble(tk, DEAL_COMMISSION);
      n++; s += p; s2 += p * p;
   }
   if(n < 30) return 0.0;
   double m = s / n;
   double v = (s2 - n * m * m) / (n - 1);
   if(v <= 0.0) return 0.0;
   return m / MathSqrt(v) * MathSqrt((double)n);
}

int OnInit()
{
   if(!SetupSession()) { Print("IG: Session-Zeiten ungueltig (HH:MM)"); return INIT_PARAMETERS_INCORRECT; }
   if(InpOrMin < 5 || InpOrMin % 5 != 0) { Print("IG: Opening Range muss ein Vielfaches von 5 min sein"); return INIT_PARAMETERS_INCORRECT; }
   ParseLists();
   if(InpVolDays < 1) { Print("IG: InpVolDays muss >= 1 sein"); return INIT_PARAMETERS_INCORRECT; }
   ArrayResize(gVolRing, 288 * InpVolDays);
   ArrayInitialize(gVolRing, 0.0);
   ArrayInitialize(gVolCnt, 0);
   ArrayInitialize(gVolPos, 0);
   if(InpAdrDays < 1) { Print("IG: InpAdrDays muss >= 1 sein"); return INIT_PARAMETERS_INCORRECT; }
   ArrayResize(gAdrRing, InpAdrDays);
   ArrayInitialize(gAdrRing, 0.0);
   gAdrCnt = 0; gAdrPos = 0; cAdr = NA;
   int lenF = MathMax(2, (int)MathRound(InpFastMin / 5.0));
   int lenS = MathMax(3, (int)MathRound(InpSlowMin / 5.0));
   gAF = 2.0 / (lenF + 1.0);
   gAS = 2.0 / (lenS + 1.0);
   ArrayResize(gRngs, 20);
   gNBk = (int)MathCeil(gSessLen / (double)InpGridMin) + 1;
   ArrayResize(gNbHist, InpNbDays * gNBk);
   ArrayInitialize(gNbHist, NA);
   // Fehlende Handles (Tester: Historie noch nicht geladen) werden in OnTick nachgeholt statt abzubrechen
   if(!EnsureHandles()) Print("IG: Indikatoren noch nicht bereit - neuer Versuch beim naechsten Tick");
   for(int i = 0; i < 4; i++) { gLwIn[i] = false; gLwKey[i] = 0; gLwH[i] = 0; gLwL[i] = 0; }
   for(int i = 0; i < 8; i++) { gLvP[i] = NA; gLvLive[i] = false; }
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(30);
   trade.SetTypeFillingBySymbol(_Symbol);
   double bal = AccountInfoDouble(ACCOUNT_BALANCE);
   gAcct = InpAcct > 0 ? InpAcct : bal;
   gDayStartBal = bal;
   gPeakEod = bal;
   gPeakId = AccountInfoDouble(ACCOUNT_EQUITY);
   PeakLoad();
   gTzBad = false;
   if(InpTzCheck && !MQLInfoInteger(MQL_TESTER))
   {
      datetime srv = TimeTradeServer();
      int srvOff = (int)MathRound((double)(srv - TimeGMT()) / 1800.0) * 1800;
      int cfgOff = SrvOffset(srv);
      if(srvOff != cfgOff)
      {
         gTzBad = true;
         PrintFormat("IG: Server-Zeitzone passt nicht: eingestellt GMT%+.1f, Server GMT%+.1f. Kein neuer Trade, bis InpSrvTz stimmt (oder InpTzCheck aus).",
                     cfgOff / 3600.0, srvOff / 3600.0);
      }
   }
   if(PeriodSeconds(_Period) > 300) Print("IG: Hinweis - im Tester am besten auf M5 laufen lassen");
   return INIT_SUCCEEDED;
}

// Schreibt jeden geschlossenen Trade (Zeit, Richtung, Netto, R) als CSV - nur Einzeltest im Tester
void DumpTrades()
{
   if(InpDumpTag == "" || !MQLInfoInteger(MQL_TESTER) || MQLInfoInteger(MQL_OPTIMIZATION)) return;
   if(!HistorySelect(0, TimeCurrent())) return;
   int fh = FileOpen("QL_" + InpDumpTag + ".csv", FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_COMMON, ';');
   if(fh == INVALID_HANDLE) { Print("IG: CSV nicht schreibbar"); return; }
   double riskUsd = gAcct * InpRiskPct / 100.0;
   FileWrite(fh, "time", "dir", "net", "R", "volume");
   int total = HistoryDealsTotal();
   for(int i = 0; i < total; i++)
   {
      ulong tk = HistoryDealGetTicket(i);
      if(tk == 0) continue;
      long ty = HistoryDealGetInteger(tk, DEAL_TYPE);
      if(ty != DEAL_TYPE_BUY && ty != DEAL_TYPE_SELL) continue;
      long en = HistoryDealGetInteger(tk, DEAL_ENTRY);
      if(en != DEAL_ENTRY_OUT && en != DEAL_ENTRY_INOUT && en != DEAL_ENTRY_OUT_BY) continue;
      double p = HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_SWAP) +
                 HistoryDealGetDouble(tk, DEAL_COMMISSION);
      double rk = RiskOf(HistoryDealGetInteger(tk, DEAL_POSITION_ID));   // Fix 2026-11-30: echtes Risiko je Trade
      if(rk <= 0) rk = riskUsd;
      FileWrite(fh, TimeToString((datetime)HistoryDealGetInteger(tk, DEAL_TIME), TIME_DATE | TIME_MINUTES),
                ty == DEAL_TYPE_SELL ? "long" : "short", DoubleToString(p, 2),
                DoubleToString(rk > 0 ? p / rk : 0.0, 4),
                DoubleToString(HistoryDealGetDouble(tk, DEAL_VOLUME), 2));
   }
   FileClose(fh);
}

void OnDeinit(const int reason)
{
   DumpTrades();
   Comment("");
   IndicatorRelease(hAtr); IndicatorRelease(hAdx); IndicatorRelease(hHtf);
   IndicatorRelease(hD20); IndicatorRelease(hD50); IndicatorRelease(hDAtr);
}

void OnTick()
{
   double eqNow = AccountInfoDouble(ACCOUNT_EQUITY);
   if(eqNow > gPeakId) { gPeakId = eqNow; PeakSave(); }
   GuardTick();
   if(!EnsureHandles()) return;
   LogPointValue();
   datetime cur = iTime(_Symbol, PERIOD_M5, 0);
   if(cur == 0 || cur == gCurM5) return;
   gCurM5 = cur;
   datetime from = gLastM5 > 0 ? gLastM5 + 1 : cur - (datetime)InpWarmDays * 86400;
   MqlRates rr[];
   int n = CopyRates(_Symbol, PERIOD_M5, from, cur - 1, rr);
   if(n <= 0) return;
   bool warmRun = (gLastM5 == 0);
   for(int i = 0; i < n; i++)
   {
      if(rr[i].time <= gLastM5) continue;
      gWarm = warmRun || (i < n - 1);   // nur die juengste fertige Kerze darf handeln
      CoreStep(rr[i]);
      LevelStep(rr[i]);
      VolStep(rr[i]);
      if(!gWarm) ManageM5(rr[i]);
      AggStep(rr[i]);
      gLastM5 = rr[i].time;
   }
   gWarm = false;
}
