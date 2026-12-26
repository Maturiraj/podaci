"""Provjere registra bez potrebe za pristupom ključu ili velikim datotekama."""
import csv,os,json,re,collections
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
def read(name):return list(csv.reader(open('podaci/'+name+'.csv',encoding='utf-8-sig')))[1:]
data=json.load(open('podaci/plan.json'))
plans=read('Predmeti')
assert len(plans)==len(data)==35 and len(set(x[5] for x in plans))==28
sources={r[1] for r in read('Katalozi') if r[5]}
assert all(r[5] in sources for r in plans)
assert all(Path('predmeti',r[0]+'.md').exists() and Path('rokovi',r[0]+'.csv').exists() and int(r[-1])>=1 for r in plans)
chapters=read('Poglavlja-2027')
assert len(chapters)==sum(len(x['a']) for x in data)==809
assert collections.Counter((x['name'],y['i'],y['t']) for x in data for y in x['a'])==collections.Counter((r[0],r[2],r[3]) for r in chapters)
for f in [Path('README.md'),*Path('predmeti').glob('*.md')]:
 for loc in re.findall(r'\]\(([^)]+)\)',f.read_text()):
  if not loc.startswith(('https://','http://')):assert (f.parent/loc).exists(),(f,loc)
pkgs=read('Paketi')
assert len(pkgs)==len(read('Rokovi'))
byurl={r[7]:r[0] for r in pkgs}
assert len(byurl)==len(set(byurl.values()))
actual=collections.Counter(r[0] for r in read('Datoteke'))
assert all(actual[r[0]]==int(r[5]) for r in pkgs)
docs={(r[0],r[1]):int(r[2]) for r in read('PDF')}
for r in read('Zadaci-2026'):
 assert 0<int(r[7])<=docs[(byurl[r[8]],r[6])]
for r in read('Tragovi-ispita'):
 assert 0<int(r[7])<=docs[(r[5],r[6])]
print('Provjereni planovi, lokalne poveznice, katalozi, paketi, datoteke i granice stranica.')


# Kontrola iz javnog repozitorija bez preuzimanja PDF-ova
def coverage(name):
 return list(csv.reader(open('pokrice/'+name+'.csv',encoding='utf-8-sig')))[1:]
def check_coverage():
 records=coverage('Matrica')
 old=list(csv.reader(open('provjera/Jedinice.csv',encoding='utf-8-sig')))[1:]
 assert len(old)==2090 and {x[1] for x in old}=={r[2] for r in records if r[2]}
 ids={r[1] for r in records}
 assert len(ids)==len(records)==2877
 assert ids=={r[0] for r in coverage('Dokazi')}
 assert {r[1] for r in coverage('Dodatci')}=={r[1] for r in records if not r[2]}
 assert len(coverage('Praznine'))==16
 assert len(coverage('Pregled'))==35 and all(r[-1]=='0' for r in coverage('Pregled'))
 assert collections.Counter((r[0],r[4]) for r in records if r[2])==collections.Counter({(k,j):int(num) for k,j,m,num,url in coverage('Brojanje')})
 urls={p['id']:p['cat'] for p in data}
 source_hash={r[1]:r[-1] for r in read('Katalozi')}
 for k,u,h,n in coverage('Kontrola'):assert urls[k]==u and source_hash[u]==h
 reverse={(p['id'],a['i']):set(a['ishodi']+a['dodatci']) for p in data for a in p['a']}
 expected=collections.defaultdict(set)
 for r in records:
  assert r[6] and r[7] and r[10] and r[13]==urls[r[0]]+'#page='+r[4]
  for ch in r[7].split(', '):expected[r[0],ch].add(r[1])
 assert set(expected)<=set(reverse)
 assert all(expected[key]==v for key,v in reverse.items())
 codes={p['name']:p['id'] for p in data}
 for r in chapters:assert reverse[codes[r[0]],r[2]]==set(filter(None,r[11].split(', ')))
 for f in Path('pokrice').glob('*.md'):
  for loc in re.findall(r'\]\(([^)]+)\)',f.read_text()):
   if not loc.startswith(('https://','http://')):assert (f.parent/loc).exists(),(f,loc)
 for k in urls:
  md=Path('pokrice',k+'.md').read_text()
  assert {r[1] for r in records if r[0]==k}==set(re.findall(r'^\| \[([^\]]+)\]\(https://www.ncvvo.hr/',md,re.M))
 print('Potvrđeno 2093 stavke, 784 dodatne jedinice, 35 planova i dvosmjerne veze za svih 809 poglavlja.')
check_coverage()
