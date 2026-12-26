"""Pronađi posebne knjižice polaznih tekstova prema naslovnici i oznaci ispita."""
from collections import defaultdict
import hashlib
import re
import csv
import fitz
from napredak import rows,root

def cover(sha):
    path=root.parent/'izvori-skripti'/'objekti'/sha[:2]/sha
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    with fitz.open(path) as doc:
        title=' '.join(doc[0].get_text().upper().split())
        return title,len(doc)

def main():
    packages=defaultdict(list)
    for r in rows('podaci/PDF.csv'):
        packages[r['Paket']].append(r)
    urls={r['Paket']:r['URL'] for r in rows('analiza/HRV/Ulazi.csv')}
    result=[]
    for test in rows('analiza/HRV/Izbor.csv'):
        edition=test['Ispit']
        if test['Uloga']!='test' or int(edition[:4])>2011:
            continue
        pack=test['Paket']
        title,_=cover(test['SHA256'])
        code=re.search(r'D-S\d+',title)[0]
        matches=[]
        for r in packages[pack]:
            if int(r['Broj stranica'])<6 or r['SHA256']==test['SHA256']:
                continue
            text,n=cover(r['SHA256'])
            if 'TEKST' in text and code in text and 'HRV '+edition[-1]+' IK-' in text:
                matches.append((r,n))
        (r,n),=matches
        result.append([edition,code,test['SHA256'],r['Datoteka'],n,r['SHA256'],pack,urls[pack]])
    assert len(result)==12
    with (root/'rokovi-obradeni/HRV/Polazni-tekstovi.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Ispit','Šifra','Test SHA256','Zasebna knjižica','Stranice PDF','Tekstovi SHA256','Paket','NCVVO'])
        w.writerows(sorted(result))
if __name__=='__main__':
    main()
