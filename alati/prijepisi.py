"""Pregledaj sadržaj prvih stranica i poveži označene prijepise s knjižicama."""
import csv
from collections import defaultdict
import hashlib
import fitz
from napredak import rows,root

dest=root/'rokovi-obradeni'
starts={
'ENG-A-2011-zimski':'Higher Matura Exam',
'ENG-B-2011-zimski':'Basic Matura Exam',
'ENG-B-2010-I':'osnovnoj razini serije DS001',
'ENG-A-2010-I':'višoj razini serije DS002',
'NJEM-B-2010-I':'Njemačkoga jezika na osnovnoj',
'NJEM-A-2010-I':'Njemačkoga jezika na višoj',
'FRA-B-2010-I':'Transcription-A2',
'FRA-A-2010-I':'Transcription-B1',
'SPA-B-2010-I':'Transkripcija test 2 A2',
'SPA-A-2010-I':'Salamanca',
}

def main():
    grouped=defaultdict(set)
    sources={}
    for folder in ('ENG','Jezici'):
        for r in rows(dest/folder/'Cestice.csv'):
            if r['Sastavnica']=='Slušanje':
                e=r.get('Razinski rok') or r['Rok']
                grouped[r['Paket']].add((e,r['SHA256'],r['NCVVO']))
    for r in rows('podaci/PDF.csv'):
        if 'transkript' not in r['Datoteka'].casefold():
            continue
        (e,book,url),=grouped[r['Paket']]
        h=r['SHA256']
        file=root.parent/'izvori-skripti'/'objekti'/h[:2]/h
        assert hashlib.sha256(file.read_bytes()).hexdigest()==h and e not in sources
        with fitz.open(file) as doc:
            assert starts[e] in ' '.join(doc[0].get_text().split())
            sources[e]=[e,book,h,len(doc),r['Datoteka'],url]
    assert sources.keys()==starts.keys()
    with (dest/'Prijepisi.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Ispit','Knjižica SHA256','Prijepis SHA256','Stranice','Datoteka','NCVVO'])
        w.writerows(sources[k] for k in sorted(sources))
    print(len(sources),'prijepisa prema nazivu, paketu i prvoj stranici')

if __name__=='__main__':
    main()
