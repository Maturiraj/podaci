"""Izradi pregled 35 planova iz spremljenih izvještaja."""
import csv
from pathlib import Path
from collections import Counter, defaultdict

root = Path(__file__).resolve().parents[1]
def rows(name):
    with (root/name).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)

def plan_of(ident):
    """NJEM-A-2018-I-R1 → NJEM-A, KEM-2018-I-K1-P1 → KEM."""
    subject,level=ident.split('-')[:2]
    return subject+'-'+level if level in ('A','B') else subject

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
    groups = [('ENG','Cestice','Plan'),('MAT','Zadatci','Razina'),('Izborni','Cestice','Predmet'),
              ('Dodatni','Cestice','Predmet'),('Jezici','Cestice','Plan'),('Ostali','Cestice','Plan')]
    pilots={r['Plan'] for r in rows('pilot/Cestice.csv')}
    for folder,filename,field in groups:
        if not (root/prefix/folder/'README.md').exists():
            continue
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
                plan = row.get('Predmet') or row.get('Plan') or key[:5]
                assert key in counts[plan]
                if row['Ishod'] and row['Poglavlje']:
                    mapped[plan].add(key)
    assert pilots <= sources.keys() and sources.keys() <= archive.keys()
    sources['HRV']='analiza/HRV/Faze.md'
    for row in rows(prefix+'HRV/Aktivne-veze.csv'):
        if row['Pregled']=='Izuzeto u knjižici':
            continue
        counts['HRV'].add(row['ID'])
        if row['Ishod'] and row['Poglavlje pitanja']:
            mapped['HRV'].add(row['ID'])
    reviewed = list(rows(prefix+'HRV/Provjerene-veze.csv'))
    assert len({r['ID'] for r in reviewed})==len(reviewed)
    assert all(r['ID'] in counts['HRV'] for r in reviewed)
    assert len(sources)==35
    yield '# Maturiraj · matura 2026./2027.\n'
    yield f"U {len(sources)} planova izdvojeno je {sum(map(len,counts.values())):,} zapisa. Uključeni su podzadatci i oznake skupina. Broj nije zbroj samostalnih ispitnih pitanja.\n".replace(',', '.')
    yield '[Revizija registra skripti po zahtjevu](rokovi-obradeni/Skripte/README.md) · [Ljestvice pisanja od 2016.](rokovi-obradeni/HRV/Ljestvice.csv)\n'
    missing=list(rows(prefix+'Zahtjevi-bez-veze.csv'))
    yield f"[Zahtjevi bez kandidata za vezu](rokovi-obradeni/Zahtjevi-bez-veze.csv) obuhvaćaju {sum(r['Vrsta']=='Kataloška stavka' for r in missing)} kataloških stavki te dodatne popise i priloge. To znači da u izvatku nema povezanoga starog pitanja. Za nova djela i druge zahtjeve bez primjera treba napisati vlastite vježbe. [Razlike u poglavljima](rokovi-obradeni/Razlike-poglavlja.csv) mogu značiti da pitanje pripada posebnoj lekciji dok plan upućuje na širi pregled.\n"
    yield "[Odluke o bodovanju](rokovi-obradeni/Odluke-bodovanje.csv) · [podzadatci povezivanja](rokovi-obradeni/Povezivanje.csv) · [ograničenja i primjeri](rokovi-obradeni/Iznimke.md) · [knjižice polaznih tekstova Hrvatskoga](rokovi-obradeni/HRV/Polazni-tekstovi.csv)\n"
    trial=list(rows('provjera/Probni-2022.csv'))
    assert {r['ID'] for r in trial} == {r['ID'] for r in rows('podaci/Paketi.csv') if r['Vrsta ili signal']=='Probni'}
    yield f"[Probni ispiti 2021./2022.](provjera/Probni-2022.csv) · na službenoj objavi potvrđene su poveznice za sve evidentirane pakete. Pri provjeri početka ZIP-a zabilježen je HTTP 503 za {sum(r['GET prvih 32 bajta']=='503' for r in trial)} od {len(trial)} paketa. Ti se paketi prate odvojeno od redovitih rokova.\n"
    audio=list(rows(prefix+'Snimke.csv'))
    yield f"[Snimke stranih jezika](rokovi-obradeni/Snimke.csv) · dekodirano {sum(r['Provjera']=='Dekodirano' for r in audio)} od {len(audio)}. Sadržaj snimke treba upariti s pitanjima. [Kandidati za ključeve](rokovi-obradeni/Kandidati-kljuceva.csv) temelje se na nazivu i paketu.\n"
    schedule=list(rows(prefix+'Raspored-snimki.csv'))
    assert {r['Snimka SHA256'] for r in schedule}=={r['SHA256'] for r in audio}
    assert len(schedule)==len(audio)
    affected={r['Ispit'] for r in schedule if r['Nedostaju dijelovi']}
    excluded=[r for r in schedule if r['Status'].startswith('Isključiti')]
    times=list(rows('analiza/ENG/slusanje/Vremena.csv'))
    repeats=list(rows('analiza/ENG/slusanje/Ponavljanja.csv'))
    assert len({r['ID'] for r in times}) == len(times) == len(repeats)
    for t, r in zip(times,repeats):
        assert (t['ID'],t['Prvi prolaz s'],t['Ponavljanje s']) == (r['ID'],r['Prvi prolaz s'],r['Prijedlog ponavljanja s']), t['ID']
        assert t['Status'] in {'Dvojba','Za preslušavanje'}
    matched=sum(r['Signal']=='Podudaranje' for r in repeats)
    doubts=sum(t['Status']=='Dvojba' for t in times)
    years=', '.join(sorted({r['ID'].split('-')[2]+'.' for r in times}))
    yield f"[Raspored snimki](rokovi-obradeni/Raspored-snimki.csv) · [prijepisi](rokovi-obradeni/Prijepisi.csv) · [{len(times)} čestica za preslušavanje ENG ({years})](analiza/ENG/slusanje/README.md) · [ENG po rokovima](analiza/ENG/slusanje/Po-rokovima.csv) · [napomene za slušanje](rokovi-obradeni/Slusanje.md). Prema [usporedbi zvuka](analiza/ENG/slusanje/Ponavljanja.csv) podudara se {matched} od {len(times)} parova. Sadržajnih dvojbi ima {doubts}. Podudaranje samo po sebi ne potvrđuje ishod. Broj nepotpunih nizova je {len(affected)}, a broj izdvojenih datoteka drugog predmeta {len(excluded)}.\n"
    status=defaultdict(Counter)
    reviewed_ids=defaultdict(set)
    checked=defaultdict(int)
    no_scale={r['ID'] for r in rows('analiza/FIL/Eseji.csv') if r['Dokaz o bodovanju']!='Razrađeni kriteriji teme'}
    for row in rows(prefix+'Prosudbe.csv'):
        plan=plan_of(row['ID'])
        assert row['ID'] in counts[plan]
        assert row['ID'] not in reviewed_ids[plan]
        reviewed_ids[plan].add(row['ID'])
        status[plan]['Pisanje bez ljestvice' if row['ID'] in no_scale else row['Status']]+=1
        checked[plan]+=1
        mapped[plan].discard(row['ID'])
        if row['Status'] not in ('Otvoreno','Skupina','Izuzeto u knjižici','Povijesna iznimka') and row['Ishod'] and row['Poglavlje']:
            mapped[plan].add(row['ID'])
    yield "[Ograničenja prema podzadatcima](rokovi-obradeni/Ogranicenja-skupina.csv) čuvaju polaznu i zbirnu procjenu. Kad je pojedini odgovor otvoren, i cijeli zadatak ostaje otvoren. Djelomične i povijesne veze ne ulaze u pune potvrde.\n"
    yield f"[Pregled po sastavnicama](rokovi-obradeni/Status-sastavnica.csv) · [pojedinačne prosudbe](rokovi-obradeni/Prosudbe.csv). Pregledano je {sum(checked.values())} zapisa. Uključene su otvorene dvojbe, upute za pisanje i zajednički uvodi u podzadatke. Za [slušanje prema službenim prijepisima](analiza/ENG/pregled/Slusanje.md) posebno se vodi provjera zvuka.\n"
    yield "[Lokalna provjera i objava app #54](provjera/Skripte-2027.md) · Hrvatski, Matematika, Engleski i Kemija.\n"
    yield "[Revizija Sociologije](analiza/SOC/Revizija.md) · početna provjera S01. [Usporedba svih 12 poglavlja kandidata](analiza/SOC/Provjera-PR27.md) · [19 prijava za simulatore](analiza/Uvoz/Prijave-ispiti.md).\n"
    exams=list(rows(prefix+'HRV/Pregled-rokova.csv'))
    pending=sum(int(e['Bez prosudbe']) for e in exams)
    assert len(reviewed)+pending==len(counts['HRV'])
    totals={k:sum(int(r[k]) for r in exams) for k in exams[0] if k!='Ispit'}
    yield f"Hrvatski · {totals['Puna veza']} punih i {totals['Djelomična veza']} djelomičnih veza s testnim zadatcima. Za {totals['Otvoren ključ']} nema potvrđenoga ključa, {totals['Bod svima']} ima službeni bod svima, a {totals['Crtice']} ima crtice u ključu. Od {totals['Pisanje s ljestvicom']+totals['Pisanje bez ljestvice']} uputa za pisanje njih {totals['Pisanje bez ljestvice']} još nema potvrđenu cjelovitu ljestvicu.\n"
    yield f"Hrvatski · [pregled svih {len(exams)} ispitnih inačica](rokovi-obradeni/HRV/Pregled-rokova.csv) · [provjera vježbi u PR-u 15](analiza/HRV/revizija/PR15.md) · [dokazi prema zahtjevu](rokovi-obradeni/HRV/Ishodi-aplikacija.csv). Preostalo je {pending} aktivnih zapisa bez pojedinačne prosudbe. Broj uputa za pisanje odnosi se na povezanost s ishodom, bez ocjene učeničkoga teksta.\n"
    yield f"Hrvatski · [aktivne veze](rokovi-obradeni/HRV/Aktivne-veze.csv) · [ponovna provjera 2010.](analiza/HRV/pregled/Provjera-2010.md) · [arhivski ključevi](rokovi-obradeni/HRV/README.md) · [pojedinačne prosudbe za {len(reviewed)} zapisa](rokovi-obradeni/HRV/Provjerene-veze.csv). Pri neslaganju s radnom matricom prednost ima novija prosudba. Djelomične veze i upute za pisanje nisu potvrda svih kriterija."
    yield '''

[Provjera kataloga i vremenika](rokovi-obradeni/Katalozi/README.md) · [Arhiva](rokovi-obradeni/Arhiva.csv) · [Problemi s prilozima](rokovi-obradeni/Problemi.csv)

1. Paketi s barem jednim prilogom / evidentirani paketi. Predmet može imati više inačica po roku. Za GLU se ovdje ubrajaju i paketi samo s PDF-om.
2. Broj planiranih poglavlja. Poveznica vodi na plan za provjeru.
3. Izdvojeni zapisi. Ovisno o predmetu uključuju skupine, glavne brojeve i podzadatke. Provjera izvornika i ključeva traje.
4. Veze s ishodom i poglavljem odvojene su prema vrsti dokaza. P su pune veze testnih zadataka, D djelomične, A još nepregledani programski prijedlozi. Brojevi ne uključuju upute za pisanje, skupine, iznimke i otvorene prosudbe. [Raspodjela za svih 35 planova](rokovi-obradeni/Dokazi-veza.csv) prikazuje i te zasebne skupine.
5. Opseg dosadašnje revizije skripti.
6. Dorade u repozitoriju skripti. PR je prijedlog za pregled.
7. Ispiti i simulacije.
8. Provjere i odobreno izdanje.

Crtica znači da u ovom pregledu nema potvrde izvršenja faze. Postojeće funkcije aplikacije mogu biti dostupne i prije provjere. Nijedan od ovih brojeva sam ne potvrđuje sadržajnu pokrivenost.

| Predmet i razina | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Sljedeća provjera |
|---|---|---|---|---|---|---|---|---|---|'''
    status['HRV'].update({dest:totals[src] for src,dest in [
        ('Puna veza','Potvrđeno'),('Djelomična veza','Djelomična veza'),
        ('Otvoren ključ','Otvoreno'),('Bod svima','Bod svima'),
        ('Crtice','Crtice'),('Pisanje s ljestvicom','Pisanje'),('Pisanje bez ljestvice','Pisanje bez ljestvice')]})
    reviewed_ids['HRV']={r['ID'] for r in reviewed}
    fields=['Potvrđeno','Djelomična veza','Otvoreno','Skupina','Povijesna iznimka','Izuzeto u knjižici','Bod svima','Crtice','Pisanje','Pisanje bez ljestvice']
    evidence=[]
    for p in plans:
        k=p['Plan']
        by_status=status[k]
        automatic=len(mapped[k]-reviewed_ids[k])
        without=len(counts[k]-mapped[k]-reviewed_ids[k])
        values=[by_status[f] for f in fields]
        assert sum(values)+automatic+without==len(counts[k]),k
        evidence.append([k,len(counts[k]),*values,automatic,without])
        a=archive[k]
        packaged=a['Dohvaćeni s prilogom']+'/'+a['Evidentirani paketi']
        cells=[p['Predmet'], link(packaged,'analiza/'+k+'/Ulazi.csv'),link(p['Poglavlja'],'predmeti/'+k+'.md')]
        retry='analiza/'+k+'/Ponovni-dohvat.csv'
        if (root/retry).is_file():
            observed=list(rows(retry))
            assert len(observed)==len({r['Paket'] for r in observed})==int(a['Evidentirani paketi']),k
            same=sum(r['Status']=='Isti otisak' for r in observed)
            cells[1]+=' · '+link(f'{same} istih otisaka',retry)
        inventory=prefix+'Skripte/'+k+'.csv'
        availability=next(rows(inventory))['Dostupnost']
        if k in sources:
            cells.extend([link(len(counts[k]),sources[k]),f"P {by_status['Potvrđeno']} · D {by_status['Djelomična veza']} · A {automatic}"])
            if by_status['Otvoreno']:
                cells[4]+=f" · otvoreno {by_status['Otvoreno']}"
            if checked[k]:
                audit_link=link(str(checked[k])+' pregledano',prefix+'Status-sastavnica.csv')
                cells[3]+=' · '+audit_link
            if k=='HRV':
                cells.extend([link('65 primjera','analiza/HRV/revizija/Provjera-PR15.csv')+' · '+link('88 dopuna','analiza/HRV/revizija/Kurikulum.csv'),'[PR 15](https://github.com/Maturiraj/skripte/pull/15) · [eseji PR 17](analiza/HRV/pisanje/README.md) · [PR 22](https://github.com/Maturiraj/skripte/pull/22) · [poveznice #32](https://github.com/Maturiraj/skripte/pull/32) · [primjena #33](https://github.com/Maturiraj/skripte/pull/33) · [10 primjera #36](https://github.com/Maturiraj/skripte/pull/36) · [H16 #37](https://github.com/Maturiraj/skripte/pull/37) · [H12–H15 #38](https://github.com/Maturiraj/skripte/pull/38) · [53 upute #39](https://github.com/Maturiraj/skripte/pull/39) · [H31 #40](https://github.com/Maturiraj/skripte/pull/40) · [Matoš #41](https://github.com/Maturiraj/skripte/pull/41) · [procjena eseja #42](https://github.com/Maturiraj/skripte/pull/42) · [42 vježbe #43](https://github.com/Maturiraj/skripte/pull/43) · [H18 #44](https://github.com/Maturiraj/skripte/pull/44) · [narječja #45](https://github.com/Maturiraj/skripte/pull/45) · [zarez #46](https://github.com/Maturiraj/skripte/pull/46) · [spomenici #47](https://github.com/Maturiraj/skripte/pull/47) · [redoslijed odgovora #48](https://github.com/Maturiraj/skripte/pull/48) · [esej #49](https://github.com/Maturiraj/skripte/pull/49) · [sažetak #50](https://github.com/Maturiraj/skripte/pull/50) · [pravopis #51](https://github.com/Maturiraj/skripte/pull/51) · [interpunkcija #52](https://github.com/Maturiraj/skripte/pull/52) · [odabir #53](https://github.com/Maturiraj/skripte/pull/53) · [H01–05 #54](https://github.com/Maturiraj/skripte/pull/54)','—',link('Matrica i izdanja','analiza/HRV/revizija/Izdanja.md'),'Pronaći nedostajuće ključeve i opisivače te razriješiti djelomične veze'])
            elif k not in pilots:
                tasks = {'GLU':'Provjeriti knjižice za 2023. i 2024. te prava na zvuk',
                         'LIU':'Usporediti ponovljene oznake sa slikovnim prilozima',
                         'FIL':'Potražiti opisivače bodovanja i provjeriti dvojbene odgovore prema primarnim tekstovima',
                         'ETI':'Odvojiti esej i kriterije procjene',
                         'LOG':'Provjeriti formule i tablice',
                         'PIG':'Označiti promjene propisa i izbornih sustava',
                         'VJE':'Provjeriti izvore citata i ponuđene odgovore',
                         'LAT':'Provjeriti inačicu teksta i prijevod',
                         'GRK':'Provjeriti grčko pismo i prijevod'}
                default='Povezati slušanje i ključeve' if '/Jezici/' in sources[k] else 'Usporediti povijesne razine i pisanje'
                if k=='LOG':
                    cells[3]+=' · '+link('16 izuzetih oznaka','analiza/LOG/Izuzeta-polja.csv')
                    cells[4]+=' · '+link('6 provjera','analiza/LOG/Protuprimjeri.csv')
                    cells.extend([link('5 nacrta vježbi','analiza/LOG/Provjera-zakljucaka.md'),link(availability,inventory),'—','—','Provjeriti formule i tablice. Izraditi lekcije prema planu.'])
                if k in ('VJE','FIL','LIU'):
                    subs=f'rokovi-obradeni/Dodatni/{k}-podzadatci.csv'
                    parts=list(rows(subs))
                    covered=sum(r['Status']!='Za pregled' for r in parts)
                    groups=len({r['Skupina'] for r in parts})
                    cells[3]+=' · '+link(f'{covered}/{len(parts)} podzadataka povezivanja (broj skupina {groups})',subs)
                if k=='LIU':
                    cells[4]+=' · '+link('nesklad 57/63','analiza/LIU/Provjera-kataloga.md')+' · '+link('200 uputa iz 10 eseja, prijedlozi','analiza/LIU/Eseji.csv')
                if k=='FIL':
                    cells[4]+=' · '+link(f'{len(no_scale)} eseja bez pune ljestvice','analiza/FIL/Eseji.csv')
                    ref='analiza/FIL/Otvoreni-zadatci.csv'
                    responses=list(rows(ref))
                    reviewed_count=sum(r['Status']!='Za pregled' for r in responses)
                    cells[3]+=' · '+link(f'{reviewed_count}/{len(responses)} polja ili zajednička odgovora',ref)
                if k=='NJEM-B':
                    default='Potražiti dijelove 1–4 za 2014-II'
                elif k=='SPA-A':
                    default='Izostaviti englesku snimku iz 2025-II i provjeriti redoslijed'
                action='Dodati predmet u registar' if availability.startswith('Nema') else 'Izraditi lekcije prema planu'
                if k!='LOG':
                    cells.extend([link(availability,inventory),'—','—','—',tasks.get(k.split('-')[0],default)+'. '+action+'.'])
            else:
                review='pilot/skripte' + ('' if k[:3] in ('MAT','ENG','SOC','KEM') else '-ostali')+'.md'
                pending={'MAT':'Provjeriti potpitanja i bodovanje','ENG':'Provjeriti slušanje i ključeve'}.get(k[:3],f"Otvoreno {by_status['Otvoreno']}, djelomično {by_status['Djelomična veza']}, bez pregleda {automatic+without}")
                trial=k[:3] in ('MAT','ENG')
                edit='[PR 16](https://github.com/Maturiraj/skripte/pull/16)' if trial else '—'
                audit=link('pilot',review)
                if k.startswith('MAT-'):
                    edit+=' · '+link('napredak PR 35','analiza/MAT/Napredak-kviza.md')
                    audit+=' · '+link('izvori i uvodi','analiza/MAT/Podrijetlo.md')
                if k=='KEM':
                    audit=link('22 povezane od 123','analiza/KEM/Revizija.csv')
                    edit='[PR 18](https://github.com/Maturiraj/skripte/pull/18)'
                    pending='Dopuniti 5 poglavlja, izraditi preostale cjeline te nastaviti pregled rokova.'
                if k=='SOC':
                    audit=link('60 prijedloga','analiza/SOC/Poglavlja-PR27.csv')
                    edit='[PR 27](https://github.com/Maturiraj/skripte/pull/27)'
                    pending=link('13 dvojbi i 90 iznimaka','analiza/SOC/pregled/README.md')+'. Provjeriti 29 cjelina plana prema 12 poglavlja i vježbama.'
                skripte_pr={'PSI':(11,'Psihologija-ugradnja'),'GEO':(10,'Geografija-ugradnja'),'FIZ':(30,'Fizika-uvoz'),'POV':(7,'Povijest-ugradnja')}
                if k in skripte_pr:
                    broj,dokument=skripte_pr[k]
                    edit=f'[PR {broj}](https://github.com/Maturiraj/skripte/pull/{broj})'
                    audit+=' · '+link('dopune','analiza/Uvoz/'+dokument+'.md')
                if k=='PSI':
                    audit=link('54 zahtjeva · 85 veza s vježbama','analiza/PSI/Lekcije-PR11.csv')+' · '+link('provjera','analiza/Uvoz/Psihologija-ugradnja.md')
                    pending='Dopuniti usporedbu modela i pristupa (B17, B19), primjenu istraživanja (C15) i nastaviti stručni pregled.'
                if availability=='Samo najava':
                    audit+=' · '+link('najava',inventory)
                cells.extend([audit,edit,'—',link('CI i preglednik','analiza/SOC/Provjera-PR27.md') if k=='SOC' else link('6 poglavlja lokalno','analiza/Uvoz/Psihologija-ugradnja.md') if k=='PSI' else 'CI i lokalno' if trial else (link('lokalno','analiza/KEM/Revizija.md') if k=='KEM' else '—'),pending])
        else:
            cells.extend(['—']*6+['Razvrstati knjižice i ključeve te izdvojiti zadatke'])
        yield '| '+' | '.join(cells)+' |'

    with (root/prefix/'Dokazi-veza.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Plan','Zapisa',*fields,'Samo programski prijedlog','Bez prijedloga i pregleda'])
        writer.writerows(evidence)

