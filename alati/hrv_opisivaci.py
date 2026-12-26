"""Opisivači samo za četiri određena eseja. Ograničenje duljine nije potpuna ljestvica."""
import csv
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import requests
from bs4 import BeautifulSoup
from napredak import rows,root

source='https://www.ncvvo.hr/ispitni-katalozi-2010-2011/'
folder=root.parent/'izvori-skripti'/'katalozi'/'opisivaci'
folder.mkdir(exist_ok=True,parents=True)
def get(url):
    path=folder/url.split('/')[-1]
    if path.is_file():
        return 'Lokalno',sha256(path.read_bytes()).hexdigest()
    try:
        with requests.get(url.replace('http://','https://'),timeout=15) as result:
            result.raise_for_status()
            data=result.content
        if not data.startswith(b'%PDF'):
            return 'Odgovor nije PDF',''
        path.write_bytes(data)
        return 'Preuzet PDF, pregledati',sha256(data).hexdigest()
    except requests.HTTPError as exc:
        return 'HTTPS '+str(exc.response.status_code),''
    except requests.RequestException as exc:
        return type(exc).__name__,''
def main():
    with requests.get(source,timeout=30) as f:
        f.raise_for_status()
        html=BeautifulSoup(f.content,'html.parser')
    assert '10% od donje granice broja riječi' in ' '.join(html.stripped_strings)
    links={a['href'].split('/')[-1]:a['href'] for a in html.select('a[href*="/Opisivaci/"]')}
    essays={r['ID']:r for r in rows('analiza/HRV/Pitanja.csv')}
    data=[('2011-IA-E1','balzac.pdf','Otac Goriot'),('2011-IA-E2','novak.pdf','Novak i Šimić'),('2011-IB-E1','kovacic.pdf','U registraturi'),('2011-IB-E2','baudelaire.pdf','Albatros')]
    with ThreadPoolExecutor(4) as pool:
        results=list(pool.map(get,[links[file] for _,file,_ in data]))
    with (root/'rokovi-obradeni/HRV/Opisivaci-2011.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Djelo ili autori','Knjižica SHA256','NCVVO objava','Opisivači','Dohvat','Opisivači SHA256','Potvrđeno u objavi'])
        for (code,file,title),(status,digest) in zip(data,results,strict=True):
            assert essays[code]['Tip']=='Esej'
            w.writerow([code,title,essays[code]['SHA256'],source,links[file],status,digest,'Za duljinu vrijedi dopušteno odstupanje 10 % od donje granice.'])
if __name__=='__main__':
    main()
