"""Provjeri sadržaj objekata i veze s ispitnim paketima za svaku razinu."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'rokovi-obradeni'


def read(path):
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(name, header, data):
    OUT.mkdir(exist_ok=True)
    with (OUT/name).open('w', encoding='utf-8-sig', newline='') as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(data)


def check(path, digest, size):
    file=path/digest[:2]/digest
    if not file.is_file():
        return 'Nedostaje objekt'
    if file.stat().st_size != size:
        return 'Druga veličina'
    sha=hashlib.sha256()
    with file.open('rb') as src:
        for chunk in iter(lambda: src.read(1024*1024),b''):
            sha.update(chunk)
    return 'OK' if sha.hexdigest()==digest else 'Drugi otisak'


def main(objects):
    packages=defaultdict(list)
    sizes={}
    for x in read('podaci/Datoteke.csv'):
        digest=x['SHA256 datoteke']
        assert len(digest)==64 and all(ch in '0123456789abcdef' for ch in digest)
        assert sizes.setdefault(digest,int(x['Bajtovi']))==int(x['Bajtovi'])
        packages[x['ID paketa']].append(digest)
    if not objects.is_dir() or not (objects/next(iter(sizes))[:2]).is_dir():
        raise FileNotFoundError(objects)
    with ThreadPoolExecutor(max_workers=4) as pool:
        status=dict(zip(sizes,pool.map(lambda h:check(objects,h,sizes[h]),sizes)))
    report,missing=[],[]
    kinds={x['SHA256']:x['Procjena vrste'] for x in read('podaci/PDF.csv')}
    audio={x['SHA256 datoteke'] for x in read('podaci/Datoteke.csv') if Path(x['Naziv u izvorniku']).suffix.lower() in {'.mp3','.wav','.wma','.m4a','.ogg'}}
    for plan in read('analiza/Predmeti.csv'):
        code=plan['Plan']
        inputs=read('analiza/'+code+'/Ulazi.csv')
        hashes=set()
        ok=0
        for item in inputs:
            key=item['Paket']
            if not packages[key]:
                missing.append([code,key,item['Godina'],item['Rok'],item['Dohvat'] if item['Dohvat']!='OK' else 'Bez priloga','',item['URL']])
                continue
            if item['Dohvat']!='OK':
                missing.append([code,key,item['Godina'],item['Rok'],item['Dohvat'],'',item['URL']])
            ok+=1
            hashes.update(packages[key])
            for digest in packages[key]:
                if status[digest]!='OK':
                    missing.append([code,key,item['Godina'],item['Rok'],status[digest],digest,item['URL']])
        checked={h for h in hashes if status[h]=='OK'}
        stats=Counter(kinds.get(h) for h in checked)
        report.append([code,len(inputs),ok,len(hashes),len(checked),len(checked & audio),stats['Moguća knjižica'],stats['Ključ ili rješenja'],stats['Pisanje'],stats['Provjeriti']])
    write('Arhiva.csv',['Plan','Evidentirani paketi','Dohvaćeni s prilogom','Različiti objekti','Provjeren SHA256','Audio','Kandidati knjižica','Kandidati ključeva','Pisanje','Neutvrđena vrsta PDF-a'],report)
    write('Problemi.csv',['Plan','Paket','Godina','Rok','Razlog','SHA256','Izvor'],missing)
    print(len(report),'planova',Counter(status.values()),'stavke za provjeru',len(missing))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--objekti',type=Path,default=ROOT.parent/'izvori-skripti/objekti')
    main(parser.parse_args().objekti)
