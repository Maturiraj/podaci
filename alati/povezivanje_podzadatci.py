"""Druga razina inventara. Skupina ostaje adresa iz knjižice, bez dodatnog boda."""
import csv
import re
from collections import Counter
from functools import lru_cache

import fitz
from napredak import rows, root
from prosudbe import pages, dest

def numbers(subject,year):
    if subject=='LIU':
        assert 2010<=year<=2026
        if year<=2014:
            return range(11,16)
        return range(17,23 if year<=2021 else 27 if year<=2025 else 25)
    if subject=='VJE':
        return (13,14,15) if 2010<=year<=2016 else ()
    assert subject=='FIL' and 2010<=year<=2026
    return (1,2,3) if year<=2016 else (15,16) if year<=2021 else (11,12)


@lru_cache(maxsize=1)
def texts(h):
    path = root.parent/'izvori-skripti/objekti'/h[:2]/h
    with fitz.open(path) as d:
        assert len(d) == pages(h)
        return [p.get_text() for p in d]

def groups(subject):
    for r in rows(dest/'Dodatni/Cestice.csv'):
        if r['Predmet']!=subject or r['Vrsta']=='esej':
            continue
        if subject=='LIU' and not re.search(r'-P[0-9]+$',r['Čestica']):
            continue
        n = int(r['Broj'])
        if n not in numbers(subject,int(r['Godina'])):
            continue
        page = texts(r['SHA256'])[int(r['PDF stranica'])-1]
        if subject=='LIU':
            if r['Čestica'] in {'LIU-2010-II-K1-P15','LIU-2011-II-K1-P15','LIU-2026-II-P18'}:
                page+='\n'+texts(r['SHA256'])[int(r['PDF stranica'])]
            flat=' '.join(page.split())
            assert re.search(rf'(?<!\d){n}\.',flat) and 'F.' in flat,r['Čestica']
            assert '1 do 4' in flat or '(4 boda)' in flat or all(f'{j}.' in flat for j in range(1,5)),r['Čestica']
            yield r,'Likovno povezivanje'
            continue
        labels = re.findall(r'(?m)^[ \t]*(\d+)\.[ \t]+(.*)$',page)
        # Broj skupine može biti jednak podbroju. Traži svih pet oznaka u nizu.
        indices = [i for i in range(len(labels)-4)
                   if [int(v) for v,_ in labels[i:i+5]]==[n,1,2,3,4]]
        assert len(indices)==1,r['Čestica']
        start=indices[0]+1
        picture = r['Čestica']=='VJE-2013-I-P15'
        assert all(bool(t.strip()) != picture for x,t in labels[start:start+4]),r['Čestica']
        yield r, 'Simboli' if picture else 'Tekst'

def generate(subject, count):
    folder = root/'analiza'/subject/'podzadatci'
    parents = {r['ID']:r for r in rows(dest/'Prosudbe.csv') if r['ID'].startswith(subject+'-')}
    outcomes = {r['ID'] for r in rows(dest/'Skripte'/(subject+'.csv'))}
    plans = {r['Oznaka'] for r in rows('podaci/Poglavlja-2027.csv') if r['Oznaka'].startswith(subject+'-')}
    reviewed = {}
    for file in sorted(folder.glob('*.csv')):
        with file.open(encoding='utf-8-sig',newline='') as f:
            part = list(csv.DictReader(f,delimiter=';'))
        book=file.stem.removeprefix('Kontekst-')
        assert {r['ID'] for r in part} == {f'{book}-P{n}.{i}' for n in numbers(subject,int(book[4:8])) for i in range(1,5)},file
        for r in part:
            k = r['ID']
            assert k not in reviewed
            reviewed[k] = r
    result = []
    for src,kind in groups(subject):
        pid = src['Čestica']
        for i in range(1,5):
            ident = f'{pid}.{i}'
            code = plan = reason = key = keypage = ''
            status = 'Za pregled'
            if ident in reviewed:
                rec = reviewed.pop(ident)
                parent = parents[pid]
                assert parent['Izvor SHA256']==src['SHA256']
                if subject=='LIU':
                    lo,hi=int(rec['Od stranice']),int(rec['Do stranice'])
                    assert int(parent['Od stranice'])<=lo<=hi<=int(parent['Do stranice']),ident
                else:
                    assert rec['Od stranice']==rec['Do stranice']==src['PDF stranica'],ident
                key, keypage = rec['Ključ SHA256'], rec['Stranica ključa']
                assert key == parent['Ključ SHA256'] and 1<=int(keypage)<=pages(key),ident
                code, plan, reason = rec['Ishod'], rec['Plan'], rec['Obrazloženje'].strip()
                status = rec['Status']
                assert reason and status in ('Potvrđeno','Otvoreno','Djelomična veza','Povijesna iznimka'),ident
                if status=='Povijesna iznimka':
                    assert not code and not plan,ident
                elif status!='Otvoreno' or code or plan:
                    assert set(code.split('|'))<=outcomes and set(plan.split('|'))<=plans,ident
                if status=='Potvrđeno' and reason.startswith('Djelomično.'):
                    status='Djelomična veza'
            result.append([ident,pid,kind,status,code,plan,reason,src['PDF stranica'],src['SHA256'],keypage,key,src['NCVVO']])
    assert not reviewed and len(result)==len({r[0] for r in result})==count
    with (dest/'Dodatni'/(subject+'-podzadatci.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Skupina','Prilog','Status','Ishod','Plan','Obrazloženje','PDF stranica','Knjižica SHA256','Stranica ključa','Ključ SHA256','NCVVO'])
        w.writerows(result)
    print(Counter(r[3] for r in result))

if __name__=='__main__':
    generate('VJE',168)
    generate('FIL',328)
    generate('LIU',920)
