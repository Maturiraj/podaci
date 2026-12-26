from preuzmi import *
import fitz,collections
from concurrent.futures import ProcessPoolExecutor
def check(h):
 fitz.TOOLS.mupdf_display_errors(False)
 fitz.TOOLS.mupdf_display_warnings(False)
 try:
  with fitz.open(p.Path('objekti',h[:2],h),filetype='pdf') as doc:
   t=' '.join(doc[0].get_text().lower().split())
   return (doc.page_count,len(t),t[:400])
 except Exception as e:return (0,0,'')
def fix(n):
 try:return n.encode('cp437').decode('cp852')
 except UnicodeError:return n
def classify(s,t):
 v=(s.split('/')[-1]+' '+t).lower()
 if re.search('prag|ocjenjivač|ocjenjivac',v):return 'Prag ili ocjenjivanje'
 if re.search('distraktor|analiza rezultata',v):return 'Analiza'
 if re.search('ključ|kljuc|klju. |rješenj|rjesenj|rešenj|solutions|točni odgovori|točni odgovori',v):return 'Ključ ili rješenja'
 if re.search('list za odgovor|list odgovora|obrazac za odgovor|\blo\b|answer sheet',v):return 'List za odgovore'
 if re.search('koncept|nacrt',v):return 'Koncept'
 if re.search('formul|prilog|zemljovid|periodni sustav|dodatak',v):return 'Prilog'
 if re.search('transkript|transcript|tekst za slušanje',v):return 'Transkript'
 if re.search('esej|sažetak|sažetka|writing',v):return 'Pisanje'
 if re.search('ispitna knjižica|ispitna knjizica|\bik[- _0-9.]|test|knjižica|matura iz|državna matura|državne mature|d-s0',v):return 'Moguća knjižica'
 return 'Provjeriti'
if __name__=='__main__':
 a=[r for r in list(csv.reader(open('podaci/Datoteke.csv')))[1:] if r[1].lower().endswith('.pdf')]
 hashes=list(dict.fromkeys(r[3] for r in a))
 with ProcessPoolExecutor(3) as pool:
  result=dict(zip(hashes,pool.map(check,hashes,chunksize=25)))
 with open('podaci/PDF.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['Paket','Datoteka','Broj stranica','Znakovi na prvoj stranici','Procjena vrste','SHA256'])
  for k,n,b,h in a:
   pages,nchar,t=result[h];w.writerow([k,fix(n),pages,nchar,classify(fix(n),t),h])
 print(len(hashes),sum(1 for v in result.values() if v[0]),sum(v[0] for v in result.values()))