MARK={'Spojen':'✓','Otvoren':'otvoren','Nerazriješen':'?'}

def pulls(subject,repo,data):
    found=[r for r in data if r['Repozitorij']==repo and subject in r['Predmeti'].split('|')]
    if not found:
        return '—'
    merged=[r for r in found if r['Stanje']=='Spojen']
    rest=[r for r in found if r['Stanje']!='Spojen']
    parts=[]
    if len(merged)>3:
        parts.append(link(f'{len(merged)} spojenih','rokovi-obradeni/PR-ovi.csv'))
    else:
        parts+=[f"[#{r['PR']}]({r['Poveznica']}) ✓" for r in merged]
    parts+=[f"[#{r['PR']}]({r['Poveznica']}) {MARK[r['Stanje']]}" for r in rest]
    return ' · '.join(parts)

def short():
    """Jedan redak po planu za čitanje na mobitelu; brojevi dolaze iz Dokazi-veza.csv."""
    archive={r['Plan']:r for r in rows('rokovi-obradeni/Arhiva.csv')}
    data=list(rows('rokovi-obradeni/PR-ovi.csv'))
    evidence={r['Plan']:r for r in rows('rokovi-obradeni/Dokazi-veza.csv')}
    names={p['Plan']:p for p in rows('analiza/Predmeti.csv')}
    number=lambda r,*k:sum(int(r[x]) for x in k)
    todo=lambda r:number(r,'Samo programski prijedlog','Bez prijedloga i pregleda')
    ready=[k for k,r in evidence.items() if not todo(r)]
    total=sum(int(r['Zapisa']) for r in evidence.values())
    left=sum(todo(r) for r in evidence.values())
    yield '# Maturiraj · napredak za maturu 2027.\n'
    yield f'**Faze 1–4:** pojedinačno je pregledano {total-left:,} od {total:,} zapisa. Bez preostalih zapisa je {len(ready)} od {len(evidence)} planova.\n'.replace(',','.')
    yield 'Pregled su izradili modeli prema službenoj knjižici, ključu i katalogu. Nije zamjena za potvrdu predmetnoga stručnjaka.\n'
    yield '| Plan | 1–3 Izvori i zadatci | 4 Veze s ishodom | Iznimke | 5–6 Skripte | 7 Ispiti | 8 Aplikacija | Dalje |'
    yield '|---|---|---|---|---|---|---|---|'
    for k,r in evidence.items():
        subject=k.split('-')[0]
        a=archive[k]
        notes=f'analiza/{subject}/pregled/README.md'
        if not (root/notes).is_file():
            notes='rokovi-obradeni/Status-sastavnica.csv'
        pending=todo(r)
        done=int(r['Zapisa'])-pending
        sources=link(a['Dohvaćeni s prilogom']+'/'+a['Evidentirani paketi']+' paketa','analiza/'+k+'/Ulazi.csv')
        sources+=' · '+link(f"{done}/{r['Zapisa']}"+('' if pending else ' ✓'),notes)
        links=f"{r['Potvrđeno']} punih · {r['Djelomična veza']} djelom."
        exceptions=number(r,'Otvoreno','Crtice')
        script,exam,app=(pulls(subject,x,data) for x in ('skripte','ispiti','app'))
        if pending:
            step=f'Pregledati još {pending} zapisa'
        elif script=='—':
            step='Izraditi skriptu prema [planu]('+f'predmeti/{k}.md)'
        elif 'otvoren' in script:
            step='Pregledati otvoreni PR skripte'
        elif app=='—':
            step='Uvrstiti skriptu u izdanje aplikacije'
        else:
            step='Provjeriti izdanje u pregledniku'
        yield '| '+' | '.join([f"[{names[k]['Predmet']}](predmeti/{k}.md)",sources,links,link(exceptions,'rokovi-obradeni/Otvorene-stavke.csv') if exceptions else '0',script,exam,app,step])+' |'
    yield '''
**Kako čitati.** Paketi: dohvaćeni / evidentirani na ncvvo.hr (razlika su uglavnom nedostupni pragovi). Pune veze: ključ, ishod i poglavlje se slažu. Djelomične: današnji ishod pokriva samo dio zadatka. Iznimke: sporan ili neobjavljen ključ, svaka s razlogom, ne bodovati automatski. PR: ✓ spojen, „otvoren” čeka pregled, „?” zatvoren ili ima sukob. Crtica: nema PR-a po predmetu.

[Sve pojedinosti po fazama](Napredak-pojedinosti.md) · [Otvorene stavke](rokovi-obradeni/Otvorene-stavke.csv) · [Prosudbe](rokovi-obradeni/Prosudbe.csv) · [PR-ovi](rokovi-obradeni/PR-ovi.csv) · [Raspodjela veza](rokovi-obradeni/Dokazi-veza.csv) · [Katalozi i vremenici](rokovi-obradeni/Katalozi/README.md) · [Obnova](Obnova.md)'''

