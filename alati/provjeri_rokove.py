"""Ponovno čitanje javnih izvora. Spremi samo otiske i nalaze, bez objave izvornih datoteka."""
import argparse,csv,hashlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from urllib.parse import urlparse
import requests
from napredak import rows,root

def probe(url):
    assert urlparse(url).hostname in ('dokumenti.ncvvo.hr','www.ncvvo.hr','ncvvo.hr')
    h=hashlib.sha256()
    size=0
    prefix=b''
    try:
        with requests.get(url,timeout=(10,45),stream=True) as response:
            if response.status_code!=200:
                return str(response.status_code),'',0
            for chunk in response.iter_content(1024*256):
                h.update(chunk)
                prefix=(prefix+chunk)[:5]
                size+=len(chunk)
    except requests.RequestException as e:
        return type(e).__name__,'',0
    kind='PDF' if prefix==b'%PDF-' else 'ZIP' if prefix.startswith(b'PK') else 'Drugi sadržaj'
    return kind,h.hexdigest(),size

def check(entry):
    r,expected=entry
    url=r['URL'].replace('http://','https://',1)
    kind,digest,size=probe(url)
    if kind in ('ZIP','PDF'):
        status='Isti otisak' if expected==digest else 'Promjena za pregled' if expected else 'Pronađen prilog za pregled'
    else:
        status='Bez potvrde'
    return [r['ID paketa'],r['Vrsta ili signal'],r['Dohvat'],kind,status,size,digest,expected,url,r['Objava'],datetime.now(timezone.utc).date().isoformat()]

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('subject',choices=['LOG','FIL','VJE','PIG','LIU','HRV','SOC','PSI'])
    args=parser.parse_args()
    packages={r['ID']:r['SHA256 paketa'] for r in rows('podaci/Paketi.csv')}
    source={r['ID paketa']:r for r in rows('rokovi/'+args.subject+'.csv')}
    with ThreadPoolExecutor(max_workers=3) as pool:
        result=list(pool.map(check,[(r,packages[k]) for k,r in source.items()]))
    with (root/'analiza'/args.subject/'Ponovni-dohvat.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow(['Paket','Vrsta','Prvi dohvat','Ponovni dohvat','Status','Bajtova','Provjereni SHA256','Arhivski SHA256','Provjereni URL','Objava','Datum UTC'])
        w.writerows(result)
    from collections import Counter
    print(args.subject,Counter(r[4] for r in result))
