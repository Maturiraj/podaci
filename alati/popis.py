from preuzmi import *
import collections
def table(file,cols,records):
 with open('podaci/'+file+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(cols);w.writerows(records)
status={}
for line in open('dohvat.log'):
 state,url=line.strip().split(' ',1);status[url]=state
files=[];index=[];errors=[];count=collections.defaultdict(collections.Counter);used=set()
for rok,t,u,src in rows:
 k=code(u)
 idx=p.Path('indeks',k+'.json')
 current=json.loads(idx.read_text()) if idx.exists() else {}
 info=current.get('files',[])
 ext=u.split('.')[-1].lower()
 kind='ZIP' if ext=='zip' else 'PDF' if ext=='pdf' else 'Drive'
 if 'prag' in u.lower():kind='Pragovi'
 elif 'distraktor' in u.lower() or '/analiz' in u.lower():kind='Analiza'
 elif not t:kind='Prazna oznaka'
 elif 'probni' in rok.lower():kind='Probni'
 elif re.search('glu|glazb',u+t,re.I):kind='Glazbena umjetnost'
 elif 'ljetni_rok.zip' in u or 'jesenski_rok.zip' in u:kind='Rezultati'
 result='OK' if info else status.get(u,'nije dohvaćeno')
 if info and kind=='Glazbena umjetnost':result='PDF bez glazbe'
 record=[k,rok,t,kind,result,len(info),current.get('sha256',''),u,src]
 index.append(record)
 if not info:errors.append(record)
 count[rok]['sve']+=1
 count[rok]['ok']+=bool(info)
 count[rok]['pdf']+=sum(1 for n,b,h in info if n.lower().endswith('.pdf'))
 if u not in used:
  for name,n,h in info:
   obj=p.Path('objekti',h[:2],h)
   assert obj.stat().st_size==n
   files.append([k,name,n,h])
 used.add(u)
cols=['ID','Rok','Oznaka NCVVO','Vrsta ili signal','Dohvat','Broj priloga','SHA256 paketa','URL','Objava']
table('Paketi',cols,index);table('Nedostupno',cols,errors)
table('Datoteke',['ID paketa','Naziv u izvorniku','Bajtovi','SHA256 datoteke'],files)
table('Pokrivenost',['Rok','Poveznice','Dohvaćeno redaka','Bez dohvata','PDF s ponavljanjima'],[[rok,n['sve'],n['ok'],n['sve']-n['ok'],n['pdf']] for rok,n in count.items()])
print(len(index),len(used),len(files),len({r[3] for r in files}),len({r[0] for r in errors}),collections.Counter({k:len({r[0] for r in errors if r[3]==k}) for k in set(r[3] for r in errors)}))
