"""Indeks redovnih rokova Engleskog jezika iz lokalne arhive NCVVO-a."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import unicodedata

import fitz


ROOT = Path(__file__).resolve().parents[1]
PLANOVI = ('ENG-A', 'ENG-B')
RASPONI = {'ENG-A': {'R': (12, 6, 6, 8, 8), 'L': (5, 8, 6, 6)},
           'ENG-B': {'R': (5, 5, 5, 5, 5, 5), 'L': (5, 5, 5, 5)}}
SEKCIJE = {'R': 'Čitanje', 'L': 'Slušanje', 'W': 'Pisanje'}
FORMATI = {'ENG-A': {'R': ('povezivanje', 'višestruki izbor', 'umetanje rečenica',
                         'dopuna s odabirom', 'dopuna ponuđenim riječima'),
                  'L': ('povezivanje', 'višestruki izbor', 'višestruko povezivanje', 'višestruki izbor')},
           'ENG-B': {'R': ('povezivanje', 'višestruki izbor', 'višestruki izbor', 'umetanje dijelova rečenica',
                          'dopuna s odabirom', 'dopuna ponuđenim riječima'),
                     'L': ('povezivanje', 'višestruki izbor', 'višestruki izbor', 'višestruki izbor')}}
QUESTION_RANGE = re.compile(r'^\s*(?:questions|items)[ \t]+(\d{1,2})\s*[-–—]\s*(\d{1,2})\b', re.I | re.M)
TASK = re.compile(r'^\s*task[ \t]+(\d{1,2})\b', re.I | re.M)
WORD_RANGE = re.compile(r'\b(\d{2,3})\s*(?:[-–—]|to|and)\s*(\d{2,3})\s*words', re.I)
AUDIO = {'.mp3', '.wma', '.wav', '.m4a', '.ogg'}
TRANSLATED = re.compile(r'(?:ITA|SRP|MAG|CES)\.zip$|(?:[-_])(ITA|SRP|MAG|CES|TAL)(?:[-_0-9.])', re.I)


@dataclass(frozen=True)
class Dokument:
    paket: str
    url: str
    naziv: str
    velicina: int
    sha: str

    @property
    def datoteka(self):
        return PurePosixPath(self.naziv).name

    def polja(self):
        return {'Paket': self.paket, 'Datoteka': self.naziv, 'SHA256': self.sha, 'NCVVO': self.url}


def citaj(putanja):
    with putanja.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def zapisi(putanja, redovi):
    with putanja.open('w', encoding='utf-8-sig', newline='') as f:
        pisac = csv.DictWriter(f, fieldnames=list(redovi[0]))
        pisac.writeheader()
        pisac.writerows(redovi)


def oznaka_roka(plan, ulaz):
    return f"{plan}-{ulaz['Godina']}-{ulaz['Rok']}"


def kandidati(arhiva):
    svi = defaultdict(list)
    evidencija = []
    for plan in PLANOVI:
        for ulaz in citaj(ROOT / 'analiza' / plan / 'Ulazi.csv'):
            rok = oznaka_roka(plan, ulaz)
            naziv = ulaz['URL'].split('/')[-1]
            status = 'Kandidat za redovni rok'
            if TRANSLATED.search(naziv):
                status = 'Prijevod ili posebna jezična inačica'
            elif 'prag' in naziv.lower() or 'odluke' in naziv.lower():
                status = 'Pragovi ili odluke'
            elif ulaz['Dohvat'] != 'OK':
                status = 'Paket nije lokalno dostupan'
            elif not naziv.lower().endswith('.zip'):
                status = 'Zaseban PDF izvan redovnih paketa'
            else:
                paket = ulaz['Paket']
                indeks = json.loads((arhiva / 'indeks' / f'{paket}.json').read_text())
                if indeks['url'] != ulaz['URL']:
                    raise ValueError(f'Paket {paket} ima drugi URL u indeksu.')
                svi[rok].extend(Dokument(paket, ulaz['URL'], ime, velicina, sha)
                                for ime, velicina, sha in indeks['files'] if '__MACOSX' not in ime)
            evidencija.append({'Razinski rok': rok, **ulaz, 'Odabir': status})
    return svi, evidencija


def sadrzaj(arhiva, dokument):
    if not re.fullmatch(r'[0-9a-f]{64}', dokument.sha):
        raise ValueError(dokument.sha)
    datoteka = arhiva / 'objekti' / dokument.sha[:2] / dokument.sha
    data = datoteka.read_bytes()
    if len(data) != dokument.velicina or hashlib.sha256(data).hexdigest() != dokument.sha:
        raise ValueError(f'Neispravan objekt {datoteka.name}: {dokument.datoteka}.')
    return data


def kandidat_pdf(dokument):
    ime = dokument.datoteka
    return (ime.lower().endswith('.pdf')
            and re.search(r'knji[žºz]ic|\bIK\s*[-_]\s*[123]|\besej|\bENG-[VO]-C-', ime, re.I)
            and not re.search(r'ispunjen|to[nčc]{1,2}nim|rje[šs]enj|klju[čc]|transkrip|koncept|ocjenj|^list', ime, re.I))


def stranice(arhiva, dokument):
    with fitz.open(stream=sadrzaj(arhiva, dokument), filetype='pdf') as pdf:
        return [unicodedata.normalize('NFKC', s.get_text()) for s in pdf]


def skupine(tekstovi):
    return [(stranica, int(m[1]), int(m[2]), s)
            for stranica, s in enumerate(tekstovi, 1) for m in QUESTION_RANGE.finditer(s)]


def pisanje(plan, dokument, tekstovi, pocetak):
    prijedlozi = []
    for stranica, s in enumerate(tekstovi, 1):
        if stranica < pocetak:
            continue
        ravno = ' '.join(s.split())
        broj_rijeci = WORD_RANGE.search(ravno)
        if not broj_rijeci or not re.search(r'\bwrite\b', ravno, re.I):
            continue
        if plan == 'ENG-A' and not re.search(r'\bessay\b', ravno, re.I):
            continue
        minimum, maksimum = map(int, broj_rijeci.groups())
        if minimum >= maksimum or not 30 <= minimum <= 250:
            raise ValueError(f'Neobičan raspon riječi u {dokument.datoteka}.')
        prijedlozi.append((stranica, minimum, maksimum, TASK.search(s)))
    return prijedlozi


def odaberi_pisanje(rok, kandidati_pisanja):
    # Ako su objavljeni zaseban zadatak i ispitna knjižica, izvornu uputu daje zaseban zadatak.
    zasebni = [(d, w) for d, w in kandidati_pisanja if re.search('esej', d.datoteka, re.I)]
    izbor = zasebni or kandidati_pisanja
    if len(izbor) != 1:
        raise ValueError(f'{rok}: nije moguće odrediti jedinstveni zadatak pisanja: '
                         f'{[(d.datoteka, w[0]) for d, w in izbor]}')
    return izbor[0]


def prepoznaj(rok, arhiva, dokumenti):
    plan = rok[:5]
    dijelovi = {}
    kandidati_pisanja = []
    for dokument in dokumenti:
        if not kandidat_pdf(dokument):
            continue
        s = stranice(arhiva, dokument)
        grupe = skupine(s)
        duljine = tuple(kraj - poc + 1 for _, poc, kraj, _ in grupe)
        oznaka = next((oznaka for oznaka, ocekivanje in RASPONI[plan].items() if ocekivanje == duljine), '')
        if oznaka:
            if oznaka in dijelovi:
                raise ValueError(f'{rok}: više knjižica za {oznaka}.')
            dijelovi[oznaka] = (dokument, grupe)
        elif grupe:
            raise ValueError(f'{rok}: neprepoznat raspored u {dokument.datoteka}: {duljine}.')
        # B zadatak pisanja slijedi na stranicama nakon posljednje skupine čitanja.
        if plan == 'ENG-A' or oznaka == 'R':
            pocetak = 1 if plan == 'ENG-A' else grupe[-1][0] + 1
            for w in pisanje(plan, dokument, s, pocetak):
                kandidati_pisanja.append((dokument, w))
    if set(dijelovi) != {'R', 'L'}:
        raise ValueError(f'{rok}: nedostaje sastavnica čitanja ili slušanja.')
    return dijelovi, odaberi_pisanje(rok, kandidati_pisanja)


def predlozi_veze(plan, dio, grupa, format_zadatka):
    # Jedinica dokaza za čitanje i slušanje je skupina. Specifične čestice mogu ispitivati uži ishod.
    if plan == 'ENG-A':
        if dio == 'W':
            return [('11-007', '13'), ('11-008', '14'), ('11-009', '14'), ('11-010', '14')]
        if dio == 'L':
            return [('10-009', 'N1')]
        return [[('09-003', '17')], [('09-003', '18')], [('10-005', '17')],
                [('10-006', '12')], [('10-006', '10')]][grupa - 1]
    if dio == 'W':
        return [('45-013', '10'), ('45-014', '10')]
    if dio == 'L':
        return [('46-002', '11')]
    if format_zadatka in {'dopuna obrasca', 'upis kratkog odgovora'}:
        return [('45-003', '09')]
    return [[('44-002', '09')], [('44-002', '09')], [('44-002', '09')],
            [('45-005', '09')], [('45-006', '09')], [('45-006', '09')]][grupa - 1]


def oblik_skupine(plan, vrsta, broj, tekst):
    zaglavlje = QUESTION_RANGE.search(tekst)
    uputa = ' '.join(tekst[zaglavlje.end():].split())[:380].lower()
    if vrsta == 'R' and (plan, broj) in {('ENG-A', 5), ('ENG-B', 6)}:
        if re.search(r'write your answer only here|fill each space.{0,30}with one word|write one word (?:for each space|(?:that|which) best completes)', uputa):
            return 'dopuna bez ponuđenih riječi'
    if plan == 'ENG-B' and vrsta == 'R' and broj == 3:
        if 'complete the form' in uputa:
            return 'dopuna obrasca'
        if re.search(r'write one or two words|write your answers on the lines', uputa):
            return 'upis kratkog odgovora'
    return FORMATI[plan][vrsta][broj - 1]


def metadata_roka(rok, dijelovi, zapis_pisanja):
    plan = rok[:5]
    for vrsta, (dokument, grupe) in dijelovi.items():
        prethodni = 0
        for broj_grupe, (stranica, prvi, posljednji, tekst) in enumerate(grupe, 1):
            zadatak = TASK.search(tekst)
            if prvi != prethodni + 1 or (zadatak and int(zadatak[1]) != broj_grupe):
                raise ValueError(f'{rok} {vrsta}: neispravan slijed skupina ili brojeva.')
            prethodni = posljednji
            tip = oblik_skupine(plan, vrsta, broj_grupe, tekst)
            for broj in range(prvi, posljednji + 1):
                yield (vrsta, broj, broj_grupe, tip, stranica, 'Početak skupine', '', '', dokument)
    dokument, (stranica, minimum, maksimum, zadatak) = zapis_pisanja
    format_pisanja = 'esej' if plan == 'ENG-A' else 'poruka'
    yield ('W', 1, int(zadatak[1]) if zadatak else '', format_pisanja,
           stranica, 'Uputa za pisanje', minimum, maksimum, dokument)


def dohvati(arhiva, odrediste):
    rokovi, evidencija = kandidati(arhiva)
    pitanja, veze, ispiti, audio = [], [], [], []
    u_uporabi = {}
    katalog = {r['ID']: r for p in PLANOVI for r in citaj(ROOT / 'analiza' / p / 'Katalog.csv')}
    planovi = {r['Poglavlje'] for p in PLANOVI for r in citaj(ROOT / 'analiza' / p / 'Plan.csv')}
    for rok, izvori in sorted(rokovi.items()):
        plan = rok[:5]
        dijelovi, pisanje_pdf = prepoznaj(rok, arhiva, izvori)
        broj_izvora = Counter()
        for dio, broj, grupa, format_zadatka, stranica, sidro, minimum, maksimum, dokument in metadata_roka(rok, dijelovi, pisanje_pdf):
            oznaka = f'{rok}-{dio}{broj}'
            rank = 'Uputa za pisanje' if dio == 'W' else 'Skupina iz knjižice' if dio == 'R' else 'Skupina iz knjižice · snimku potvrditi'
            pitanja.append({'Čestica': oznaka, 'Rok': rok, 'Plan': plan, 'Sastavnica': SEKCIJE[dio], 'Broj': broj,
                            'Skupina': grupa, 'Oblik': format_zadatka, 'PDF stranica': stranica, 'Sidro': sidro,
                            'Najmanje riječi': minimum, 'Najviše riječi': maksimum, **dokument.polja()})
            for kratki_ishod, poglavlje in predlozi_veze(plan, dio, grupa, format_zadatka):
                ishod = f'{plan}-{kratki_ishod}'
                lekcija = f'{plan} {poglavlje}'
                if lekcija not in planovi:
                    raise ValueError(f'Nepostojeće poglavlje {lekcija}.')
                stavka = katalog[ishod]
                veze.append({'Čestica': oznaka, 'Ishod': ishod, 'Poglavlje': lekcija,
                             'Plan u katalogu': stavka['Plan'], 'Dokaz': rank, 'Katalog': stavka['Referenca']})
            broj_izvora[dio] += 1
            u_uporabi.setdefault((rok, dokument.paket), set()).add(SEKCIJE[dio])
        snimke = {d.sha: d for d in izvori if PurePosixPath(d.naziv).suffix.lower() in AUDIO}
        for dokument in sorted(snimke.values(), key=lambda d: d.naziv):
            sadrzaj(arhiva, dokument)
            audio.append({'Rok': rok, **dokument.polja(), 'Bajtova': dokument.velicina})
            u_uporabi.setdefault((rok, dokument.paket), set()).add('Audio')
        _, (_, minimum, maksimum, _) = pisanje_pdf
        ispiti.append({'Rok': rok, 'Plan': plan, 'Godina': rok[6:10], 'Rok ispita': rok[11:],
                       'Čitanje': broj_izvora['R'], 'Slušanje': broj_izvora['L'], 'Pisanje': broj_izvora['W'],
                       'Najmanje riječi': minimum, 'Najviše riječi': maksimum, 'Audio datoteke': len(snimke)})
    provjeri(ispiti, pitanja, veze)
    struktura = Counter((r['Rok'], r['Plan'], r['Sastavnica'], r['Skupina'], r['Oblik'], r['PDF stranica'])
                        for r in pitanja)
    formati = [{'Rok': rok, 'Plan': plan, 'Sastavnica': sastavnica, 'Skupina': skupina,
                'Oblik': oblik, 'PDF stranica': stranica, 'Broj čestica': n}
               for (rok, plan, sastavnica, skupina, oblik, stranica), n in struktura.items()]
    odabrani_paketi = {(r['Razinski rok'], r['Paket']) for r in evidencija}
    if not u_uporabi.keys() <= odabrani_paketi:
        raise ValueError('Nedostaje paket za odabranu sastavnicu ili snimku.')
    po_ishodu = Counter(v['Ishod'] for v in veze)
    ishodi = [{'Ishod': ishod, 'Vrsta': r['Vrsta'], 'Plan': r['Plan'], 'Veza iz knjižica': po_ishodu[ishod],
               'Katalog': r['Referenca']} for ishod, r in katalog.items()]
    for redak in evidencija:
        uloge = u_uporabi.get((redak['Razinski rok'], redak['Paket']))
        if uloge:
            redak['Odabir'] = 'Odabrano · ' + ' | '.join(sorted(uloge))
        elif redak['Odabir'] == 'Kandidat za redovni rok':
            redak['Odabir'] = 'Nema odabranih sastavnica ni snimki'
    odrediste.mkdir(parents=True, exist_ok=True)
    for ime, redovi in [('Ispiti', ispiti), ('Cestice', pitanja), ('Veze', veze), ('Ishodi', ishodi),
                       ('Formati', formati), ('Audio', audio), ('Paketi', evidencija)]:
        zapisi(odrediste / f'{ime}.csv', redovi)
    print(len(ispiti), 'rokova po razini;', len(pitanja), 'čestica;', len(veze), 'veza;', len(audio), 'audiozapisa.')


def provjeri(ispiti, pitanja, veze):
    ocekivani = {f'{plan}-{godina}-{rok}' for plan in PLANOVI for godina in range(2010, 2027)
                 for rok in (('I', 'II', 'zimski') if godina <= 2012 else ('I', 'II'))}
    if len(ispiti) != len(ocekivani) or {i['Rok'] for i in ispiti} != ocekivani:
        raise ValueError('Nedostaje rok ili se ponavlja.')
    for ispit in ispiti:
        citanje, slusanje = (40, 25) if ispit['Plan'] == 'ENG-A' else (30, 20)
        if (ispit['Čitanje'], ispit['Slušanje'], ispit['Pisanje']) != (citanje, slusanje, 1):
            raise ValueError(f"Netočan broj čestica za {ispit['Rok']}.")
    ids = {p['Čestica'] for p in pitanja}
    parovi = {(v['Čestica'], v['Ishod']) for v in veze}
    if len(ids) != len(pitanja) or len(parovi) != len(veze) or {q for q, _ in parovi} != ids:
        raise ValueError('Ponovljene ili nedostajuće čestice ili veze.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arhiva', type=Path, help='korijen lokalne arhive s indeks/ i objekti/')
    parser.add_argument('--cilj', type=Path, default=ROOT / 'rokovi-obradeni' / 'ENG')
    args = parser.parse_args()
    dohvati(args.arhiva, args.cilj)


if __name__ == '__main__':
    main()
