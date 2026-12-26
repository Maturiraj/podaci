"""Pilot 2026-I. Objavljuje samo indekse mjesta, analitičke veze i metapodatke."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import unicodedata

import fitz


ROOT = Path(__file__).resolve().parents[1]
PLANOVI = ('MAT-A', 'MAT-B', 'ENG-A', 'ENG-B', 'SOC', 'KEM', 'FIZ', 'BIO', 'INF', 'POV', 'GEO', 'PSI')
BROJEVI = {'MAT-A': 45, 'MAT-B': 35, 'SOC': 33, 'KEM': 47, 'FIZ': 35,
           'BIO': 48, 'INF': 36, 'POV': 47, 'GEO': 42, 'PSI': 44}
JEDINICE = dict(zip(PLANOVI, (50, 40, 66, 51, 38, 70, 35, 70, 45, 57, 42, 44), strict=True))
# Granice skupina prema uputama iz pilot-knjižica. ENG ima odvojene sastavnice.
PRVI_OTVORENI = {'MAT-A': 21, 'MAT-B': 21, 'SOC': 18, 'KEM': 36, 'FIZ': 25,
                 'BIO': 36, 'INF': 19, 'POV': 47, 'GEO': 22, 'PSI': 28}
ENG_RASPONI = {
    'ENG-A': {'čitanje': (12, 6, 6, 8, 8), 'slušanje': (5, 8, 6, 6)},
    'ENG-B': {'čitanje': (5, 5, 5, 5, 5, 5), 'slušanje': (5, 5, 5, 5)},
}
OZNAKA = re.compile(r'^\s*(\d{1,2})(?:\.(\d{1,2}))?\.(?=\s+|$)')
RASPORED = re.compile(r'^Questions[ \t]+(\d{1,2})\s*[-–]\s*(\d{1,2})\s*$', re.M)


def citaj(putanja):
    with putanja.open(encoding='utf-8-sig', newline='') as datoteka:
        return list(csv.DictReader(datoteka))


def zapisi(putanja, stupci, redovi):
    with putanja.open('w', encoding='utf-8-sig', newline='') as datoteka:
        pisac = csv.DictWriter(datoteka, fieldnames=stupci)
        pisac.writeheader()
        pisac.writerows(redovi)


def izbor(arhiva, plan):
    ulazi = citaj(ROOT / 'analiza' / plan / 'Ulazi.csv')
    paketi = [r for r in ulazi if r['Godina'] == '2026' and r['Rok'] == 'I'
              and r['Dohvat'] == 'OK' and not re.search(r'(?:[-_]|%20)(?:ITA|SRP|MAG|CES)(?:[-_.]|%20)', r['URL'], re.I)]
    if len(paketi) != 1:
        raise ValueError(f'{plan}: očekivan jedan redovni paket, dobiveno {len(paketi)}.')
    paket, = paketi
    indeks = json.loads((arhiva / 'indeks' / f"{paket['Paket']}.json").read_text())
    if indeks['url'] != paket['URL']:
        raise ValueError(f'{plan}: URL u indeksu ne odgovara paketu.')
    uzorak = r'(?:IK-1|IK-2) D-S\d+\.pdf$|ESEJSKI ZADATAK ZA A RAZINU REDOVNI UCENICI\.pdf$' if plan.startswith('ENG-') else r' D-S\d+\.pdf$'
    knjizice = sorted((n, size, sha) for n, size, sha in indeks['files'] if re.search(uzorak, n, re.I))
    ocekivano = {'ENG-A': 3, 'ENG-B': 2}.get(plan, 1)
    if len(knjizice) != ocekivano:
        raise ValueError(f'{plan}: očekivani broj knjižica {ocekivano}, dobiveno {len(knjizice)}.')
    return paket, knjizice


def stranice(arhiva, datoteka):
    naziv, velicina, sha = datoteka
    if not re.fullmatch(r'[0-9a-f]{64}', sha):
        raise ValueError(naziv)
    putanja = arhiva / 'objekti' / sha[:2] / sha
    with putanja.open('rb') as objekt:
        if putanja.stat().st_size != velicina or hashlib.file_digest(objekt, 'sha256').hexdigest() != sha:
            raise ValueError(f'Neispravan objekt: {naziv}.')
    with fitz.open(putanja, filetype='pdf') as pdf:
        return [unicodedata.normalize('NFKC', s.get_text()) for s in pdf]


def obicne_cestice(plan, tekstovi):
    roditelji = {}
    djeca = {}
    sljedeci = 1
    aktivni = 0
    for stranica, tekst in enumerate(tekstovi[5:], start=6):
        for redak in tekst.splitlines():
            oznaka = OZNAKA.match(redak)
            if oznaka is None:
                continue
            broj, dijete = oznaka.groups()
            broj = int(broj)
            if dijete and broj == aktivni:
                djeca.setdefault(broj, {})[int(dijete)] = stranica
            elif not dijete and broj == sljedeci:
                roditelji[broj] = stranica
                aktivni = broj
                sljedeci += 1
    if len(roditelji) != BROJEVI[plan]:
        raise ValueError(f'{plan}: pronađeno {len(roditelji)} od {BROJEVI[plan]} zadataka.')
    for broj, stranica in roditelji.items():
        jedinice = djeca.get(broj)
        tip = 'izbor' if broj < PRVI_OTVORENI[plan] else 'otvoreni'
        if jedinice:
            if set(jedinice) != set(range(1, max(jedinice) + 1)):
                raise ValueError(f'{plan}: nedostaje podzadatak u {broj}.')
            for dio, polozaj in sorted(jedinice.items()):
                yield '', f'{broj}.{dio}', tip, polozaj, broj, 'redak podzadatka'
        else:
            yield '', str(broj), tip, stranica, '', 'početak zadatka'


def engleske_cestice(plan, naziv, tekstovi):
    if 'ESEJSKI ZADATAK' in naziv:
        if len(tekstovi) != 1 or not re.search(r'\bessay\b', tekstovi[0], re.I):
            raise ValueError(f'{plan}: neprepoznat esej.')
        yield 'pisanje', '1', 'esej', 1, '', 'zaseban zadatak'
        return
    sastavnica = 'čitanje' if 'IK-1' in naziv else 'slušanje'
    rasponi = []
    for stranica, tekst in enumerate(tekstovi, start=1):
        for pocetak, kraj in RASPORED.findall(tekst):
            rasponi.append((int(pocetak), int(kraj), stranica))
        if plan == 'ENG-B' and sastavnica == 'čitanje' and re.search(r'\bWrite\s+\d+\s*[-–]\s*\d+\s+words', tekst):
            yield 'pisanje', '1', 'poruka', stranica, '', 'početak zadatka'
    prethodni = 0
    ocekivano = ENG_RASPONI[plan][sastavnica]
    if tuple(kraj - pocetak + 1 for pocetak, kraj, _ in rasponi) != ocekivano:
        raise ValueError(f'{plan}: neprepoznate skupine za {sastavnica}.')
    for skupina, (pocetak, kraj, stranica) in enumerate(rasponi, start=1):
        if pocetak != prethodni + 1:
            raise ValueError(f'{plan}: prekid niza pitanja za {sastavnica}.')
        prethodni = kraj
        for broj in range(pocetak, kraj + 1):
            yield sastavnica, str(broj), 'pitanje u skupini', stranica, skupina, 'početak skupine'


def izvuci(arhiva):
    for plan in PLANOVI:
        paket, knjizice = izbor(arhiva, plan)
        for datoteka in knjizice:
            naziv, _, sha = datoteka
            tekstovi = stranice(arhiva, datoteka)
            cestice = (engleske_cestice(plan, naziv, tekstovi) if plan.startswith('ENG-')
                       else obicne_cestice(plan, tekstovi))
            for sastavnica, broj, tip, stranica, grupa, sidro in cestice:
                oznaka = {'čitanje': 'R', 'slušanje': 'L', 'pisanje': 'W'}.get(sastavnica, 'P')
                yield {'Čestica': f'{plan}-2026-I-{oznaka}{broj}', 'Plan': plan,
                       'Sastavnica': sastavnica, 'Broj': broj, 'Vrsta': tip, 'Nadređena oznaka': grupa,
                       'PDF stranica': stranica, 'Mjesto reference': sidro, 'Knjižica': naziv,
                       'SHA256': sha, 'Paket': paket['Paket'], 'NCVVO': paket['URL']}


def povezi(cestice, cilj):
    po_id = {r['Čestica']: r for r in cestice}
    if len(po_id) != len(cestice):
        raise ValueError('Ponovljena oznaka čestice.')
    katalog = {r['ID']: r for p in PLANOVI for r in citaj(ROOT / 'analiza' / p / 'Katalog.csv')}
    autorske = citaj(cilj / 'Ocjene.csv')
    veze = []
    primjeri = {}
    for redak in autorske:
        cestica, ishod = redak['Čestica'], redak['Ishod']
        predmet = po_id[cestica]['Plan']
        if not ishod.startswith(predmet + '-'):
            raise ValueError(f'Različiti predmeti u vezi {cestica} / {ishod}.')
        stavka = katalog[ishod]
        planovi = {r['Poglavlje'] for r in citaj(ROOT / 'analiza' / predmet / 'Plan.csv')}
        if redak['Poglavlje'] not in planovi:
            raise ValueError(f"Nepostojeće poglavlje {redak['Poglavlje']}.")
        veze.append({**redak, 'Kataloška poglavlja': stavka['Plan'], 'Katalog': stavka['Referenca']})
        primjeri.setdefault(ishod, []).append(cestica)
    kljucevi = {(r['Čestica'], r['Ishod']) for r in veze}
    if len(kljucevi) != len(veze) or {po_id[r['Čestica']]['Plan'] for r in veze} != set(PLANOVI):
        raise ValueError('Ponovljena veza ili nedostaje plan u pregledanim vezama.')
    obrnute = [{'Ishod': ishod, 'Vrsta': r['Vrsta'], 'Poglavlja': r['Plan'],
                'Pilot primjeri': ' | '.join(primjeri.get(ishod, ())), 'Katalog': r['Referenca']}
               for ishod, r in katalog.items()]
    return veze, obrnute


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arhiva', type=Path, help='korijen obnovljene lokalne arhive (indeks/ i objekti/)')
    parser.add_argument('--cilj', type=Path, default=ROOT / 'pilot', help='mapa u kojoj je Ocjene.csv i koju popunjavamo')
    args = parser.parse_args()
    cestice = list(izvuci(args.arhiva))
    if Counter(r['Plan'] for r in cestice) != JEDINICE:
        raise ValueError('Broj izdvojenih jedinica odstupa od pregledanog pilot-formata.')
    veze, obrnute = povezi(cestice, args.cilj)
    for naziv, redovi in [('Cestice', cestice), ('Veze', veze), ('Ishodi', obrnute)]:
        zapisi(args.cilj / f'{naziv}.csv', list(redovi[0]), redovi)
    print(f'{len(cestice)} čestica, {len(veze)} ručnih prijedloga veza, {len(obrnute)} stavki.')


if __name__ == '__main__':
    main()
