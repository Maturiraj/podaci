"""Provjera spremljenih rezultata bez preuzimanja PDF-ova i bez izmjene podataka."""
import csv
from collections import Counter
from pathlib import Path
import re
from hrv_lekcije import HR, OUT, rows

ROOT = HR.parents[1]


def read(path):
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def validate():
    if not __debug__:
        raise RuntimeError('Pokreni bez opcije -O')
    plans = read('analiza/Predmeti.csv')
    pilot = read('pilot/Cestice.csv')
    connected = read('pilot/Veze.csv')
    subjects = {x['Plan'] for x in plans if x['Faza'].startswith('Pilot')}
    assert subjects == set('ENG-A ENG-B MAT-A MAT-B KEM SOC BIO POV PSI INF GEO FIZ'.split())
    ids = {x['Čestica']:x['Plan'] for x in pilot}
    assert len(pilot)==len(ids)==608 and set(ids.values())==subjects
    assert len({x['SHA256'] for x in pilot})==15
    outcomes = {p:{x['ID'] for x in read('analiza/'+p+'/Katalog.csv')} for p in subjects}
    assert {ids[x['Čestica']] for x in connected}==subjects
    for x in connected:
        p = ids[x['Čestica']]
        assert x['Ishod'] in outcomes[p] and x['Poglavlje'] and x['Tražena radnja']
    print('Pilot',len(subjects),'planova,',len(pilot),'čestica,',len(connected),'veza,',len({x['Čestica'] for x in connected}),'različite čestice')
    inputs={x['ID']:x for x in rows('Pitanja') if x['Status']!='Izuzeto'}
    data=rows('Radna-matrica')
    expected={x['ID']:x for x in rows('skripta/Matrica')}
    assert len(data)==len(inputs)==5206 and {x['ID'] for x in data}==set(inputs)
    assert len(expected)==153 and sum(x['Vrsta']=='Kataloška stavka' for x in expected.values())==65
    for r in data:
        src=inputs[r['ID']]
        assert src['Ishodi']==r['Početni ishodi'] and src['Plan']==r['Početni plan']
        assert r['Osnova'] and r['PDF stranica']==src['PDF stranica']
        assert (OUT/(r['Plan pitanja']+'.md')).is_file()
        if src['Tip'] in ('Esej','Sažetak'):
            assert r['Metoda']=='Okvir vježbe' and not r['Prijedlog ishoda']
        else:
            assert r['Srodna vježba u skripta/']==expected[r['Prijedlog ishoda']]['Mjesto']
    assert len(rows('pregled/Promjene'))==sum(bool(x['Prijedlog ishoda']) and (x['Prijedlog ishoda']!=x['Početni ishodi'] or x['Plan pitanja']!=x['Početni plan']) for x in data)
    assert len(rows('pregled/Kontrola'))==175 and len(rows('pregled/Prosudba-razlika'))==21
    for x in expected.values():
        filename, anchor=x['Mjesto'].split('#')
        doc=(OUT/filename).read_text()
        assert doc.lower().count('## '+anchor+'\n')==1
    for doc in [*OUT.glob('*.md'),*ROOT.joinpath('pilot').glob('*.md'),HR/'Faze.md',HR/'usporedi.md']:
        for link in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
            if not link.startswith(('https://','#')):
                assert (doc.parent/link.split('#')[0]).is_file(), (doc,link)
    print('Hrvatski',Counter(x['Metoda'] for x in data))
    print('Provjerene su veze u skripti i pilotu.')


if __name__=='__main__':
    validate()
