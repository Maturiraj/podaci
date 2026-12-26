from bs4 import BeautifulSoup
import requests,csv,concurrent.futures as cf,pathlib as p,hashlib,os
from urllib.parse import urljoin
os.chdir(p.Path(__file__).resolve().parents[1])
cat='https://www.ncvvo.hr/ispitni-katalozi-za-drzavnu-maturu-2026-2027/'
cal='https://www.ncvvo.hr/kategorija/drzavna-matura/kalendar-polaganja/'
def soup(u):
 r=requests.get(u,timeout=25);r.raise_for_status();return BeautifulSoup(r.content,'html.parser',from_encoding='utf-8')
def one(row):
 title,url,source=row
 name=url.split('/')[-1]
 path=p.Path('katalozi',name)
 try:
  if 'Audio' in name:return row+['poveznica','','']
  if not path.exists():
   r=requests.get(url,timeout=65);r.raise_for_status();assert r.content.startswith((b'%PDF',b'PK'));path.write_bytes(r.content)
  return row+[name,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest()]
 except Exception as e:return row+[type(e).__name__,'','']
if __name__=='__main__':
 sources=[cat]+[urljoin(cal,a['href']) for a in soup(cal).select('h2.entry-title a') if '2026./2027' in a.text]
 print(sources,flush=True)
 a=[[' '.join(x.stripped_strings),urljoin(u,x['href']),u] for u in sources for x in soup(u).select('.entry-content a[href]') if x['href'].lower().endswith(('.pdf','.zip'))]
 p.Path('katalozi').mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(4) as ex,open('podaci/Katalozi.csv','w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['Opis','URL','Izvor','Naziv','Bajtovi','SHA256']);w.writerows(ex.map(one,a))
