import re,sys,datetime as dt
# gaps.py log : Zeitstempel (Testzeit) der 'Kauf fehlgeschlagen'-Zeilen je Tag, Abstaende, Anzahl
d={}
for l in open(sys.argv[1],encoding='utf-8'):
    m=re.search(r'(\d{4}\.\d\d\.\d\d \d\d:\d\d:\d\d)\s+(Kauf fehlgeschlagen|LONG er|Wiederholversuche)',l)
    if m: d.setdefault(m.group(1)[:10],[]).append((dt.datetime.strptime(m.group(1),'%Y.%m.%d %H:%M:%S'),m.group(2)))
days=sorted(d); mins=[];cnt=[]
for k in days:
    f=[t for t,x in d[k] if x=='Kauf fehlgeschlagen']
    cnt.append(len(f)); mins+= [(b-a).total_seconds() for a,b in zip(f,f[1:])]
print('Tage',len(days),'Fehlversuche je Tag min/max',min(cnt),max(cnt),'kleinster Abstand s',min(mins) if mins else None,'Aufgebraucht-Zeilen',sum(x=='Wiederholversuche' for k in d for _,x in d[k]),'LONG',sum(x=='LONG er' for k in d for _,x in d[k]))
