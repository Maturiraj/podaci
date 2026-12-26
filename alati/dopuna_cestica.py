"""Dodaj čestice koje je strojno izdvajanje preskočilo, a pregled ih je našao u knjižici.

Ulaz: analiza/Dopune-cestica.csv (Skupina;Knjižica;Broj;PDF stranica;Vrsta;Razlog).
Ponovljeno pokretanje ne mijenja već dodane retke.
"""
import csv
from pathlib import Path
import re

root=Path(__file__).resolve().parents[1]

def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        return reader.fieldnames,list(reader)

def write(path,head,data):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,head)
        w.writeheader()
        w.writerows(data)

def order(row):
    return [int(x) for x in re.findall(r'\d+',row['Broj'])]

def main():
    with (root/'analiza/Dopune-cestica.csv').open(encoding='utf-8-sig',newline='') as f:
        additions=list(csv.DictReader(f,delimiter=';'))
    for group in sorted({r['Skupina'] for r in additions}):
        folder=root/'rokovi-obradeni'/group
        head,items=read(folder/'Cestice.csv')
        links,edges=read(folder/'Veze.csv')
        books,book_rows=read(folder/'Knjizice.csv')
        terms,term_rows=read(folder/'Rokovi.csv')
        present={r['Čestica'] for r in items}
        added=0
        for a in additions:
            k=a['Knjižica']+'-P'+a['Broj']
            if a['Skupina']!=group or k in present:
                continue
            same=[r for r in items if r['Knjižica ID']==a['Knjižica']]
            new={**same[0],'Čestica':k,'Broj':a['Broj'],'Vrsta':a['Vrsta'],'Nadređena oznaka':a['Broj'].split('.')[0] if '.' in a['Broj'] else '','PDF stranica':a['PDF stranica'],'Metoda izdvajanja':'Dopuna nakon pregleda knjižice'}
            following=[r for r in same if order(r)>order(new)]
            at=items.index(following[0]) if following else items.index(same[-1])+1
            edge_at=next(i for i,r in enumerate(edges) if r['Čestica']==(following[0] if following else same[-1])['Čestica'])
            items.insert(at,new)
            edges.insert(edge_at if following else edge_at+1,{**dict.fromkeys(links,''),'Čestica':k,'Predmet':new['Predmet'],'Status':'Bez prijedloga','Dokaz':a['Razlog']})
            book,=[r for r in book_rows if r['Knjižica ID']==a['Knjižica']]
            term,=[r for r in term_rows if r['Rok ID']=='-'.join(a['Knjižica'].split('-')[:3])]
            fresh=a['Broj'].split('.')[0] not in {r['Broj'].split('.')[0] for r in same}
            for r in (book,term):
                r['Izdvojene čestice']=int(r['Izdvojene čestice'])+1
                r['Numerirani zadatci']=int(r['Numerirani zadatci'])+fresh
            numbers=sorted((r for r in items if r['Knjižica ID']==a['Knjižica']),key=order)
            book['Prva oznaka']=numbers[0]['Broj'].split('.')[0]
            present.add(k)
            added+=1
        if added:
            for name,h,d in (('Cestice',head,items),('Veze',links,edges),('Knjizice',books,book_rows),('Rokovi',terms,term_rows)):
                write(folder/(name+'.csv'),h,d)
        print(group,'dodano',added)

if __name__=='__main__':
    main()
