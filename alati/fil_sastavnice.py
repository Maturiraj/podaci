"""Odvoji numerirana polja otvorenih zadataka od zahtjeva u zajedničkom odgovoru."""
import csv
import re
from napredak import root, rows
from povezivanje_podzadatci import texts

shared = {
    'FIL-2010-I-K1-P7','FIL-2010-I-K1-P8','FIL-2010-II-K1-P7','FIL-2010-II-K1-P8',
    'FIL-2011-I-K1-P5','FIL-2011-I-K1-P7','FIL-2011-II-K1-P4','FIL-2011-II-K1-P8',
}

def main():
    parents={r['ID']:r for r in rows('rokovi-obradeni/Prosudbe.csv') if r['ID'].startswith('FIL-')}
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
            result.append([k,f'{k}.{part}' if part else '', 'Numerirano polje' if part else 'Zajednički odgovor',
                           status,page,h,r['Stranica ključa'],r['Ključ SHA256'],r['NCVVO']])
    assert joined==shared and len({r[0] for r in result})==110 and sum(bool(r[1]) for r in result)==284
    with (root/'analiza/FIL/Otvoreni-zadatci.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Zadatak','Polje','Oblik','Sljedeća provjera','Stranica','Knjižica SHA256','Stranica ključa za zadatak','Ključ SHA256','NCVVO'])
        w.writerows(result)
    print('FIL 284 numerirana polja i 8 zajedničkih odgovora')

if __name__=='__main__':
    main()
