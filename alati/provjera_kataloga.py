"""Uspoređuje javne NCVVO kataloge i vremenike s podaci/Katalozi.csv."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import hashlib
from pathlib import Path, PurePosixPath
import re
from urllib.parse import quote, unquote, urldefrag, urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup
import requests


ROOT = Path(__file__).resolve().parents[1]
HOST = 'www.ncvvo.hr'
NASLOVNICA = f'https://{HOST}/'
KATALOG = urljoin(NASLOVNICA, 'ispitni-katalozi-za-drzavnu-maturu-2026-2027/')
KALENDAR = urljoin(NASLOVNICA, 'kategorija/drzavna-matura/kalendar-polaganja/')
NOVOSTI = urljoin(NASLOVNICA, 'kategorija/drzavna-matura/')
GODINA = re.compile(r'2026\s*\.?\s*[/–_-]\s*2027')
OBAVIJEST = re.compile(r'kalendar|vremenik|ispitn\w* katalog|ispitn\w*\s+sadrža', re.I)
IZMJENA = re.compile(r'izmjen|izmijen|isprav|dopun|ažur', re.I)
ZVUK = re.compile(r'glazbeni primjeri|[_-]audio|\.(?:mp3|wav|wma|m4a|ogg)$', re.I)
MAX_BYTES = 100 * 1024 * 1024


def url(putanja, baza=NASLOVNICA):
    p = urlsplit(urljoin(baza, putanja))
    if p.scheme != 'https' or p.netloc != HOST:
        return ''
    return urlunsplit((p.scheme, p.netloc, quote(unquote(p.path), safe='/'), p.query, ''))


def tekst(element):
    return ' '.join(element.stripped_strings)


def citaj(putanja):
    with putanja.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def zapisi(putanja, redovi):
    with putanja.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(redovi[0]))
        w.writeheader()
        w.writerows(redovi)


def zahtjev(adresa, metoda='GET'):
    # Slijedimo najviše četiri preusmjeravanja, uvijek samo prema službenom hostu.
    for _ in range(5):
        r = requests.request(metoda, adresa, timeout=(12, 45), stream=True,
                             allow_redirects=False, headers={'Cache-Control': 'no-cache', 'Accept-Encoding': 'identity'})
        if r.is_redirect:
            sljedeca = url(r.headers['Location'], adresa)
            r.close()
            if not sljedeca:
                raise ValueError('Preusmjeravanje izvan službenog hosta.')
            adresa = sljedeca
        else:
            return r
    raise ValueError('Previše preusmjeravanja.')


def oznaka_vremena(soup, trazeno):
    tag = soup.find('meta', attrs={'property': f'article:{trazeno}_time'})
    return tag.get('content', '') if tag else ''


def stranica(adresa):
    rezultat = {'URL': adresa, 'Završni URL': '', 'HTTP': '', 'Naslov': '',
                'Objavljeno UTC': '', 'Izmijenjeno UTC': '', 'SHA256 HTML': '', 'Napomena': ''}
    try:
        with zahtjev(adresa) as r:
            rezultat.update({'Završni URL': r.url, 'HTTP': r.status_code})
            r.raise_for_status()
            html = r.content
        soup = BeautifulSoup(html, 'html.parser')
        naslov = soup.find('h1') or soup.find('title')
        rezultat.update({'Naslov': tekst(naslov) if naslov else '',
                         'Objavljeno UTC': oznaka_vremena(soup, 'published'),
                         'Izmijenjeno UTC': oznaka_vremena(soup, 'modified'),
                         'SHA256 HTML': hashlib.sha256(html).hexdigest()})
        return rezultat, soup
    except (requests.RequestException, ValueError) as e:
        rezultat['Napomena'] = f'{type(e).__name__}: {e}'
        return rezultat, None


def dokumenti_sa_stranice(adresa, soup):
    nadeno = defaultdict(set)
    if soup:
        for link in soup.select('.entry-content a[href]'):
            cilj = url(link['href'], adresa)
            if cilj and PurePosixPath(urlsplit(cilj).path).suffix.lower() in {'.pdf', '.zip', '.docx', '.odt'}:
                nadeno[(adresa, cilj)].add(tekst(link))
    return nadeno


def kandidati_objava(adresa, soup):
    if soup is None:
        return {}
    ciljevi = {}
    for a in soup.select('h2.entry-title a[href], .entry-content a[href]'):
        cilj = url(a['href'], adresa)
        naslov = tekst(a)
        if cilj and not PurePosixPath(urlsplit(cilj).path).suffix and GODINA.search(naslov + ' ' + cilj) and OBAVIJEST.search(naslov):
            ciljevi[cilj] = naslov
    return ciljevi


def dokument(adresa, opisi, lokalna):
    putanja = unquote(urlsplit(adresa).path)
    datoteka = PurePosixPath(putanja).name
    samo_meta = bool(ZVUK.search(datoteka + ' ' + ' '.join(opisi)))
    velicine = {str(r['Bajtovi']) for r in lokalna if r['Bajtovi']}
    sazetci = {r['SHA256'].lower() for r in lokalna if r['SHA256']}
    if len(velicine) > 1 or len(sazetci) > 1:
        raise ValueError(f'Proturječne vrijednosti u lokalnoj tablici za {adresa}.')
    rez = {'URL': adresa, 'Naziv': datoteka, 'Metoda': 'HEAD' if samo_meta else 'GET', 'HTTP': '', 'Završni URL': '',
           'Lokalni bajtovi': next(iter(velicine), ''), 'Živi bajtovi': '', 'Lokalni SHA256': next(iter(sazetci), ''),
           'Živi SHA256': '', 'ETag': '', 'Last-Modified': '', 'Stanje': '', 'Napomena': ''}
    try:
        with zahtjev(adresa, rez['Metoda']) as r:
            rez.update({'HTTP': r.status_code, 'Završni URL': r.url, 'ETag': r.headers.get('ETag', ''),
                        'Last-Modified': r.headers.get('Last-Modified', '')})
            r.raise_for_status()
            if samo_meta:
                rez.update({'Živi bajtovi': r.headers.get('Content-Length', ''), 'Stanje': 'Samo poveznica i HTTP metapodaci'})
                return rez
            digest = hashlib.sha256()
            velicina = 0
            for dio in r.iter_content(256 * 1024):
                if not dio:
                    continue
                if not velicina:
                    prefiks = b'%PDF-' if datoteka.lower().endswith('.pdf') else b'PK'
                    if not dio.startswith(prefiks):
                        raise ValueError('Neočekivan potpis dokumenta.')
                velicina += len(dio)
                if velicina > MAX_BYTES:
                    raise ValueError('Dokument je iznad granice veličine auditiranja.')
                digest.update(dio)
            if not velicina:
                raise ValueError('Prazan odgovor.')
            sha = digest.hexdigest()
            rez.update({'Živi bajtovi': velicina, 'Živi SHA256': sha})
            if not lokalna:
                rez['Stanje'] = 'Nova poveznica · hashan dokument'
            elif not sazetci:
                rez['Stanje'] = 'Nema lokalnog SHA256 za usporedbu'
            elif sha in sazetci and str(velicina) in velicine:
                rez['Stanje'] = 'Istovjetan SHA256 i veličina'
            elif sha in sazetci:
                rez['Stanje'] = 'Istovjetan SHA256 · razlikuje se zapisana veličina'
            else:
                rez['Stanje'] = 'Promijenjen SHA256 na istom URL-u'
    except (requests.RequestException, ValueError) as e:
        rez.update({'Stanje': 'Nepotvrđeno', 'Napomena': f'{type(e).__name__}: {e}'})
    return rez


def planovi(po_url, veze):
    redovi = []
    for plan in citaj(ROOT / 'analiza' / 'Predmeti.csv'):
        f = ROOT / 'analiza' / plan['Plan'] / 'Katalog.csv'
        reference = {url(urldefrag(r['Referenca'])[0]) for r in citaj(f) if r['Referenca']}
        if not reference or '' in reference:
            raise ValueError(f'Plan {plan["Plan"]} nema valjanu referencu kataloga.')
        for referenca in sorted(reference):
            d = po_url.get(referenca, {})
            redovi.append({'Plan': plan['Plan'], 'Predmet': plan['Predmet'], 'Katalog': referenca,
                           'Na službenoj stranici': 'Da' if (KATALOG, referenca) in veze else 'Ne',
                           'Stanje otiska': d.get('Stanje', 'Nedostaje u tablici dokumenata')})
    return redovi


def objave(ulazi, zive_objave, poznate):
    dokazi = []
    for stranica_url, naslov in sorted(zive_objave.items()):
        if IZMJENA.search(naslov):
            razred = 'Objava izmjene'
        elif stranica_url == KATALOG:
            razred = 'Kataloški pregled'
        else:
            razred = 'Vremenik ili povezana objava'
        stanje = 'Već u lokalnome popisu izvora' if stranica_url in poznate else 'Izvan lokalnoga popisa izvora'
        dokazi.append({'Opis': naslov, 'Vrsta': razred, 'URL': stranica_url,
                       'Pronađeno na': ' | '.join(sorted(ulazi[stranica_url])), 'Stanje': stanje})
    return dokazi


def provjeri(odrediste, radnici):
    izvori = citaj(ROOT / 'podaci' / 'Katalozi.csv')
    stare_veze = defaultdict(list)
    zapisi_po_url = defaultdict(list)
    za_ht = {KATALOG, KALENDAR, NOVOSTI}
    for r in izvori:
        cilj, izvor = url(r['URL']), url(r['Izvor'])
        if not cilj or not izvor:
            raise ValueError(f'Nevažeća službena poveznica: {r["URL"]}')
        stare_veze[(izvor, cilj)].append(r)
        zapisi_po_url[cilj].append(r)
        za_ht.add(izvor)
    trazilice = {url('?s=' + izraz) for izraz in ('izmjena+ispitnog+kataloga+2027', 'ispravak+ispitnog+kataloga+2027',
                                                 'izmijenjen+vremenik+2027', 'ispitni+katalog+2026+2027')}
    za_ht.update(trazilice)
    pronadene_objave = {}
    objave_izvori = defaultdict(set)
    stranice_meta = {}
    zive_veze = {}
    with ThreadPoolExecutor(max_workers=radnici) as pool:
        while za_ht:
            krug = sorted(za_ht - stranice_meta.keys())
            za_ht.clear()
            for adresa, (meta, soup) in zip(krug, pool.map(stranica, krug), strict=True):
                stranice_meta[adresa] = meta
                zive_veze.update(dokumenti_sa_stranice(adresa, soup))
                for cilj, naslov in kandidati_objava(adresa, soup).items():
                    pronadene_objave[cilj] = naslov
                    objave_izvori[cilj].add(adresa)
                    if cilj not in stranice_meta:
                        za_ht.add(cilj)
        sve_adrese = sorted(set(zapisi_po_url) | {cilj for _, cilj in zive_veze})
        opisi_uz_url = defaultdict(set)
        for (_, cilj), tekstovi in zive_veze.items():
            opisi_uz_url[cilj].update(tekstovi)
        for cilj, redovi in zapisi_po_url.items():
            opisi_uz_url[cilj].update(r['Opis'] for r in redovi)
        provjere = list(pool.map(lambda cilj: dokument(cilj, opisi_uz_url[cilj], zapisi_po_url.get(cilj, [])), sve_adrese))
    po_url = {r['URL']: r for r in provjere}
    poveznice = []
    for izvor, cilj in sorted(set(stare_veze) | set(zive_veze)):
        stare = stare_veze.get((izvor, cilj), [])
        zive = zive_veze.get((izvor, cilj), set())
        status = ('Potvrđena URL poveznica' if stare and zive else 'Nova na službenoj stranici' if zive
                  else 'Nepotvrđena izvorna stranica' if stranice_meta[izvor]['HTTP'] != 200
                  else 'Nije navedena na prethodnom izvoru')
        poveznice.append({'Izvor': izvor, 'URL': cilj, 'Lokalni opis': ' | '.join(sorted({r['Opis'] for r in stare})),
                           'Trenutni opis': ' | '.join(sorted(zive)), 'Stanje': status})
    predmeti = planovi(po_url, zive_veze)
    obavijesti = objave(objave_izvori, pronadene_objave, {izvor for izvor, _ in stare_veze})
    odrediste.mkdir(parents=True, exist_ok=True)
    for n, redovi in (('Stranice', list(stranice_meta.values())), ('Poveznice', poveznice), ('Datoteke', provjere),
                      ('Predmeti', predmeti), ('Objave', obavijesti)):
        if redovi:
            zapisi(odrediste / f'{n}.csv', redovi)
    vrijeme = datetime.now(timezone.utc).isoformat(timespec='seconds')
    suma = Counter(r['Stanje'] for r in provjere)
    print(vrijeme, f'{len(predmeti)} planova, {len(sve_adrese)} različita dokumenta, {len(poveznice)} poveznica.', dict(suma))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cilj', type=Path, default=ROOT / 'rokovi-obradeni' / 'Katalozi')
    parser.add_argument('--radnici', type=int, default=6)
    args = parser.parse_args()
    if not 1 <= args.radnici <= 12:
        parser.error('Broj radnika mora biti od 1 do 12.')
    provjeri(args.cilj, args.radnici)


if __name__ == '__main__':
    main()
