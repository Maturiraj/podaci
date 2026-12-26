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

# Ručno provjerene skenirane stranice prvog roka. OCR pogrešno čita dio oznaka.
SCANS = {
    'ENG-A-2021-I': ('D-S039', 'c8887f9dde90b2eeb7204d144dba3260c2cf6198946b9667802b4988efd71a48', 25),
    'ENG-B-2021-I': ('D-S050', 'd946f65e429232f2ff64eada3fe00130edd4962bdf217f8fde3f2c699f1cab35', 20),
}


def key_location(exam, book, key, n):
    cover = pages(book)[0]
    sheets = pages(key)
    year = int(exam.split('-')[2])
    school = f'{year-1}./{year}.'
    if exam in SCANS:
        variant, expected, last = SCANS[exam]
        assert len(sheets) == 1 and key == expected and 1 <= n <= last, exam
        assert f'ENG {exam[4]} IK-2 {variant}' in cover, exam
        return 1
    assert school in sheets[0], exam
    if year == 2021:
        variant = {'A': 'D-S043', 'B': 'D-S054'}[exam[4]]
        assert f'ENG {exam[4]} IK-2 {variant}' in cover, exam
        assert f'ENG {exam[4]} {variant}' in sheets[0], exam
    else:
        assert school in cover, exam
    matches = []
    for i, text in enumerate(sheets, 1):
        parts = re.split('SLUŠANJ[AE]', text)
        if len(parts)>1 and re.search(r'\b'+str(n)+r'\.? [A-H]\b', parts[-1]):
            matches.append(i)
    assert len(matches) == 1, (exam, n, matches)
    return matches[0]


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
            key_page = key_location(exam, book, key, n)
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
