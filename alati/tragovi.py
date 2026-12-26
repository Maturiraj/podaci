"""Pronađi kandidate za uredničku provjeru. Ne izvodi zaključke o točnosti odgovora."""
import csv,json,fitz,re,os,collections
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
def read(f):return list(csv.reader(open('podaci/'+f+'.csv',encoding='utf-8-sig')))[1:]
def terms(t):
 return set(re.findall(r'[^\W\d_]{5,}',t.lower()))-set('pitanje pitanja rješenja ispit ispita ispiti ispitna ispitni ispitne ispitnih primjeri primjer primjera zadaci zadatci zadatka zadataka zadatak zadatke odgovor odgovori odgovora točan točnog ponuđenih priprema prijenos analiza prvom drugi točno pišite čitanje pisanje slušanje ulomak teksta tekst tekstu teksta tekstovi tekstova dijela prema kroz nakon velikog ovoga drugog oblik razini razina glagoli možeš sljedeće sljedeći navedi uvod vrste vrste pojmovi opći podataka pristup podjela odnosi prikaz primjena područje područja pisanja argumentacija zadatku djela jezika jezik jeziku engleski hrvatski hrvatskoga hrvatskom među drugi dijelovi izlaz vrijeme sustav razlike pristup zadatcima'.split())
plans={x['id']:[(z['i'],z['t'],terms(z['t'])) for z in x['a']] for x in json.load(open('podaci/plan.json'))}
packages={r[6]:r for r in read('Po-predmetu') if r[4] in ['ZIP','Glazbena umjetnost']}
def search(rec):
 k,n,pg,_,kind,h=rec
 plan,year,session=packages[k][:3]
 hits=[]
 fitz.TOOLS.mupdf_display_errors(False);fitz.TOOLS.mupdf_display_warnings(False)
 try:
  with fitz.open(Path('objekti',h[:2],h),filetype='pdf') as doc:
   for j in range(1,len(doc)):
    t=doc[j].get_text()
    if len(t)<80:continue
    tokens=terms(t)
    for code,title,words in plans[plan]:
     match=words & tokens
     if len(match)<2 and (not match or max(map(len,match))<8):continue
     hits.append([plan,code,title,year,session,k,n,j+1,', '.join(sorted(match)),len(match),packages[k][-2]])
 except Exception as e:print(k,type(e).__name__,flush=True)
 return hits
if __name__=='__main__':
 results=collections.defaultdict(list)
 sources=[r for r in read('PDF') if r[0] in packages and r[4] in ['Moguća knjižica','Pisanje','Provjeriti'] and int(r[2])>=6 and not re.search('list za|rješen|ključ|koncept|ocjenj|pragov',r[1],re.I)]
 with ProcessPoolExecutor(4) as ex:
  for hits in ex.map(search,sources,chunksize=8):
   for r in hits:results[tuple(r[:2])].append(r)
 with open('podaci/Tragovi-ispita.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['Plan','Oznaka','Naslov','Godina','Rok','Paket','Datoteka','Stranica PDF','Podudarne riječi','Broj riječi','URL'])
  for pair,rows in sorted(results.items()):
   selected=set()
   for r in sorted(rows,key=lambda x:(-x[9],-int(x[3]),x[4],x[7])):
    if (r[3],r[4]) in selected:continue
    selected.add((r[3],r[4]));w.writerow(r)
    if len(selected)==3:break
 print('Pregledano',len(sources),'datoteka. Tragovi za',len(results),'poglavlja.')

