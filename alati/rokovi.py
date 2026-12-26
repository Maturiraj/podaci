from katalozi import *
import sys
base='https://www.ncvvo.hr/kategorija/drzavna-matura/provedeni-ispiti/'
seen={}
for i in range(1,10):
 u=base+('page/%d/'%i if i>1 else '')
 page=soup(u)
 for a in page.select('h2.entry-title a'):seen[urljoin(u,a['href'])]=' '.join(a.stripped_strings).strip(' –-')
 if not page.select_one('a.next, a[rel="next"]') and i>=4:break
def read(pair):
 u,t=pair
 a=soup(u).select('.entry-content a[href]')
 data=[[t,' '.join(x.stripped_strings).strip(' –-'),urljoin(u,x['href']),u] for x in a if not x['href'].startswith('#')]
 if not data:raise ValueError(u)
 return data
with cf.ThreadPoolExecutor(5) as pool:
 rows=sum(pool.map(read,seen.items()),[])
old=p.Path('podaci/Rokovi.csv')
if old.exists() and len(rows)<len(list(csv.reader(old.open())))-1:raise ValueError('Manje zapisa od prethodnog dohvata')
with old.open('w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Rok','Materijal','Poveznica','Izvor']);w.writerows(rows)
print(len(seen),len(rows))
