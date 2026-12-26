"""Stanje PR-ova po predmetu iz javnih git referenci, bez GitHub API-ja.

python alati/stanje_pr.py ../maturiraj    mapa s klonovima skripte, ispiti i app

Spojen: PR je u povijesti grane main. Otvoren: GitHub drži referencu za probno spajanje.
Nerazriješen: nema je (zatvoren PR ili otvoren PR sa sukobom), treba pogledati na GitHubu.
"""
import csv
from pathlib import Path
import re
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
WORDS={'SOC':'soc|sociolog','HRV':'hrv|hrvatsk','MAT':'mat-|matemat','ENG':'eng-|english|engleski','KEM':'kem|kemij','FIZ':'fiz','BIO':'bio','POV':'povijest','PSI':'psiho','INF':'informat','GEO':'geograf','ETI':'etika','LIU':'likovn','FIL':'filozof','LOG':'logik','PIG':'politik','VJE':'vjeron','GLU':'glazb','LAT':'latin','GRK':'grck','NJEM':'njem','TAL':'talij','SPA':'span','FRA':'franc'}

def git(repo,*args):
    return subprocess.check_output(['git','-C',repo,*args],text=True)

def main(base):
    result=[]
    for name in ('skripte','ispiti','app'):
        repo=base/name
        git(repo,'fetch','-q','origin')
        refs=dict(reversed(line.split('\t')) for line in git(repo,'ls-remote','origin').splitlines())
        log=git(repo,'log','origin/main','--format=%H%x09%s').splitlines()
        merged={}
        for line in log:
            commit,title=line.split('\t',1)
            if m:=re.match(r'Merge pull request #(\d+) from [^/]+/(.+)',title):
                merged[int(m[1])]=m[2]
            elif m:=re.search(r'\(#(\d+)\)$',title):
                merged.setdefault(int(m[1]),title)
        branches={h:n.removeprefix('refs/heads/') for n,h in refs.items() if n.startswith('refs/heads/')}
        for ref,h in refs.items():
            if not (m:=re.fullmatch(r'refs/pull/(\d+)/head',ref)):
                continue
            n=int(m[1])
            git(repo,'fetch','-q','origin',ref)
            head=git(repo,'log','-1','--format=%s','FETCH_HEAD').strip()
            branch=merged.get(n) or branches.get(h,'')
            state='Spojen' if n in merged else 'Otvoren' if f'refs/pull/{n}/merge' in refs else 'Nerazriješen'
            found=lambda text:[k for k,w in WORDS.items() if re.search(r'(?<![a-zčšž])('+w+')',text.lower())]
            subjects=found(branch) or found(head)
            if name=='app' and not subjects:
                continue
            result.append([name,n,state,'|'.join(subjects),branch,head,f'https://github.com/Maturiraj/{name}/pull/{n}'])
    result.sort()
    with (root/'rokovi-obradeni/PR-ovi.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Repozitorij','PR','Stanje','Predmeti','Grana','Zadnja izmjena','Poveznica'])
        w.writerows(result)
    print(len(result),'PR-ova')

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
