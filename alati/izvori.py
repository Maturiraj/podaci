from katalozi import *
import json,re
def check(row):
 code,title,url=row
 try:
  r=requests.get(url,timeout=16,stream=True)
  r.raise_for_status()
  if 'pdf' in r.headers.get('Content-Type',''):return row+['PDF',r.url,'']
  page=BeautifulSoup(r.content,'html.parser')
  t=' '.join(page.title.stripped_strings) if page.title else ''
  status='provjeriti' if not t or re.search('captcha|not found|cloudflare|404|access denied|robot|just a moment|not a bot|forbidden|attention required',t,re.I) else 'HTML'
  return row+[status,r.url,t[:150]]
 except Exception as e:return row+[str(e.response.status_code) if getattr(e,'response',None)!=None else type(e).__name__,'','']
data=[x.split('|') for x in p.Path('podaci/adrese.txt').read_text().splitlines() if x]
for k,v in {x['id'].split('-')[0]:x['p'] for x in json.load(open('podaci/plan.json'))}.items():data.append([k,v[4],v[5]])
with cf.ThreadPoolExecutor(8) as ex,open('podaci/Izvori.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Predmet','Namjena','URL','Dohvat','Konačni URL','Naslov stranice']);w.writerows(ex.map(check,data))
