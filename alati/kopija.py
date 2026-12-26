from preuzmi import *
import subprocess,tarfile
year=sys.argv[1]
def run(*a):subprocess.run(a,check=True)
run('gpg','--batch','--import','podaci/javni-kljuc.asc')
def upload(file):
 enc=str(file)+'.gpg'
 run('gpg','--batch','--yes','--trust-model','always','-r','649284762C6B1F0BAB29B358C3119A5776D538DD','-o',enc,'--encrypt',str(file))
 run('gh','release','upload','matura-2027-v1',enc,'--clobber')
 p.Path(enc).unlink()
def read(title):return list(csv.reader(open('podaci/'+title+'.csv',encoding='utf-8-sig')))[1:]
def pieces(paths):
 i=0;size=0;part=[]
 for f in paths:
  if size+f.stat().st_size>850000000 and part:
   yield part;size=0;part=[]
  size+=f.stat().st_size;part.append(f)
 if part:yield part
if year=='2027':
 from katalozi import one
 p.Path('katalozi').mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(4) as ex:results=list(ex.map(one,[r[:3] for r in read('Katalozi') if r[-1]]))
 paths=sorted(p.Path('katalozi').glob('*'))+sorted(p.Path('podaci').glob('*'))
 report={r[1]:r[-1] for r in results}
 missing=[r[1] for r in read('Katalozi') if r[-1] and report.get(r[1])!=r[-1]]
else:
 expect={r[7]:r[6] for r in read('Paketi') if re.search(r'/'+year+r'\.',r[1])}
 def take(u):
  if not u.startswith(('https://www.ncvvo.hr/','http://www.ncvvo.hr/','https://dokumenti.ncvvo.hr/','http://dokumenti.ncvvo.hr/')):return 'link'
  status=get(u)
  if status!='OK' and expect[u]:status=get(u)
  if status=='OK' and expect[u] and json.loads(p.Path('indeks',code(u)+'.json').read_text())['sha256']!=expect[u]:status='izmjena'
  return status
 with cf.ThreadPoolExecutor(4) as ex:report=dict(zip(expect,ex.map(take,expect)))
 missing=[u for u in report if expect[u] and report[u]!='OK']
 ids=[p.Path('indeks',code(u)+'.json') for u in report if report[u]=='OK']
 paths=ids+sorted({p.Path('objekti',h[:2],h) for idx in ids for _,_,h in json.loads(idx.read_text())['files']})
print(year,len(report),len(missing),flush=True)
if not paths:raise ValueError('Nema datoteka')
parts={}
for i,part in enumerate(pieces(paths),1):
 name=p.Path('DM-'+year+'-%02d.tar'%i)
 with tarfile.open(name,'w') as tf:
  for path in part:tf.add(path,recursive=False)
 with name.open('rb') as f:parts[name.name]=hashlib.file_digest(f,'sha256').hexdigest()
 upload(name);name.unlink()
summary=p.Path('DM-'+year+'.json')
summary.write_text(json.dumps(dict(dohvat=report,nedostaje=missing,dijelovi=parts),ensure_ascii=False,indent=2))
upload(summary)
if missing:print('::warning::Nedostaje '+str(len(missing))+' iz lokalnog skupa.')
