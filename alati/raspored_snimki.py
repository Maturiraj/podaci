"""Razdvoji varijante iste snimke prema redoslijedu i usporedbi ovojnica."""
from collections import defaultdict, Counter
import csv
from concurrent.futures import ThreadPoolExecutor
import hashlib
import re
import subprocess
import numpy as np
from napredak import rows,root

dest=root/'rokovi-obradeni'
archive=root.parent/'izvori-skripti'/'objekti'

def profile(row):
    h=row['SHA256']
    path=archive/h[:2]/h
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==h
    # Samo vremenski niz razine energije, bez pohrane zvuka ili prijepisa.
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),'-map','0:a:0','-ac','1','-ar','4000','-f','s16le','pipe:1']
    signal=np.frombuffer(subprocess.check_output(cmd),dtype='<i2')
    return np.log1p(np.abs(signal[:len(signal)//200*200].astype('f').reshape(-1,200)).mean(axis=1))

def similar(pair):
    (exam,row),parts=pair
    full=profile(row)
    offset=0
    scores=[]
    for track in parts:
        part=profile(track)
        # Između datoteka često se razlikuje trajanje tišine.
        # Usporedi središnji dio govora u prozoru ±40 s. Zadnji
        # dio obično ima dvije kratke upute odvojene dugom tišinom.
        mask=np.flatnonzero(part>4)
        if len(mask)<40:
            raise ValueError(track['SHA256'])
        center=mask[len(mask)//2]
        a=max(0,center-400)
        b=min(len(part),center+400)
        x=part[a:b].astype(float)
        x-=x.mean()
        y=full[max(0,offset+a-800):offset+b+800].astype(float)
        n=len(x)
        sums=np.cumsum(np.r_[0.,y])
        squares=np.cumsum(np.r_[0.,y*y])
        power=squares[n:]-squares[:-n]-(sums[n:]-sums[:-n])**2/n
        denom=np.sqrt(np.maximum(power,0)*np.dot(x,x))
        valid=denom>1e-6
        scores.append(float(np.max(np.correlate(y,x,'valid')[valid]/denom[valid])))
        offset+=len(part)
    return exam,row['SHA256'],round(min(scores),3),round(float(np.median(scores)),3)

def main():
    grouped=defaultdict(list)
    for row in rows(dest/'Snimke.csv'):
        assert row['Provjera']=='Dekodirano'
        grouped[row['Ispit']].append(row)
    book=defaultdict(set)
    count=Counter()
    for folder in ('Jezici','ENG'):
        for r in rows(dest/folder/'Cestice.csv'):
            if r['Sastavnica']=='Slušanje':
                exam=r.get('Razinski rok') or r['Rok']
                book[exam].add(r['SHA256'])
                count[exam]+=1
    assert book.keys()==grouped.keys()
    parts=defaultdict(dict)
    full=defaultdict(list)
    to_check=[]
    for exam,tracks in grouped.items():
        for row in tracks:
            f=row['Datoteka'].split('/')[-1]
            name=re.search(r'(?<![A-Z])(ENG|NJE|TAL|FRA|SPA)\s*([AB])\b',f.upper())
            if name and (name[1]!=exam[:3] or '-'+name[2]+'-' not in exam):
                assert exam=='SPA-A-2025-II' and 'ENG A D-S068' in f
                to_check.append(('ENG-A-2025-II',row))
                continue
            if len(tracks)==1 or float(row['Završno vrijeme u sekundama'])>880:
                full[exam].append(row)
                continue
            n=re.search(r'(?i)track\s*0?([1-9])\b|^0([1-9])\b',f)
            assert n,(exam,f)
            i=int(n[1] or n[2])
            assert i not in parts[exam]
            parts[exam][i]=row
        if parts[exam]:
            to_check.extend((exam,r) for r in full[exam])
    pairs=[((exam,row),[parts[exam][n] for n in range(1,10)]) for exam,row in to_check]
    with ThreadPoolExecutor(3) as pool:
        comparison={h:(exam,low,median) for exam,h,low,median in pool.map(similar,pairs)}
    results=[]
    for exam,tracks in sorted(grouped.items()):
        numbers={r['SHA256']:i for i,r in parts[exam].items()}
        missing=sorted(set(range(1,10))-parts[exam].keys()) if numbers else []
        for r in tracks:
            h=r['SHA256']
            target,low,median=comparison.get(h,(exam,'',''))
            track=numbers.get(h,'')
            if target!=exam:
                status='Isključiti iz paketa za slušanje'
            elif missing:
                status='Nepotpun niz'
            elif track:
                status='Numerirani dio'
            elif numbers:
                status='Zasebna inačica, ne zbrajati'
            else:
                status='Jedna snimka'
            results.append([exam,count[exam],'|'.join(sorted(book[exam])),track,h,status,','.join(map(str,missing)),target if low!='' else '',low,median,r['NCVVO']])
    with (dest/'Raspored-snimki.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Ispit','Čestica u knjižici','Knjižica SHA256','Broj dijela','Snimka SHA256','Status','Nedostaju dijelovi','Uspoređeno s nizom','Najniža korelacija','Medijan korelacije','NCVVO'])
        w.writerows(results)
    print(len(grouped),count.total(),Counter(r[5] for r in results))
    print(sorted(comparison.values()))

if __name__=='__main__':
    main()