def kind_of(r):
    text=r['Obrazloženje'].lower()
    if not r['Ključ SHA256'] or 'nema ključa' in text or 'crtic' in text:
        return 'Ključ nije objavljen'
    if any(x in text for x in ('dvije','dva ','oba ','više točnih','jednoznač','druga ponuđena','i druga','istoznačn')):
        return 'Zadatak nejednoznačan'
    return 'Ključ sporan'

def exceptions():
    """Popis svih otvorenih stavki s vrstom iznimke; vrste su u analiza/Vrste-iznimki.csv."""
    kinds={r['ID']:r['Vrsta'] for r in rows('analiza/Vrste-iznimki.csv')}
    result=[[plan_of(r['ID']),r['ID'],kinds.get(r['ID']) or kind_of(r),r['Obrazloženje'],r['Od stranice'],r['Stranica ključa'],r['NCVVO']] for r in rows('rokovi-obradeni/Prosudbe.csv') if r['Status']=='Otvoreno']
    for r in rows('rokovi-obradeni/HRV/Provjerene-veze.csv'):
        if r['Odluka'].startswith('Otvoreno') or 'crtice' in r['Odluka']:
            result.append(['HRV',r['ID'],'Ključ nije objavljen',r['Odluka'],r.get('PDF stranica',''),'',r.get('NCVVO','')])
    with (root/'rokovi-obradeni/Otvorene-stavke.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Plan','ID','Vrsta iznimke','Razlog','Stranica knjižice','Stranica ključa','NCVVO'])
        w.writerows(sorted(result))

if __name__=='__main__':
    (root/'Napredak-pojedinosti.md').write_text('[Kratka tablica](NAPREDAK.md)\n\n'+'\n'.join(report())+'\n',encoding='utf-8')
    exceptions()
    (root/'NAPREDAK.md').write_text('\n'.join(short())+'\n',encoding='utf-8')
