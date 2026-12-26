import os,csv,hashlib,requests,zipfile,concurrent.futures as cf,sys,pathlib as p,json,shutil,re,tempfile
os.chdir(p.Path(__file__).resolve().parents[1])
rows=list(csv.reader(open('podaci/Rokovi.csv',encoding='utf-8-sig')))[1:]
urls=list(dict.fromkeys(r[2] for r in rows))
def code(url):return hashlib.sha256(url.encode()).hexdigest()[:20]
for folder in ['arhiva','indeks','objekti']:p.Path(folder).mkdir(exist_ok=True)
def blob(src,name):
 h=hashlib.sha256()
 with tempfile.NamedTemporaryFile(dir='arhiva',delete=False) as t:
  while chunk:=src.read(524288):h.update(chunk);t.write(chunk)
  n=t.tell()
 sha=h.hexdigest()
 dst=p.Path('objekti',sha[:2],sha)
 dst.parent.mkdir(exist_ok=True)
 os.replace(t.name,dst)
 return [name,n,sha]
def get(url):
 key=code(url)
 typ='zip' if url.lower().endswith('.zip') else 'pdf'
 path=p.Path('arhiva')/(key+'.'+typ)
 idx=p.Path('indeks',key+'.json')
 if idx.exists():return 'OK'
 try:
  if shutil.disk_usage('.').free<1200000000:return 'disk'
  if not path.exists():
   if 'drive.google' in url or re.search('glu.*audio|audio.*glu',url,re.I):return 'link'
   with requests.get(url if os.getenv('IZVORNI_HTTP') else url.replace('http://','https://'),timeout=(8,8 if os.getenv('IZVORNI_HTTP') else 50),stream=True) as r:
    if not r.ok:return str(r.status_code)
    with open(str(path)+'.tmp','wb') as f:
     for chunk in r.iter_content(262144):f.write(chunk)
   tmp=p.Path(str(path)+'.tmp')
   if not (zipfile.is_zipfile(tmp) if typ=='zip' else open(tmp,'rb').read(5)==b'%PDF-'):return 'format'
   tmp.rename(path)
  with open(path,'rb') as src:sha=hashlib.file_digest(src,'sha256').hexdigest()
  files=[]
  if typ=='zip':
   with zipfile.ZipFile(path) as z:
    for m in z.infolist():
     if m.is_dir():continue
     if re.search('glu|glazb',m.filename+url,re.I) and not m.filename.lower().endswith('.pdf'):continue
     with z.open(m) as src:files.append(blob(src,m.filename))
  else:
   with open(path,'rb') as src:files.append(blob(src,url.split('/')[-1]))
  if not files:return 'link'
  tmp=idx.with_suffix('.tmp')
  tmp.write_text(json.dumps(dict(url=url,sha256=sha,files=files),ensure_ascii=False))
  tmp.rename(idx)
  path.unlink()
  return 'OK'
 except Exception as e:return type(e).__name__
 finally:
  p.Path(str(path)+'.tmp').unlink(missing_ok=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(12) as ex:
  fs={ex.submit(get,url):url for url in urls}
  for f in cf.as_completed(fs):print(f.result(),fs[f],flush=True)
