from pathlib import Path as P
import os,json,csv,fitz,re,collections,urllib.parse
os.chdir(P(__file__).resolve().parents[1])
def read(f):return list(csv.reader(open('podaci/'+f+'.csv',encoding='utf-8-sig')))[1:]
def write(f,head,rows):
 with open('podaci/'+f+'.csv','w',encoding='utf-8-sig') as file:
  w=csv.writer(file);w.writerow(head);w.writerows(rows)
plans=json.load(open('podaci/plan.json'))
cats=read('Katalozi')
refs=read('Izvori')
assert len(plans)==35 and refs
courses={x['id'].split('-')[0]:x['name'].split(' · ')[0] for x in plans}
d=collections.defaultdict(list)
for name in P('katalozi').glob('Kalendar*pdf'):
 doc=fitz.open(name)
 words=doc[0].get_text('words',sort=True)
 dates=[(float(w[1]),int(w[4][:-1])) for w in words if 75<w[0]<122 and w[1]<1000 and re.fullmatch(r'\d+\.',w[4])]
 first='prvi' in name.name
 for k,title in courses.items():
  for w in words:
   if not (150<w[0]<355 and w[1]<1000 and w[4].upper()==title.split()[0].upper()):continue
   line=' '.join(q[4] for q in words if abs(q[1]-w[1])<3 and 150<q[0]<370).upper()
   if not line.startswith(title.upper()) or (k=='TAL' and 'KNJIŽEVNOST' in line):continue
   day=min(dates,key=lambda v:abs(w[1]-v[0]))[1]
   date='2027-%02d-%02d'%(6 if first else 8 if day>10 else 9,day)
   if date not in d[k]:d[k].append(date)
# Ručno provjerene spojene ćelije u kalendarima NCVVO-a, str. 1.
d['FRA']=['2027-06-03','2027-08-19']
d['LAT']=['2027-06-03','2027-09-03']
for k in courses:
 d[k].sort()
 if len(d[k])!=(4 if k in ['CES','SRP','MAG','ITA','HRV'] else 2):print('PROVJERA',k,d[k])
print(dict(d))
assert sum(map(len,d.values()))==66
def dates(k,n):
 a=d[k];m=len(a)//2
 return ', '.join('. '.join(str(int(v)) for v in x.split('-')[:0:-1])+'.' for x in a[m*n:m*n+m])
def fmt(a):return str(a).replace('|','/').replace('\n',' ')
def tab(row):return '| '+' | '.join(map(fmt,row))+' |'
def link(t,u):return '['+fmt(t)+']('+u+')'
summary=[];mapping=[];texts=[]
P('predmeti').mkdir(exist_ok=True)
for x in plans:
 id=x['id'];k=id.split('-')[0];title=x['name'];c=x['cat'];a=x['a'];p=x['p']
 assert c in [r[1] for r in cats]
 doc=fitz.open(P('katalozi',c.split('/')[-1]))
 assert doc.page_count>=max(x['op'],x['st'])
 pages=[' '.join(pg.get_text().lower().split()) for pg in doc]
 src=[r for r in refs if r[0] in [k,id] and r[3] in ['HTML','PDF']]
 assert src,id
 summary.append([id,title,len(a),dates(k,0),dates(k,1),c,x['op'],x['st'],len(src)])
 out=['# '+title,f'[Obveze po ishodima](../pokrice/{id}.md) · [Početna provjera i izvori](../provjera/{id}.md) · [Svi predmeti](../README.md) · [Usporedba priprema](../Usporedba.md) · [Izvori i statusi](../podaci/Izvori.csv)',f'**Plan za maturu 2026./2027.** · Broj poglavlja u prijedlogu {len(a)} · Prvi rok {dates(k,0)} · Drugi rok {dates(k,1)}', '## Službeni okvir',link('Katalog NCVVO-a',c)+' · '+link('Ishodi, PDF str. '+str(x['op']),c+'#page='+str(x['op']))+' · '+link('Struktura, PDF str. '+str(x['st']),c+'#page='+str(x['st'])), ' · '.join(link('2026. – '+str(i)+'. rok',url) if url else 'Za '+str(i)+'. rok 2026. nema pouzdano uparenog paketa.' for i,url in enumerate(x['z'],1)), '## '+p[0], p[1],p[2],p[3], '## Redoslijed i opseg', 'Brojevi poglavlja su urednički prijedlog. Broj uz blok označuje broj tema. Upućivanje na stranicu predstavlja početak područja u katalogu. Oznake stavki uz poglavlja nalaze se u [radnoj tablici](../podaci/Poglavlja-2027.csv). Poglavlja bez oznaka dodatna su priprema ili sistematizacija.']
 for group in dict.fromkeys(y['g'] for y in a):
  items=[y for y in a if y['g']==group]
  out+=['### '+group.replace('@',' · ')+' ('+str(len(items))+')','\n'.join(['| Oznaka | Tema | Odluka | Napomena |','|---|---|---|---|']+[tab([y['i'],y['t'],y['s'],y['n']]) for y in items])]
 for y in a:
  terms=[word for word in re.findall(r'[^\W\d_]+',y['t'].lower()) if len(word)>=5 and word not in {'ispit','ispita','zadatci','zadatak','prema','odgovor','razina','vježba','pitanja','primjer','analiza','čitanje','pisanje','provjera'}]
  hit=[]
  for j,page in enumerate(pages,1):
   if j<x['op'] or (x['level']=='A' and k!='MAT' and j>=next(z['op'] for z in plans if z['id']==k+'-B')-2):continue
   matches=sorted(set(w for w in terms if re.search(r'\b'+w+r'\b',page)))
   if matches:hit.append((-len(matches),j,matches))
  for _,j,words in sorted(hit)[:3]:mapping.append([id,y['i'],y['t'],', '.join(words),c+'#page='+str(j),'tekstualno podudaranje, potrebna potvrda'])
 out+=['## Rad s izvorima',p[4],'\n'.join('- '+link(r[1] if len(r[1])<95 else urllib.parse.urlsplit(r[2]).hostname,r[2]) for r in src), '## Provjera prije pisanja', '1. Usporediti naziv teme s ishodom za ovaj predmet i razinu. Zabilježiti stranicu, redak i eventualne iznimke.\n2. Pronaći zadatak s roka, upisati godinu, knjižicu i broj te provjeriti je li format još aktualan.\n3. Napisati vlastito objašnjenje i primjer. Provjeriti tvrdnje prema izvoru i evidentirati dopuštenja za tuđe priloge.']
 if x['minor']:out+=['Naslovi su radni prijevodi. Jezični recenzent treba provjeriti izvorni katalog i popis djela prije izrade skripte.']
 out+=['## Obveze iz kataloga',f'[Stavke, zadatci i poveznice na stranice PDF-a](../pokrice/{id}.md) · [Raspored po poglavljima](../pokrice/Po-poglavlju.csv)','\n'.join(['| Poglavlje | Broj pridruženih stavki | Dodatci |','|---|---:|---:|']+[tab([y['i'],str(len(y['ishodi'])),str(len(y['dodatci']))]) for y in a])]
 P('predmeti',id+'.md').write_text('\n\n'.join(out)+'\n')
write('Predmeti',['Šifra','Predmet','Poglavlja','Prvi rok 2027.','Drugi rok 2027.','Katalog','Početak ishoda PDF','Struktura PDF','Dostupni dodatni izvori'],summary)
write('Tragovi-kataloga',['Plan','Oznaka','Naslov','Riječi iz naslova','Stranica PDF','Status'],mapping)
print(len(summary),len(mapping))

