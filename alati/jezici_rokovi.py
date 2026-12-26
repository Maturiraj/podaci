"""Obrada lokalne arhive za FRA, NJEM, SPA i TAL A/B bez izvoza teksta ispita."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import unicodedata

import fitz

from eng_rokovi import Dokument, citaj, sadrzaj, zapisi


ROOT = Path(__file__).resolve().parents[1]
PLANOVI = tuple(f'{jezik}-{razina}' for jezik in ('FRA', 'NJEM', 'SPA', 'TAL') for razina in ('A', 'B'))
# Pogrešno razvrstan paket u ulaznim tablicama. Naziv, naslovnica i oznaka knjižice potvrđuju TAL B.
POPRAVAK_RAZINE = {'3d646502a72bed399a02': 'TAL-B'}
NAZIVI = {'R': 'Čitanje', 'L': 'Slušanje', 'W': 'Pisanje'}
TRANSLATED = re.compile(r'(?:ITA|SRP|MAG|MAD|CES)\.zip$|(?:[-_ ])(?:ITA|SRP|MAG|MAD|CES)(?:[-_ .0-9])', re.I)
RASPON = re.compile(r'^[ \t]*(?:questions?|preguntas|domande|quesiti|aufgaben|fragen?)\s*'
                    r'(?:(?:n|no|nr)[.°º]?\s*)?(\d{1,2})\s*(?:[-–—]|à|a|bis)\s*(\d{1,2})\b', re.I | re.M)
RIJECI = re.compile(r'\b(\d{2,3})\s*(?:[-–—]|to|and|et|à|y|a|e|bis|und)\s*(\d{2,3})\s*'
                    r'(?:mots|palabras|parole|wörter|worten|words)\b', re.I)
PDF_NAZIV = re.compile(r'knji[žºz]?ic|\bIK\s*[-_]\s*[123]|\besej|citanje|slusanje|pisanje|aufgabe|comprensione|'
                       r'espressione|redacc|production|schreiben|pisani|test|prova|sastav|d-s\d+', re.I)
PRESKOCI = re.compile(r'ispunjen|to[nčc]{1,2}nim|rje[šs]enj|rije[šs]enj|klju[čcƒ]|transkrip|koncept|ocjenj|^list|\bLO[- ]|bodov|popis|audio|prilog', re.I)
# Zahtjevi 2026./2027. povezani s radnjom skupine. Za uglavnom raznovrsna pitanja dajemo širi ishod.
# Redoslijed stupaca: opće čitanje, povezivanje, dopunjavanje, slušanje, pisanje.
USMJERENJE = {
    'FRA-A': (('10-003', '11'), ('10-008', '13'), ('10-009', '14'), ('10-011', '17'), ('11-011', '18')),
    'FRA-B': (('34-003', '11'), ('34-007', '11'), ('34-008', '12'), ('35-004', '14'), ('35-001', '15')),
    'NJEM-A': (('10-001', '11'), ('11-006', '12'), ('11-007', '13'), ('11-008', '16'), ('12-018', '18')),
    'NJEM-B': (('45-001', '12'), ('46-005', '12'), ('46-006', '13'), ('47-003', '15'), ('47-001', '16')),
    'SPA-A': (('09-001', '10'), ('10-007', '11'), ('10-008', '12'), ('10-009', '15'), ('11-005', '17')),
    'SPA-B': (('31-001', '11'), ('32-005', '12'), ('32-006', '12'), ('33-001', '14'), ('32-012', '15')),
    'TAL-A': (('09-001', '11'), ('10-005', '13'), ('10-006', '14'), ('10-007', '16'), ('11-006', '18')),
    'TAL-B': (('34-001', '11'), ('35-006', '11'), ('35-007', '12'), ('36-001', '14'), ('35-012', '15')),
}


def paketi(arhiva):
    grupe = defaultdict(dict)
    evidencija = []
    for plan in PLANOVI:
        for r in citaj(ROOT / 'analiza' / plan / 'Ulazi.csv'):
            ime = PurePosixPath(r['URL']).name
            paket = r['Paket']
            plan_za_obradu = POPRAVAK_RAZINE.get(paket, plan)
            rok = f"{plan_za_obradu}-{r['Godina']}-{r['Rok']}"
            stanje = 'Kandidat za redovan rok'
            if TRANSLATED.search(ime):
                stanje = 'Prijevod ili manjinska inačica'
            elif not ime.lower().endswith('.zip'):
                stanje = 'Zaseban prilog izvan redovnih ZIP paketa'
            elif r['Dohvat'] != 'OK':
                stanje = 'Nedostupan paket'
            else:
                grupe[rok].setdefault(paket, [])
                datoteka = arhiva / 'indeks' / f'{paket}.json'
                if datoteka.exists():
                    indeks = json.loads(datoteka.read_text())
                    if indeks['url'] != r['URL']:
                        raise ValueError(f'Paket {paket} ima drugi URL u indeksu.')
                    grupe[rok][paket] = [Dokument(paket, r['URL'], n, v, sha) for n, v, sha in indeks['files']
                                         if '__MACOSX' not in n]
                else:
                    stanje = 'Lokalni indeks nedostaje'
            evidencija.append({'Razinski rok': rok, 'Plan u ulazu': plan, 'Stanje': stanje, **r})
    return grupe, evidencija


def kandidat(dokument):
    ime = dokument.datoteka
    return (ime.lower().endswith('.pdf') and PDF_NAZIV.search(ime) and not PRESKOCI.search(ime)
            and not TRANSLATED.search(ime))


def pdf_stranice(arhiva, dokument):
    with fitz.open(stream=sadrzaj(arhiva, dokument), filetype='pdf') as pdf:
        return [unicodedata.normalize('NFKC', s.get_text()) for s in pdf]


def velicina_citanja(plan):
    if plan.endswith('-B'):
        return 30
    return 40 if plan == 'NJEM-A' else 35


def grupe_iz_stranica(stranice):
    for stranica, tekst in enumerate(stranice, 1):
        for m in RASPON.finditer(tekst):
            yield int(m[1]), int(m[2]), stranica, ' '.join(tekst[m.end():].split())[:340].lower()


def format_skupine(uputa, plan, sastavnica, skupina, godina):
    if re.search(r'(?:vrai|faux).{0,85}(?:vrai|faux)|(?:richtig|falsch).{0,85}(?:richtig|falsch)|'
                 r'(?:verdadero|falso).{0,85}(?:verdadero|falso)|(?:vero|falso).{0,85}(?:vero|falso)', uputa):
        return 'vrednovanje tvrdnje'
    if re.search(r'(?:phrase|oraci[oó]n|satz|frase)\w*.{0,45}(?:retir|supprim|elimin|extrai|fehlen|entfern|tolte|mancan)|'
                 r'fehlend\w* (?:satz|antwort)|passend\w* satz', uputa):
        return 'umetanje rečenica'
    # Od 2022. u ovim se skupinama razlikuju umetnute tekstne cjeline od izbora riječi.
    # Oznaku izvodi i iz upute, ne samo iz položaja skupine u knjižici.
    if sastavnica == 'R' and godina >= 2022:
        romanski = plan.startswith(('SPA-', 'TAL-'))
        francuski = plan.startswith('FRA-')
        dopuna = re.search(r'compl[eé]t|complet|solutions propos|réponses propos', uputa)
        if romanski and skupina == 4 and dopuna:
            return 'umetanje rečenica'
        if francuski and skupina == (3 if plan.endswith('-A') else 4) and dopuna:
            return 'umetanje rečenica'
        if romanski and skupina in {5, 6} and dopuna:
            return 'dopunjavanje prema kontekstu'
        if francuski and skupina in ({4, 5} if plan.endswith('-A') else {5, 6}) and dopuna:
            return 'dopunjavanje prema kontekstu'
    if re.search(r'(?:mot|palabra|wort|parol)\w*.{0,28}(?:manquant|faltan|fehlend|mancant)|'
                 r'compl[eé]t\w*.{0,48}(?:phrase|texte|mot|texto|palabra|testo|wort|lücke)|'
                 r'(?:choisissez|elige|scegli|wähl)\w*.{0,100}(?:lacune|hueco|lücke|spazi?o)|'
                 r'für jede lücke.{0,60}(?:ergänzung|wort)', uputa):
        return 'dopunjavanje prema kontekstu'
    if re.search(r'reliez|ordonnez|associez|relaciona|relaciónal|asocia|abbina|associa|collega|ordnen sie|'
                 r'für jeden text.{0,60}überschrift', uputa):
        return 'povezivanje'
    if re.search(r'[a-d]\s*[, /]\s*[b-d].{0,15}\b(?:ou|oder|o|oppure)\b|\brespuesta correcta\b|'
                 r'\bréponse correcte\b|\brichtige antwort\b|\brisposta (?:corretta|esatta)\b', uputa):
        return 'višestruki izbor ili odabir'
    return 'pitanja u skupini'


def pisanje_iz_stranica(stranice, od_stranice):
    kandidati = []
    for stranica, tekst in enumerate(stranice, 1):
        if stranica < od_stranice:
            continue
        ravno = ' '.join(tekst.split())
        m = RIJECI.search(ravno)
        if m and int(m[1]) < int(m[2]):
            kandidati.append((stranica, int(m[1]), int(m[2])))
    # Kad se raspon ponavlja u općoj uputi i uz zadatak, potonja je stranica preciznija.
    return kandidati[-1] if kandidati else None


def prepoznaj(rok, arhiva, dokumenti):
    plan = rok.rsplit('-', 2)[0]
    dijelovi = defaultdict(list)
    neprepoznato = []
    videni = set()
    for d in dokumenti:
        if not kandidat(d) or d.sha in videni:
            continue
        videni.add(d.sha)
        stranice = pdf_stranice(arhiva, d)
        grupe = list(grupe_iz_stranica(stranice))
        vrste = set()
        if grupe:
            prvi, _, _, _ = grupe[0]
            _, kraj, zadnja_str, _ = grupe[-1]
            neprekidan = prvi == 1 and all(a[1] + 1 == b[0] for a, b in zip(grupe, grupe[1:]))
            if neprekidan and len(grupe) >= 4:
                if kraj == velicina_citanja(plan):
                    vrste.add('R')
                    dijelovi['R'].append((d, grupe))
                elif kraj == (20 if plan.endswith('-B') else 25):
                    vrste.add('L')
                    dijelovi['L'].append((d, grupe))
            if not vrste:
                neprepoznato.append((d, f'Neprepoznat ili prekinut raspon: {prvi}–{kraj}.'))
        if 'L' not in vrste and (not grupe or 'R' in vrste):
            od_stranice = zadnja_str + 1 if grupe else 1
            uputa = pisanje_iz_stranica(stranice, od_stranice)
            if uputa:
                dijelovi['W'].append((d, uputa))
            elif not vrste:
                neprepoznato.append((d, 'PDF kandidat bez prepoznatih raspona pitanja ili upute pisanja.'))
    izbor = {}
    for vrsta, opcije in dijelovi.items():
        if len(opcije) > 1 and vrsta == 'W':
            posebni = [x for x in opcije if re.search(r'esej|schreiben|expression|redacc|produzione', x[0].datoteka, re.I)]
            if len(posebni) == 1:
                opcije = posebni
        if len(opcije) != 1:
            neprepoznato.extend((d, f'Više kandidata za {NAZIVI[vrsta]}; traži ručni odabir.') for d, _ in opcije)
        else:
            izbor[vrsta] = opcije[0]
    return izbor, neprepoznato


def veze_za(plan, sastavnica, oblik):
    if sastavnica == 'L':
        pozicija, preciznost = 3, 'Skupina iz knjižice · snimku potvrditi'
    elif sastavnica == 'W':
        pozicija, preciznost = 4, 'Uputa pisanja · kriterij sadržaja'
    elif oblik == 'umetanje rečenica':
        pozicija, preciznost = 1, 'Uputa skupine · jezična i značenjska kohezija'
    elif oblik == 'dopunjavanje prema kontekstu':
        pozicija, preciznost = 2, 'Uputa skupine · dopunjavanje'
    else:
        pozicija, preciznost = 0, 'Skupina iz knjižice · pojedinačni uži ishod za pregled'
    ishod, poglavlje = USMJERENJE[plan][pozicija]
    return f'{plan}-{ishod}', f'{plan.replace("-", "")}-{poglavlje}', preciznost


def metapodaci(izbor, plan, godina):
    for dio in ('R', 'L'):
        if dio not in izbor:
            continue
        d, grupe = izbor[dio]
        for i, (pocetak, kraj, stranica, uputa) in enumerate(grupe, 1):
            oblik = format_skupine(uputa, plan, dio, i, godina)
            for broj in range(pocetak, kraj + 1):
                yield dio, broj, i, stranica, oblik, '', '', d
    if 'W' in izbor:
        d, (stranica, minimum, maksimum) = izbor['W']
        yield 'W', 1, '', stranica, 'pisani zadatak', minimum, maksimum, d


def obradi(arhiva, odrediste):
    rokovi, evidencija = paketi(arhiva)
    cestice, veze, ispiti, problemi, audio = [], [], [], [], []
    u_uporabi = defaultdict(set)
    katalozi = {p: {r['ID']: r for r in citaj(ROOT / 'analiza' / p / 'Katalog.csv')} for p in PLANOVI}
    planovi = {p: {r['Poglavlje'] for r in citaj(ROOT / 'analiza' / p / 'Plan.csv')} for p in PLANOVI}
    for rok, izvori in sorted(rokovi.items()):
        plan, godina, termin = rok.rsplit('-', 2)
        dokumenti = [d for prilozi in izvori.values() for d in prilozi]
        izbor, otvoreni = prepoznaj(rok, arhiva, dokumenti)
        broj = Counter()
        for dio, n, grupa, stranica, oblik, min_rijeci, max_rijeci, d in metapodaci(izbor, plan, int(godina)):
            identifikator = f'{rok}-{dio}{n}'
            cestice.append({'Čestica': identifikator, 'Plan': plan, 'Razinski rok': rok, 'Godina': godina, 'Rok': termin,
                            'Sastavnica': NAZIVI[dio], 'Broj': n, 'Skupina': grupa, 'Oblik': oblik,
                            'PDF stranica': stranica, 'Sidro': 'Uputa pisanja' if dio == 'W' else 'Početak skupine',
                            'Najmanje riječi': min_rijeci, 'Najviše riječi': max_rijeci, **d.polja()})
            ishod, poglavlje, status = veze_za(plan, dio, oblik)
            stavka = katalozi[plan][ishod]
            if poglavlje not in planovi[plan] or poglavlje not in stavka['Plan'].split(', '):
                raise ValueError(f'Nepodudaranje kataloga i plana: {ishod} {poglavlje}.')
            veze.append({'Čestica': identifikator, 'Plan': plan, 'Ishod': ishod, 'Poglavlje': poglavlje,
                         'Status': status, 'Katalog': stavka['Referenca']})
            broj[dio] += 1
            u_uporabi[(rok, d.paket)].add(NAZIVI[dio])
        snimke = {d.sha: d for d in dokumenti if PurePosixPath(d.naziv).suffix.lower() in {'.mp3', '.wma', '.wav', '.m4a'}}
        for d in sorted(snimke.values(), key=lambda d: d.naziv):
            sadrzaj(arhiva, d)
            audio.append({'Plan': plan, 'Razinski rok': rok, **d.polja(), 'Bajtova': d.velicina})
            u_uporabi[(rok, d.paket)].add('Audio')
        nedostaje = ', '.join(NAZIVI[k] for k in NAZIVI if k not in izbor)
        if nedostaje:
            problemi.append({'Razinski rok': rok, 'Nalaz': 'Nedostaje pouzdan odabir: ' + nedostaje,
                             'Paket': '', 'Datoteka': '', 'SHA256': '', 'NCVVO': ''})
        for d, problem in otvoreni:
            problemi.append({'Razinski rok': rok, 'Nalaz': problem, **d.polja()})
        minimum, maksimum = izbor['W'][1][1:] if 'W' in izbor else ('', '')
        ispiti.append({'Plan': plan, 'Razinski rok': rok, 'Godina': godina, 'Rok': termin,
                       'Čitanje': broj['R'], 'Slušanje': broj['L'], 'Pisanje': broj['W'],
                       'Najmanje riječi': minimum, 'Najviše riječi': maksimum, 'Audio': len(snimke),
                       'Nedostaje': nedostaje})
    for redak in evidencija:
        uloge = u_uporabi.get((redak['Razinski rok'], redak['Paket']))
        if uloge:
            redak['Stanje'] = 'Odabrano · ' + ' | '.join(sorted(uloge))
    odabrani_rokovi = {r['Razinski rok'] for r in ispiti}
    neobradeni = defaultdict(list)
    for r in evidencija:
        if r['Razinski rok'] not in odabrani_rokovi:
            neobradeni[r['Razinski rok']].append(r)
    izvan_obrade = [{'Razinski rok': rok, 'Evidentirani izvori': ' | '.join(sorted({r['URL'] for r in izvori})),
                     'Stanje ulaza': ' | '.join(sorted({r['Stanje'] for r in izvori}))}
                    for rok, izvori in sorted(neobradeni.items())]
    id_cestica = {r['Čestica'] for r in cestice}
    if len(id_cestica) != len(cestice) or not id_cestica == {r['Čestica'] for r in veze} or len(veze) != len(cestice):
        raise ValueError('Ponovljene ili nedostajuće oznake čestica i veza.')
    if {r['Plan'] for r in cestice} != set(PLANOVI):
        raise ValueError('Nedostaje plan jezika.')
    odrediste.mkdir(parents=True, exist_ok=True)
    for n, r in [('Cestice', cestice), ('Veze', veze), ('Ispiti', ispiti), ('Paketi', evidencija),
                 ('Audio', audio), ('Za-pregled', problemi), ('Bez-knjizice', izvan_obrade)]:
        if r:
            zapisi(odrediste / f'{n}.csv', r)
    print(len(ispiti), 'razinskih rokova;', len(cestice), 'čestica;', len(veze), 'veza;', len(audio), 'snimki.')
    print('Nepotpuni rokovi:', [r['Razinski rok'] for r in ispiti if r['Nedostaje']])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arhiva', type=Path, help='korijen lokalne arhive s indeks/ i objekti/')
    parser.add_argument('--cilj', type=Path, default=ROOT / 'rokovi-obradeni' / 'Jezici')
    args = parser.parse_args()
    obradi(args.arhiva, args.cilj)


if __name__ == '__main__':
    main()
