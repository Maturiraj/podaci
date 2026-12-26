import os,csv,json
from pathlib import Path
from collections import defaultdict
os.chdir(Path(__file__).resolve().parents[1])
def read(n):return list(csv.reader(open('podaci/'+n+'.csv',encoding='utf-8-sig')))[1:]
cat=defaultdict(list);exam=defaultdict(list)
for r in read('Tragovi-kataloga'):cat[tuple(r[:3])].append(r[4])
for r in read('Tragovi-ispita'):exam[tuple(r[:3])].append(r)
header=['Plan','Oznaka','Naslov','Početak područja','Katalog 1','Katalog 2','Katalog 3','Rok 1','Dokument 1','Izvor 1','Rok 2','Dokument 2','Izvor 2','Rok 3','Dokument 3','Izvor 3','Ishod za potvrdu','Točna stranica','Broj zadatka','Recenzent','Status']
def save(file,rows):
 with open(file,'w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
Path('recenzija').mkdir(exist_ok=True)
total=[]
for plan in json.load(open('podaci/plan.json')):
 code=plan['id'];rows=[]
 for y in plan['a']:
  key=(code,y['i'],y['t'])
  r=list(key)+[plan['cat']+'#page='+str(plan['op'])]+(cat[key]+['']*3)[:3]
  for e in exam[key]:r+=[e[3]+'. '+e[4],e[6]+' · PDF '+e[7],e[10]]
  r+=['']*(len(header)-1-len(r))+['Potrebna provjera']
  rows.append(r);total.append(r)
 save('recenzija/'+code+'.csv',rows)
 file=Path('predmeti',code+'.md')
 text=file.read_text().split('\n## Radni list za provjeru')[0]
 text+='\n## Radni list za provjeru\n\n[Pregledaj sva poglavlja, moguće stranice kataloga i zadatke iz prethodnih rokova](../recenzija/'+code+'.csv). Kandidati su pronađeni po riječima iz naslova. Prazno polje znači da pretraga nije dala trag. Provjeri sadržaj prije potvrde ishoda.\n'
 file.write_text(text)
save('podaci/Recenzija.csv',total)
print(len(total),'poglavlja, s oba traga',sum(bool(r[4] and r[7]) for r in total))
