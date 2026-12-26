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

