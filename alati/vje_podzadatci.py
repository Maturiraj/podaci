"""Druga razina inventara. Skupina ostaje adresa iz knjižice, bez dodatnog boda."""
import csv
import re
from collections import Counter
from functools import lru_cache

import fitz
from napredak import rows, root
from prosudbe import pages, dest

folder = root/'analiza/VJE/podzadatci'

@lru_cache(maxsize=1)
def texts(h):
    path = root.parent/'izvori-skripti/objekti'/h[:2]/h
    with fitz.open(path) as d:
        assert len(d) == pages(h)
        return [p.get_text() for p in d]

def groups():
    for r in rows(dest/'Dodatni/Cestice.csv'):
        if r['Predmet']!='VJE' or not 2010<=int(r['Godina'])<=2016 or r['Broj'] not in ('13','14','15'):
            continue
        page = texts(r['SHA256'])[int(r['PDF stranica'])-1]
        _, body = re.split(r'(?m)^\s*'+r['Broj']+r'\.\s+',page)
        labels = re.findall(r'(?m)^[ \t]*([1-4])\.[ \t]+(.*)$',body)
        assert [x for x,t in labels[:4]] == list('1234'),r['Čestica']
        picture = r['Čestica']=='VJE-2013-I-P15'
        assert all(bool(t.strip()) != picture for x,t in labels[:4]),r['Čestica']
        yield r, 'Simboli' if picture else 'Tekst'

def main():
    parents = {r['ID']:r for r in rows(dest/'Prosudbe.csv') if r['ID'].startswith('VJE-')}
    outcomes = {r['ID'] for r in rows(dest/'Skripte/VJE.csv')}
    plans = {r['Oznaka'] for r in rows('podaci/Poglavlja-2027.csv') if r['Oznaka'].startswith('VJE-')}
    reviewed = {}
    for file in sorted(folder.glob('*.csv')):
        with file.open(encoding='utf-8-sig',newline='') as f:
            part = list(csv.DictReader(f,delimiter=';'))
        assert len(part)==12,file
        for r in part:
            k = r['ID']
            assert k not in reviewed
            reviewed[k] = r
    result = []
    for src,kind in groups():
        pid = src['Čestica']
        for i in range(1,5):
            ident = f'{pid}.{i}'
            code = plan = reason = key = keypage = ''
            status = 'Za pregled'
            if ident in reviewed:
                rec = reviewed.pop(ident)
                parent = parents[pid]
                assert parent['Izvor SHA256']==src['SHA256']
                assert rec['Od stranice']==rec['Do stranice']==src['PDF stranica'],ident
                key, keypage = rec['Ključ SHA256'], rec['Stranica ključa']
                assert key == parent['Ključ SHA256'] and 1<=int(keypage)<=pages(key),ident
                code, plan, reason = rec['Ishod'], rec['Plan'], rec['Obrazloženje'].strip()
                status = rec['Status']
                assert reason and status in ('Potvrđeno','Otvoreno','Djelomična veza'),ident
                if status!='Otvoreno' or code or plan:
                    assert set(code.split('|'))<=outcomes and set(plan.split('|'))<=plans,ident
                if status=='Potvrđeno' and reason.startswith('Djelomično.'):
                    status='Djelomična veza'
            result.append([ident,pid,kind,status,code,plan,reason,src['PDF stranica'],src['SHA256'],keypage,key,src['NCVVO']])
    assert not reviewed and len(result)==len({r[0] for r in result})==168
    with (dest/'Dodatni/VJE-podzadatci.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Skupina','Prilog','Status','Ishod','Plan','Obrazloženje','PDF stranica','Knjižica SHA256','Stranica ključa','Ključ SHA256','NCVVO'])
        w.writerows(result)
    print(Counter(r[3] for r in result))

if __name__=='__main__':
    main()
