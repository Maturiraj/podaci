"""Izradi pregled 35 planova iz spremljenih izvještaja."""
import csv
from pathlib import Path
from collections import defaultdict

root = Path(__file__).resolve().parents[1]
def rows(name):
    with (root/name).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)

def link(label, path):
    if not (root/path).is_file():
        raise FileNotFoundError(path)
    return f'[{label}]({path})'

def report():
    plans = list(rows('analiza/Predmeti.csv'))
    archive = {r['Plan']: r for r in rows('rokovi-obradeni/Arhiva.csv')}
    assert len(plans)==len(archive)==35 and len({p['Plan'].split('-')[0] for p in plans})==28
    prefix = 'rokovi-obradeni/'
    counts = defaultdict(set)
    mapped = defaultdict(set)
    sources = {}
    for folder,filename,field in [('ENG','Cestice','Plan'),('MAT','Zadatci','Razina'),('Izborni','Cestice','Predmet')]:
        for row in rows(prefix+folder+'/'+filename+'.csv'):
            plan = ('MAT-' if folder=='MAT' else '')+row[field]
            sources[plan]=prefix+folder+'/README.md'
            key = row.get('ID') or row['Čestica']
            assert key not in counts[plan]
            counts[plan].add(key)
            if row.get('Ishod') and row.get('Plan'):
                mapped[plan].add(key)
        if folder!='MAT':
            for row in rows(prefix+folder+'/Veze.csv'):
                key = row['Čestica']
                plan = row.get('Predmet') or key[:5]
                assert key in counts[plan]
                if row['Ishod'] and row['Poglavlje']:
                    mapped[plan].add(key)
    assert len(sources)==12
    sources['HRV']='analiza/HRV/Faze.md'
    for row in rows('analiza/HRV/Radna-matrica.csv'):
        counts['HRV'].add(row['ID'])
        if row['Prijedlog ishoda'] and row['Plan pitanja']:
            mapped['HRV'].add(row['ID'])
    reviewed = list(rows(prefix+'HRV/Provjerene-veze.csv'))
    assert len({r['ID'] for r in reviewed})==len(reviewed)
    assert all(r['ID'] in counts['HRV'] for r in reviewed)
    yield '# Maturiraj · matura 2026./2027.\n'
    yield f"Hrvatski · [arhivski ključevi](rokovi-obradeni/HRV/README.md) · [pojedinačne prosudbe za {len(reviewed)} zapisa](rokovi-obradeni/HRV/Provjerene-veze.csv). Pri neslaganju s radnom matricom prednost ima novija prosudba. Djelomične veze i upute za pisanje nisu potvrda svih kriterija."
    yield '''

[Provjera kataloga i vremenika](rokovi-obradeni/Katalozi/README.md) · [Arhiva](rokovi-obradeni/Arhiva.csv) · [Problemi s prilozima](rokovi-obradeni/Problemi.csv)

1. Paketi s barem jednim prilogom / evidentirani paketi. Predmet može imati više inačica po roku. Za GLU se ovdje ubrajaju i paketi samo s PDF-om.
2. Broj planiranih poglavlja. Poveznica vodi na plan za provjeru.
3. Izdvojeni zapisi. Ovisno o predmetu uključuju skupine, glavne brojeve i podzadatke. Provjera izvornika i ključeva traje.
4. Broj zapisa s barem jednim kandidatom za ishod i poglavlje. Uključuje programske prijedloge. Potvrde i iznimke prate se u izvještajima predmeta.
5. Opseg dosadašnje revizije skripti.
6. Dorade u repozitoriju skripti. PR je prijedlog za pregled.
7. Ispiti i simulacije.
8. Provjere i odobreno izdanje.

Crtica znači da u ovom pregledu nema potvrde izvršenja faze. Postojeće funkcije aplikacije mogu biti dostupne i prije provjere. Nijedan od ovih brojeva sam ne potvrđuje sadržajnu pokrivenost.

| Predmet i razina | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Sljedeća provjera |
|---|---|---|---|---|---|---|---|---|---|'''
    for p in plans:
        k=p['Plan']
        a=archive[k]
        packaged=a['Dohvaćeni s prilogom']+'/'+a['Evidentirani paketi']
        cells=[p['Predmet'], link(packaged,'analiza/'+k+'/Ulazi.csv'),link(p['Poglavlja'],'predmeti/'+k+'.md')]
        if k in sources:
            cells.extend([link(len(counts[k]),sources[k]),str(len(mapped[k]))])
            if k=='HRV':
                cells.extend([link('28 pogl.','analiza/HRV/revizija/README.md'),'[PR 15](https://github.com/Maturiraj/skripte/pull/15)','—','CI i lokalno','Provjeriti ljestvice pisanja i idući rok te 2019. II. A'])
            else:
                review='pilot/skripte' + ('' if k[:3] in ('MAT','ENG','SOC','KEM') else '-ostali')+'.md'
                pending={'MAT':'Provjeriti potpitanja i bodovanje','ENG':'Provjeriti slušanje i ključeve'}.get(k[:3],f'Provjeriti {len(counts[k]-mapped[k])} zapisa bez pune veze i ostale prijedloge')
                trial=k[:3] in ('MAT','ENG')
                edit='[PR 16](https://github.com/Maturiraj/skripte/pull/16)' if trial else '—'
                cells.extend([link('pilot',review),edit,'—','CI i lokalno' if trial else '—',pending])
        else:
            cells.extend(['—']*6+['Razvrstati knjižice i ključeve te izdvojiti zadatke'])
        yield '| '+' | '.join(cells)+' |'

if __name__=='__main__':
    (root/'NAPREDAK.md').write_text('\n'.join(report())+'\n',encoding='utf-8')
