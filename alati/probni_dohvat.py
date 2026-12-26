"""Provjeri postoje li poveznice probnog roka i vraćaju li početak ZIP-a."""
import csv
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
from napredak import rows, root


def probe(row):
    url = row['URL'].replace('http://', 'https://', 1)
    if urlparse(url).hostname != 'dokumenti.ncvvo.hr':
        raise ValueError(url)
    try:
        with requests.get(url, headers={'Range':'bytes=0-31'}, timeout=(10,25), stream=True) as resp:
            status = str(resp.status_code)
            header = next(resp.iter_content(32), b'')
            ok = status in ('200', '206') and header.startswith(b'PK')
    except requests.RequestException as exc:
        status, ok = type(exc).__name__, False
    return [row['ID'], row['Oznaka NCVVO'], row['Objava'], url, status,
            'ZIP za zaseban pregled' if ok else 'Bez potvrde', datetime.now(timezone.utc).date().isoformat()]


def main():
    trial = [r for r in rows('podaci/Paketi.csv') if r['Vrsta ili signal']=='Probni']
    source, = {r['Objava'] for r in trial}
    if urlparse(source).hostname!='www.ncvvo.hr':
        raise ValueError(source)
    html = requests.get(source, timeout=25)
    html.raise_for_status()
    links = {e['href'] for e in BeautifulSoup(html.content,'html.parser').select('a[href]') if '.zip' in e['href'].lower()}
    if not trial or links != {r['URL'] for r in trial}:
        raise ValueError('Promijenjene poveznice probnog roka, provjeriti objavu')
    with ThreadPoolExecutor(max_workers=2) as pool:
        data = list(pool.map(probe,trial))
    with (root/'provjera/Probni-2022.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['ID','Oznaka','Objava s potvrđenom poveznicom','Provjereni URL','GET prvih 32 bajta','Ishod','Datum UTC'])
        out.writerows(data)
    print([r[4:6] for r in data])


if __name__ == '__main__':
    main()
