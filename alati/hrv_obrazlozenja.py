"""Veza s izvornim obrazloženjima. Izvoz samo referenci i naših odluka."""
import csv
import hashlib
import re
import fitz
from napredak import rows,root

def main():
    key,=[r for r in rows('podaci/PDF.csv') if r['SHA256'].startswith('1f9aa8a2069a4c6ca54')]
    sha=key['SHA256']
    path=root.parent/'izvori-skripti'/'objekti'/sha[:2]/sha
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    refs={}
    with fitz.open(path) as book:
        for page in book:
            text=page.get_text()
            numbers=re.findall(r'(?m)^([0-9]+)\.\s+(?:To|Priz|Za|Sv)',text)
            assert len(numbers)==text.count('Obrazovni ishod')
            for n in numbers:
                assert n not in refs
                refs[n]=page.number+1
    assert list(map(int,refs))==list(range(1,73))
    items=[]
    for r in rows('rokovi-obradeni/HRV/Provjerene-veze.csv'):
        if not r['ID'].startswith('2012-IA-') or 'E1' in r['ID']:
            continue
        n=r['ID'].split('-')[-1].split('.')[0]
        items.append([r['ID'],n,refs[n],r['Ishod'],r['Plan'],r['Odluka'],key['Datoteka'],sha,r['NCVVO']])
    assert len(items)==80
    with (root/'rokovi-obradeni/HRV/Obrazlozenja-2012-IA.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Izvorni broj','PDF stranica obrazloženja','Ishod 2027','Poglavlje','Prosudba','Datoteka','SHA256','NCVVO'])
        w.writerows(items)
if __name__=='__main__':
    main()
