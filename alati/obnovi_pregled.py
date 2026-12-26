"""Brza obnova izvedenica bez ponovnoga OCR-a i preuzimanja ispita."""
from pathlib import Path
import subprocess
import sys
import csv
from collections import Counter
import re

ROOT = Path(__file__).resolve().parents[1]
def run(name,*args):
    subprocess.run([sys.executable,'alati/'+name+'.py',*args],cwd=ROOT,check=True)

def main():
    if not __debug__:
        raise RuntimeError('Pokreni bez opcije -O')
    run('provjeri_analizu')
    run('provjeri_faze')
    run('hrv_citanje')
    run('hrv_prosudbe')
    run('hrv_izvoz','--provjeri')
    run('hrv_primjeri_pisanja','--provjeri')
    run('hrv_tekstovi')
    run('hrv_bodovi_eseja')
    run('hrv_kontekst')
    run('hrv_aktivne_veze')
    run('hrv_obrazlozenja')
    run('odluke_bodovi')
    run('kljucevi_rokova')
    run('kem_revizija')
    run('prijepisi')
    run('prosudbe')
    run('log_protuprimjeri')
    run('povezivanje_podzadatci')
    run('liu_eseji')
    run('fil_eseji')
    run('fil_sastavnice')
    run('usporedi_poglavlja')
    run('soc_revizija')
    run('eng_sazetak_slusanja')
    run('napredak')
    files = ROOT/'rokovi-obradeni'
    def read(rel):
        with (files/rel).open(encoding='utf-8-sig',newline='') as f:
            yield from csv.DictReader(f)
    # Ni jedna naknadno utvrđena dvojba ne smije ostati puna veza u pregledu.
    statuses={r['ID']:r['Status'] for r in read('Prosudbe.csv')}
    for part in [*read('Dodatni/VJE-podzadatci.csv'),*read('Dodatni/FIL-podzadatci.csv'),*read('../analiza/FIL/Otvoreni-zadatci.csv')]:
        k=part.get('Skupina') or part['Zadatak']
        if part['Status']=='Otvoreno':
            assert statuses[k]=='Otvoreno',k
        if part['Status'] in ('Djelomična veza','Povijesna iznimka'):
            assert statuses[k]!='Potvrđeno',k
    active={r['ID']:r for r in read('HRV/Aktivne-veze.csv')}
    assert len(active)==5222
    assert sum(r['Pregled']=='Izuzeto u knjižici' for r in active.values())==16
    assert sum('Prazan list' in r['Ključ ili kriterij'] for r in active.values())==160
    assert sum('Tekst postoji' in r['Ključ ili kriterij'] for r in active.values())==16
    proof=list(read('HRV/Provjerene-veze.csv'))
    assert len(proof)==len({r['ID'] for r in proof})==5206
    credit={r['ID ili kandidat'] for r in read('Odluke-bodovanje.csv') if r['Provjera']=='Provjereno u Hrvatskom'}
    assert credit=={r['ID'] for r in proof if r['Odluka']=='Odluka NCVVO-a · bod svima'}
    assert all(active[i]['Pregled'].startswith('Otvoreno') for i in active
               if 'Prazan list' in active[i]['Ključ ili kriterij'])
    for r in proof:
        item=active[r['ID']]
        assert r['Ishod']==item['Ishod'] and r['Plan']==item['Poglavlje pitanja']
        assert r['Odluka']==item['Pregled']
        if item['Tip'] in ('Esej','Sažetak') and int(r['ID'][:4])>=2016:
            assert r['Ljestvica pisanja'].startswith('https://www.ncvvo.hr/')
        else:
            assert not r['Ljestvica pisanja']
    board=(ROOT/'NAPREDAK.md').read_text()
    assert len([line for line in board.splitlines() if line.startswith('| ')])==36
    for target in re.findall(r'\]\(([^)]+)\)',board):
        if not target.startswith('https://'):
            assert (ROOT/target).is_file(),target
    assert len(list((files/'Skripte').glob('*.csv')))==35
    print(Counter(r['Odluka'] for r in proof))
if __name__=='__main__':
    main()
