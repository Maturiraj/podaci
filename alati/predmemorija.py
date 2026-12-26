"""Obnovi lokalnu predmemoriju službenih priloga iz javnih paketa NCVVO-a, izvan repozitorija.

python alati/predmemorija.py                 PDF-ovi i katalozi; za ostale priloge samo otisak
python alati/predmemorija.py --plan KEM ETI  samo odabrani planovi
python alati/predmemorija.py --zvuk NJEM-A   snimke slušanja za plan

Odredište je ../izvori-skripti. Prekinuti dohvat nastavlja se ponovnim pozivom.
Svaki paket uspoređuje se s otiskom u podaci/Paketi.csv. Pragovi se ne dohvaćaju.
"""
import argparse
import concurrent.futures as cf
import csv
import hashlib
import json
import os
from pathlib import Path
import time
import zipfile
import requests

root=Path(__file__).resolve().parents[1]
store=root.parent/'izvori-skripti'

def rows(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def sha(data):
    return hashlib.sha256(data).hexdigest()

def keep(data):
    digest=sha(data)
    target=store/'objekti'/digest[:2]/digest
    target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():
        temporary=target.with_suffix(f'.{os.getpid()}-{time.monotonic_ns()}')
        temporary.write_bytes(data)
        temporary.rename(target)
    return digest

def download(url,target):
    error=''
    for attempt in range(3):
        try:
            with requests.get(url.replace('http://','https://'),timeout=(15,120),stream=True) as r:
                if r.ok:
                    with target.open('wb') as f:
                        for chunk in r.iter_content(1<<20):
                            f.write(chunk)
                    return ''
                error=str(r.status_code)
                if r.status_code not in (429,503):
                    return error
        except requests.RequestException as e:
            error=type(e).__name__
        time.sleep(10*(attempt+1))
    return error

def package(job):
    row,wanted=job
    ident=row['ID']
    index=store/'indeks'/(ident+'.json')
    if wanted is None and index.exists():
        return ident,'u predmemoriji'
    if wanted is not None and all((store/'objekti'/h[:2]/h).exists() for h in wanted):
        return ident,'u predmemoriji'
    temporary=store/'tmp'/f'{ident}-{os.getpid()}'
    try:
        if error:=download(row['URL'],temporary):
            return ident,error
        with temporary.open('rb') as f:
            digest=hashlib.file_digest(f,'sha256').hexdigest()
        if digest!=row['SHA256 paketa']:
            return ident,'drukčiji otisak: '+digest
        files=[]
        if zipfile.is_zipfile(temporary):
            with zipfile.ZipFile(temporary) as z:
                for member in z.infolist():
                    if member.is_dir():
                        continue
                    data=z.read(member)
                    h=sha(data)
                    if data[:5]==b'%PDF-' or member.filename.lower().endswith('.pdf') or (wanted and h in wanted):
                        keep(data)
                    files.append([member.filename,len(data),h])
        else:
            data=temporary.read_bytes()
            files.append([row['URL'].split('/')[-1],len(data),keep(data)])
        if not index.exists():
            index.write_text(json.dumps(dict(url=row['URL'],sha256=digest,files=files),ensure_ascii=False),encoding='utf-8')
        return ident,'isti otisak'
    finally:
        temporary.unlink(missing_ok=True)

def catalogs():
    for r in rows('podaci/Katalozi.csv'):
        target=store/'katalozi'/r['Naziv']
        if not r['SHA256'] or target.exists():
            continue
        if error:=download(r['URL'],target):
            print(r['Naziv'],error)
        elif sha(target.read_bytes())!=r['SHA256']:
            print(r['Naziv'],'DRUKČIJE IZDANJE')

def main():
    cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--plan',nargs='+')
    cli.add_argument('--zvuk',nargs='+')
    a=cli.parse_args()
    for folder in ('objekti','indeks','katalozi','tmp'):
        (store/folder).mkdir(parents=True,exist_ok=True)
    packages={r['ID']:r for r in rows('podaci/Paketi.csv') if r['Dohvat']=='OK' and r['SHA256 paketa']}
    if a.zvuk:
        wanted={}
        by_url={r['URL']:k for k,r in packages.items()}
        for r in rows('rokovi-obradeni/Raspored-snimki.csv'):
            if r['Ispit'].rsplit('-',2)[0] in a.zvuk and not r['Status'].startswith(('Isključiti','Zasebna')):
                wanted.setdefault(by_url[r['NCVVO']],set()).add(r['Snimka SHA256'])
        jobs=[(packages[k],v) for k,v in wanted.items()]
    else:
        catalogs()
        if a.plan:
            selected={r['ID paketa'] for r in rows('podaci/Po-predmetu.csv') if r['Šifra'] in a.plan}
            packages={k:v for k,v in packages.items() if k in selected}
        jobs=[(r,None) for r in packages.values()]
    counts={}
    with cf.ThreadPoolExecutor(5) as pool:
        for ident,state in pool.map(package,jobs):
            counts[state]=counts.get(state,0)+1
            if state not in ('u predmemoriji','isti otisak'):
                print(ident,state,flush=True)
    print(counts)

if __name__=='__main__':
    main()
