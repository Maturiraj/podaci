"""Provjerava objavljive izvedenice za osam planova stranih jezika."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re

from jezici_rokovi import PLANOVI, ROOT, citaj, velicina_citanja


def provjeri(mapa):
    cestice = citaj(mapa / 'Cestice.csv')
    veze = citaj(mapa / 'Veze.csv')
    ispiti = citaj(mapa / 'Ispiti.csv')
    paketi = citaj(mapa / 'Paketi.csv')
    audio = citaj(mapa / 'Audio.csv')
    skupine = defaultdict(list)
    ispiti_po_roku = {r['Razinski rok']: r for r in ispiti}
    paketi_izvora = {(r['Razinski rok'], r['Paket']): r['URL'] for r in paketi}
    katalog = {r['ID']: r for p in PLANOVI for r in citaj(ROOT / 'analiza' / p / 'Katalog.csv')}
    mapa_id = {r['Čestica']: r for r in cestice}
    if len(ispiti_po_roku) != len(ispiti) or len(mapa_id) != len(cestice):
        raise ValueError('Ponovljen rok ili čestica.')
    if len(veze) != len(cestice) or {r['Čestica'] for r in veze} != mapa_id.keys():
        raise ValueError('Nedostajuća ili ponovljena veza.')
    for r in veze:
        stavka = katalog[r['Ishod']]
        if r['Plan'] != mapa_id[r['Čestica']]['Plan'] or not r['Ishod'].startswith(r['Plan'] + '-'):
            raise ValueError(f'Pogrešan plan: {r["Čestica"]}.')
        if r['Poglavlje'] not in stavka['Plan'].split(', ') or r['Katalog'] != stavka['Referenca'] or not r['Status']:
            raise ValueError(f'Nepodudaranje s katalogom: {r["Ishod"]}.')
    for r in [*cestice, *audio]:
        if not re.fullmatch(r'[0-9a-f]{64}', r['SHA256']) or r['NCVVO'] != paketi_izvora[(r['Razinski rok'], r['Paket'])]:
            raise ValueError(f'Oštećena referenca izvora: {r["Datoteka"]}.')
    for r in cestice:
        if int(r['PDF stranica']) < 1:
            raise ValueError(f'Neispravna stranica: {r["Čestica"]}.')
        skupine[(r['Razinski rok'], r['Sastavnica'])].append(int(r['Broj']))
    po_audio = Counter(r['Razinski rok'] for r in audio)
    for rok, r in ispiti_po_roku.items():
        for sastavnica, ocekivanje in [('Čitanje', velicina_citanja(r['Plan'])),
                                      ('Slušanje', 20 if r['Plan'].endswith('-B') else 25), ('Pisanje', 1)]:
            brojevi = skupine[(rok, sastavnica)]
            if len(brojevi) != int(r[sastavnica]) or (brojevi and sorted(brojevi) != list(range(1, ocekivanje + 1))):
                raise ValueError(f'Netočan niz brojeva: {rok} {sastavnica}.')
        if len([(r0, s) for (r0, s), b in skupine.items() if r0 == rok and not b]) != len(r['Nedostaje'].split(', ') if r['Nedostaje'] else []):
            raise ValueError(f'Netočna evidencija nedostajućih sastavnica: {rok}.')
        if int(r['Audio']) != po_audio[rok]:
            raise ValueError(f'Netočan broj audiozapisa: {rok}.')
    tal = ispiti_po_roku['TAL-B-2022-II']
    if tuple(int(tal[k]) for k in ('Čitanje','Slušanje','Pisanje')) != (30,20,1):
        raise ValueError('Nedostaje dokumentirana rekategorizacija paketa TAL B 2022. II. roka.')
    print(len(ispiti), 'razinskih rokova i', len(cestice), 'čestica imaju valjane izvedenice.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mapa', type=Path, nargs='?', default=ROOT / 'rokovi-obradeni' / 'Jezici')
    provjeri(parser.parse_args().mapa)


if __name__ == '__main__':
    main()
