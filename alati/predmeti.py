from preuzmi import *
import collections
def table(file,cols,records):
 with open(file,'w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(cols);w.writerows(records)
plans=json.load(open('podaci/plan.json'))
def classify(label):
 t=' '.join(label.lower().split())
 if t.startswith('talijanski') and ('materinski' in t or 'književnost' in t):return 'ITA'
 for x in plans:
  k=x['id'].split('-')[0]
  if t and t.split()[0]==x['name'].lower().split()[0]:
   if x['level']:
    if 'viša' in t or t.endswith(' a'):return k+'-A'
    if 'osnov' in t or 'osnvna' in t or t.endswith(' b'):return k+'-B'
   return k
 return ''
groups=collections.defaultdict(list)
records=list(csv.reader(open('podaci/Paketi.csv',encoding='utf-8-sig')))[1:]
allrows=[]
for key,rok,title,kind,status,n,sha,url,ref in records:
 k=classify(title)
 if not k:continue
 year=int(re.search(r'/(\d{4})',rok)[1])
 session='I' if 'prvi' in rok or 'ljetni' in rok else 'II' if 'drugi' in rok or 'jesenski' in rok else 'zimski'
 hist='stara razina' if k=='HRV' and 'razina' in title else ''
 row=[k,year,session,title,kind,hist,key,status,url,ref]
 groups[k].append(row);allrows.append(row)
folder=p.Path('rokovi');folder.mkdir(exist_ok=True)
head=['Šifra','Godina','Rok','Izvorna oznaka','Vrsta ili signal','Napomena','ID paketa','Dohvat','URL','Objava']
for code,data in groups.items():table(folder/(code+'.csv'),head,data)
table('podaci/Po-predmetu.csv',head,allrows)
for plan in plans:
 k=plan['id'];f=p.Path('predmeti',k+'.md')
 assert k in groups
 text=f.read_text().split('\n## Povezani rokovi')[0]
 data=groups[k];pack=[r for r in data if r[4] in ['ZIP','Glazbena umjetnost'] and r[7] in ['OK','PDF bez glazbe']]
 text+='\n## Povezani rokovi\n\n[Popis izvornih poveznica za ovaj plan](../rokovi/'+k+'.csv) · '+str(len(set(r[6] for r in pack)))+' različitih preuzetih paketa. Broj uključuje prijevode i priloge. Usporedi oznaku razine i jezik na naslovnici prije upotrebe.\n'
 if k=='HRV':text+='\nStarije razine A i B služe za vježbanje pojedinačnih vještina. Format aktualnog ispita određuje katalog za 2027.\n'
 f.write_text(text)
print('Upareno',len(allrows),'od',len(records),'redaka.',len(groups),'skupina.')

