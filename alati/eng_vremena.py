"""Orijentacijski početci odlomaka prema lokalnom ASR-u. Ne mijenja Prosudbe.csv."""
import csv,hashlib,re,subprocess
from collections import Counter
from functools import cache
import fitz
from napredak import rows,root

archive=root.parent/'izvori-skripti'
directory=root/'analiza/ENG/slusanje'

@cache
def source(h):
    p=archive/'objekti'/h[:2]/h
    with p.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==h
    return p

@cache
def pages(h):
    with fitz.open(source(h)) as doc:
        return [' '.join(p.get_text().split()) for p in doc]

@cache
def duration(h):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',source(h)]))

def main():
    audio={(r['Ispit'],int(r['Broj dijela'])):r for r in rows('rokovi-obradeni/Raspored-snimki.csv') if r['Status']=='Numerirani dio'}
    items={r['Čestica']:r for r in rows('rokovi-obradeni/ENG/Cestice.csv') if r['Sastavnica']=='Slušanje'}
    keys=list(rows('rokovi-obradeni/Kandidati-kljuceva.csv'))
    requirements={r['ID']:r for p in 'AB' for r in rows(f'rokovi-obradeni/Skripte/ENG-{p}.csv')}
    result=[]
    for f in sorted(directory.glob('20*.txt')):
        counts=Counter()
        for line in f.read_text().splitlines():
            level,part,start,repeat,outcome,note=line.split(' ',5)
            exam='ENG-'+level+'-'+f.stem
            counts[exam]+=1
            n=counts[exam]
            ident=exam+'-L'+str(n)
            item=items[ident]
            row=audio[exam,int(part)]
            book=item['SHA256']
            h=row['Snimka SHA256']
            assert int(item['Skupina'])*2==int(part) and book==row['Knjižica SHA256']
            assert 0<=int(start)<int(repeat)<duration(h)
            page=int(item['PDF stranica'])
            text=pages(book)[page-1]
            if part=='2':
                assert n<=5 and re.search(r'Questions 1[-–]5',text),ident
            else:
                number=re.compile(r'(?<![-–])\b'+str(n)+r' (?=[A-Za-z])')
                if not number.search(text):
                    assert number.search(pages(book)[page]),ident
                    page+=1
            key,=[k['SHA256 kandidata'] for k in keys if k['SHA256 ispita']==book and k['Signal'].startswith('Ključ') and k['Paket']==item['Paket']]
            key_page,=[i for i,t in enumerate(pages(key),1) if 'SLUŠANJE' in t and re.search(r'\b'+str(n)+r'\.? [A-H]\b',t.split('SLUŠANJE')[-1])]
            year=int(f.stem[:4])
            school=f'{year-1}./{year}.'
            assert school in pages(key)[0] and school in pages(book)[0],ident
            code=('ENG-A-10-' if level=='A' else 'ENG-B-46-')+outcome.zfill(3)
            chapter='ENG-A N1' if level=='A' else 'ENG-B 11'
            assert chapter in requirements[code]['Poglavlja'].split(', ')
            result.append([ident,part,start,repeat,'Dvojba' if note.startswith('?') else 'Za preslušavanje',code,chapter,note.lstrip('?'),page,key_page,h,book,key,row['NCVVO']])
        assert counts=={'ENG-A-'+f.stem:25,'ENG-B-'+f.stem:20}, f
    with (directory/'Vremena.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Dio','Prvi prolaz s','Ponavljanje s','Status','Prijedlog ishoda','Prijedlog poglavlja','Provjeriti','PDF stranica','Stranica ključa','Snimka SHA256','Knjižica SHA256','Ključ SHA256','Paket NCVVO'])
        w.writerows(result)
    print(len(result),Counter(r[4] for r in result))
if __name__=='__main__':
    main()
