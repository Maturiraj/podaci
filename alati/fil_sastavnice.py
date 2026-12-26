"""Odvoji numerirana polja otvorenih zadataka od zahtjeva u zajedničkom odgovoru."""
import csv
import re
from napredak import root, rows
from povezivanje_podzadatci import texts
from prosudbe import pages

shared = {
    'FIL-2010-I-K1-P7','FIL-2010-I-K1-P8','FIL-2010-II-K1-P7','FIL-2010-II-K1-P8',
    'FIL-2011-I-K1-P5','FIL-2011-I-K1-P7','FIL-2011-II-K1-P4','FIL-2011-II-K1-P8',
}

# Broj polja u izvornom tekstu nije nužno redni broj primjera u ključu.
# Upućujemo na puni relevantni raspon gdje redoslijed nije propisan.
key_ranges = {
    'FIL-2011-I-K1-P6': ('1','1','1–2'),
    'FIL-2013-I-K1-P6': ('1–2','2','2'),
    'FIL-2014-II-K1-P8': ('2','3'),
    'FIL-2015-I-K1-P7': ('1','1–2'),
    'FIL-2015-II-K1-P6': ('1','2','2'),
    'FIL-2022-I-K1-P20': ('1–2','2','2'),
    'FIL-2023-I-K1-P20': ('1–2',)*3,
    'FIL-2023-II-K1-P20': ('1','2','2'),
    'FIL-2024-I-K1-P20': ('1','2','2'),
    'FIL-2025-I-P20': ('1','2','2'),
    'FIL-2025-II-P20': ('1','1','2'),
    'FIL-2026-I-P20': ('1–2',)*3,
    'FIL-2019-II-K1-P28': ('1','2','2'),
    'FIL-2020-II-K1-P27': ('1','1–2','2'),
    'FIL-2021-I-K1-P27': ('1','1','2'),
    'FIL-2021-II-K1-P27': ('1','2','2'),
}

def assessments():
    outcomes = {r['ID'] for r in rows('analiza/FIL/Katalog.csv')}
    plans = {r['Poglavlje'] for r in rows('analiza/FIL/Plan.csv')}
    statuses = dict(P='Potvrđeno',D='Djelomična veza',O='Otvoreno',H='Povijesna iznimka')
    reviews = {}
    for file in sorted((root/'analiza/FIL/razrada').glob('*.txt')):
        first,last=map(int,file.stem.split('-'))
        for line in file.read_text().splitlines():
            if not line.strip():
                continue
            k,o,p,status,reason=line.split(maxsplit=4)
            assert first<=int(k[4:8])<=last and k not in reviews and reason.strip(),k
            if (o,p)==('-','-'):
                assert status in ('H','O'),k
                o=p=''
            else:
                assert status!='H' and set(o.split('|'))<=outcomes and set(p.split('|'))<=plans,k
            reviews[k]=(statuses[status],o,p,reason)
    return reviews

def main():
    parents={r['ID']:r for r in rows('rokovi-obradeni/Prosudbe.csv') if r['ID'].startswith('FIL-')}
    reviews=assessments()
    joined=set()
    result=[]
    for src in rows('rokovi-obradeni/Dodatni/Cestice.csv'):
        if src['Predmet']!='FIL':
            continue
        year,n=int(src['Godina']),int(src['Broj'])
        if n not in (range(4,9) if year<2017 else (27,28) if year<2022 else (19,20)):
            continue
        k=src['Čestica']
        r=parents[k]
        h=src['SHA256']
        page=int(src['PDF stranica'])
        assert h==r['Izvor SHA256'] and int(r['Od stranice'])<=page<=int(r['Do stranice']),k
        seq=[int(x) for x in re.findall(r'(?m)^\s*(\d{1,2})\.(?!\d)',texts(h)[page-1])]
        size=2 if n in (7,8) else 3
        expected=[n,*range(1,size+1)]
        found=any(seq[i:i+size+1]==expected for i in range(len(seq)))
        assert found==(k not in shared) and n in seq,k
        if not found:
            joined.add(k)
        status='Otvorena dvojba u skupini' if r['Status']=='Otvoreno' else 'Provjeriti po sastavnicama'
        for part in range(1,size+1) if found else [None]:
            ident=f'{k}.{part}' if part else k
            state,outcome,chapter,note=reviews.pop(ident,('Za pregled','','',''))
            keypage=r['Stranica ključa']
            if k in key_ranges:
                keypage=key_ranges[k][part-1]
            if state!='Za pregled':
                assert r['Ključ SHA256'] and 1<=int(keypage.split('–')[0])<=int(keypage.split('–')[-1])<=pages(r['Ključ SHA256']),ident
                status={'Povijesna iznimka':'Samo povijesni kontekst','Otvoreno':'Razriješiti dvojbu',
                        'Djelomična veza':'Dopuniti prema katalogu','Potvrđeno':'Provjeriti u lekciji'}[state]
            result.append([k,f'{k}.{part}' if part else '', 'Numerirano polje' if part else 'Zajednički odgovor',
                           status,page,h,keypage,r['Ključ SHA256'],r['NCVVO'],state,outcome,chapter,note])
    assert not reviews,list(reviews)[:3]
    assert joined==shared and len({r[0] for r in result})==110 and sum(bool(r[1]) for r in result)==284
    with (root/'analiza/FIL/Otvoreni-zadatci.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Zadatak','Polje','Oblik','Sljedeća provjera','Stranica','Knjižica SHA256','Stranice ključa','Ključ SHA256','NCVVO','Status','Ishod','Plan','Obrazloženje'])
        w.writerows(result)
    print('FIL 284 numerirana polja i 8 zajedničkih odgovora, pregledano',sum(r[9]!='Za pregled' for r in result))

if __name__=='__main__':
    main()
