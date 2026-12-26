"""Dodatna lokalna numeracija u zadatcima povezivanja. Bez teksta pitanja i odgovora."""
from pathlib import Path
import csv
from collections import defaultdict, Counter
import fitz
import hashlib
import json
import re
from napredak import rows,root

def extract():
    folder=root/'rokovi-obradeni'
    pages=defaultdict(list)
    for group in ('Izborni','Dodatni'):
        for r in rows(folder/group/'Cestice.csv'):
            if r['Broj'].isdigit():
                pages[r['SHA256'],int(r['PDF stranica'])].append(r)
    books=defaultdict(dict)
    for (sha,page),items in pages.items():
        books[sha][page]=items
    result=[]
    cache=root.parent/'izvori-skripti'/'oznaka-povezivanja'
    cache.mkdir(exist_ok=True)
    for sha,lookup in books.items():
        path=root.parent/'izvori-skripti'/'objekti'/sha[:2]/sha
        assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
        digest=hashlib.sha256((Path(__file__).read_text()+str(lookup)).encode()).hexdigest()
        memo=cache/(digest+'.json')
        if memo.exists():
            result.extend(json.loads(memo.read_text()))
            continue
        start=len(result)
        with fitz.open(path) as doc:
            for page,items in lookup.items():
                text=doc[page-1].get_text(sort=True)
                if not re.search('pridruž|povežit|povezivanj',text,re.I):
                    continue
                for item in items:
                    no=item['Broj']
                    m=re.search(r'(?m)^\s*'+no+r'\.\s+([^\n]+)',text)
                    if not m: continue
                    block=re.split(r'(?m)^\s*'+str(int(no)+1)+r'\.\s+',text[m.start():],1)[0]
                    if not re.search('pridruž|povežit',block[:230],re.I): continue
                    prompt=re.split(r'(?m)^\s*A\.\s+',block,1)[0]
                    nums=re.findall(r'(?m)^[ \t]*([1-6])\.[ \t]+(?=\S)',prompt[m.end()-m.start():])
                    if not (2<=len(nums)<=6 and nums==list('123456'[:len(nums)])): continue
                    if not re.search(r'(?m)^\s*A\.\s+',block) or not re.search(r'(?m)^\s*B\.\s+',block): continue
                    parent=item['Čestica']
                    for n in nums:
                        code=parent+'.'+n
                        result.append([code,parent,page,sha,item['NCVVO'],'Pregledana numeracija' if parent=='GEO-2012-I-K1-P28' else 'Prijedlog za pregled'])
        memo.write_text(json.dumps(result[start:]))
    assert len({r[0] for r in result})==len(result)
    print(Counter(r[0].split('-')[0] for r in result))
    assert {r[0] for r in result if r[1]=='GEO-2012-I-K1-P28'}=={'GEO-2012-I-K1-P28.'+str(i) for i in range(1,5)}
    with (folder/'Povezivanje.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Podzadatak','Roditeljska čestica','PDF stranica','SHA256','NCVVO','Status'])
        w.writerows(sorted(result))
if __name__=='__main__':
    extract()
