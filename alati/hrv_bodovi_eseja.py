"""Numerički rasponi praznih obrazaca. Ne nadomještaju opisivače ni godišnji katalog."""
import csv
from collections import Counter,defaultdict
from hashlib import sha256
import fitz
from napredak import rows,root

def read_form(page):
    # Redak s nulom ima jedan kvadratić više od najvećeg dopuštenog broja bodova.
    boxes={(round(d['rect'].x0),round(d['rect'].y0)) for d in page.get_drawings()
           if abs(d['rect'].width-11.34)<.11 and abs(d['rect'].height-11.34)<.11}
    groups=Counter(y for x,y in boxes if x<300 and 180<=y<700)
    points=[n-1 for _,n in sorted(groups.items()) if n>=2]
    start=next(i for i in range(len(points)) if points[i:i+5]==[2,4,6,4,4])
    points=points[start:]
    parts=points[:5],points[5:8],points[8:]
    assert list(map(sum,parts))==[20,6,14],points
    return [' + '.join(map(str,p)) for p in parts]

def main():
    pdf=defaultdict(list)
    for r in rows('podaci/PDF.csv'):
        if int(r['Broj stranica'])<=2 and any(x in r['Datoteka'].lower() for x in ('esej','ocjen',' e-','vred')):
            pdf[r['Paket']].append(r)
    urls={r['Paket']:r['URL'] for r in rows('analiza/HRV/Ulazi.csv')}
    data=[]
    for item in rows('analiza/HRV/Izbor.csv'):
        if item['Uloga']!='esej' or int(item['Ispit'][:4])>=2016:
            continue
        for form in pdf[item['Paket']]:
            digest=form['SHA256']
            path=root.parent/'izvori-skripti'/'objekti'/digest[:2]/digest
            assert sha256(path.read_bytes()).hexdigest()==digest
            with fitz.open(path) as doc:
                data.append([item['Ispit'],*read_form(doc[0]),40,form['Datoteka'],1,digest,urls[item['Paket']]])
    with (root/'rokovi-obradeni/HRV/Obrasci-eseja.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Ispit','A','B','C','Najviše bodova','Obrazac','PDF stranica','SHA256','NCVVO'])
        w.writerows(sorted(data))
    print(len(data),'obrazaca iz',len(set(r[0] for r in data)),'inačica')
if __name__=='__main__':
    main()
