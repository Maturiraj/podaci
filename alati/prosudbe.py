"""Jedinstveni provjerljivi sloj za predmetne prosudbe iznad početnih prijedloga."""
from collections import defaultdict, Counter
import csv
from functools import lru_cache
import hashlib
import fitz
from napredak import rows,root

dest=root/'rokovi-obradeni'

@lru_cache(None)
def pages(digest):
    assert len(digest)==64
    path=root.parent/'izvori-skripti'/'objekti'/digest[:2]/digest
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    with fitz.open(path) as pdf:
        return len(pdf)

def subject_of(plan):
    return plan.split('-')[0]

def chapter_prefix(plan):
    """Oznake poglavlja jezika nemaju crticu razine: NJEM-A → NJEMA-01."""
    return (plan+' ',plan+'-',plan.replace('-','')+'-')

def inventory():
    for group in ('Izborni','Dodatni'):
        prior={r['Čestica']:r for r in rows(dest/group/'Veze.csv')}
        for r in rows(dest/group/'Cestice.csv'):
            k=r['Čestica']
            b=prior[k]
            essay = r['Predmet'] in ('FIL','LIU','ETI') and r['Vrsta']=='esej'
            yield k,r['Knjižica ID'],r['Predmet'],'Pisanje' if essay else 'Knjižica',r['Paket'],r['SHA256'],r['NCVVO'],b['Ishod'],b['Poglavlje']
    for group in ('Jezici','Ostali'):
        prior={r['Čestica']:r for r in rows(dest/group/'Veze.csv')}
        for r in rows(dest/group/'Cestice.csv'):
            k=r['Čestica']
            b=prior[k]
            part=r.get('Sastavnica') or ('Pisanje' if r['Oblik']=='Pisanje' else 'Knjižica')
            exam=r.get('Razinski rok') or r['Izdanje']
            yield k,exam,r['Plan'],part,r['Paket'],r['SHA256'],r['NCVVO'],b['Ishod'],b['Poglavlje']
    books={r['ID roka']:r for r in rows(dest/'MAT/Rokovi.csv')}
    for r in rows(dest/'MAT/Zadatci.csv'):
        e=r['ID roka']
        b=books[e]
        yield r['ID'],e,'MAT-'+r['Razina'],'Matematika',b['Paket'],b['SHA-256'],b['NCVVO paket'],r['Ishod'],r['Plan']
    links={r['Čestica']:r for r in rows(dest/'ENG/Veze.csv')}
    for r in rows(dest/'ENG/Cestice.csv'):
        k=r['Čestica']
        initial=links.get(k,{})
        yield k,r['Rok'],r['Plan'],r['Sastavnica'],r['Paket'],r['SHA256'],r['NCVVO'],initial.get('Ishod',''),initial.get('Poglavlje','')

def child_reviews():
    # Čitaj izvorne uredničke odluke, ne izvedeni CSV prethodnog pokretanja.
    from fil_sastavnice import assessments
    for subject in ('FIL','VJE','LIU'):
        for file in sorted((root/'analiza'/subject/'podzadatci').glob('Kontekst-*.csv')):
            with file.open(encoding='utf-8-sig', newline='') as f:
                for r in csv.DictReader(f,delimiter=';'):
                    status=r['Status']
                    if status=='Potvrđeno' and r['Obrazloženje'].startswith('Djelomično.'):
                        status='Djelomična veza'
                    yield r['ID'],status
    for ident,(status,*_) in assessments().items():
        yield ident,status

def aggregate(result):
    limits=defaultdict(list)
    seen=set()
    for ident,state in child_reviews():
        parent=ident.split('.')[0]
        assert parent in result and ident not in seen,ident
        seen.add(ident)
        if state!='Potvrđeno':
            limits[parent].append((ident,state))
    changes=[]
    for parent,flags in sorted(limits.items()):
        row=result[parent]
        previous=row[3]
        if previous not in ('Potvrđeno','Djelomična veza','Otvoreno'):
            continue
        target='Otvoreno' if previous=='Otvoreno' or any(state=='Otvoreno' for _,state in flags) else 'Djelomična veza'
        if previous!=target:
            reason=', '.join(f'{ident} ({state})' for ident,state in flags)
            row[3]=target
            row[6]+=' Ograničenje prema zasebnom pregledu: '+reason+'.'
            changes.append([parent,previous,target,reason])
    with (dest/'Ogranicenja-skupina.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Zadatak','Prva prosudba','Zbirna prosudba','Razlog'])
        w.writerows(changes)

def generate():
    data={}
    expected=defaultdict(set)
    for k,e,*meta in inventory():
        assert k not in data
        data[k]=(e,*meta)
        expected[e].add(k)
    packets={(r['Paket'],r['SHA256']) for r in rows('podaci/PDF.csv')}
    chapters={r['Oznaka'] for r in rows('podaci/Poglavlja-2027.csv')}
    catalog={p:{r['ID'] for r in rows(dest/'Skripte'/(p+'.csv'))} for p in {v[1] for v in data.values()}}
    credit={r['ID ili kandidat']:r for r in rows(dest/'Odluke-bodovanje.csv')
            if r['Provjera']=='Provjerena odluka i knjižica' and r['Opseg odluke'].startswith('Bod svima')}
    transcripts={(r['Ispit'],r['Knjižica SHA256']):r['Prijepis SHA256'] for r in rows(dest/'Prijepisi.csv')}
    recordings={(r['Ispit'],r['Snimka SHA256']) for r in rows(dest/'Raspored-snimki.csv')}
    durations={r['SHA256']:float(r['Završno vrijeme u sekundama']) for r in rows(dest/'Snimke.csv') if r['Provjera']=='Dekodirano'}
    result={}
    for subject in sorted({subject_of(v[1]) for v in data.values()}):
        folder=root/'analiza'/subject/'pregled'
        for file in sorted([*folder.glob('Kontekst-*.csv'),*folder.glob('Slusanje-*.csv')]):
            kind,edition=file.stem.split('-',1)
            seen=set()
            with file.open(encoding='utf-8-sig',newline='') as f:
                for r in csv.DictReader(f,delimiter=';'):
                    k=r['ID']
                    e,plan,part,pack,sha,url,old,prior=data[k]
                    assert e==edition and subject_of(plan)==subject and k not in result,k
                    assert (pack,sha) in packets and 1<=int(r['Od stranice'])<=int(r['Do stranice'])<=pages(sha),k
                    assert (part=='Slušanje')==(kind=='Slusanje'),k
                    if part=='Slušanje' and 'Dokaz slušanja' in r:
                        source,proof=r['Zvuk SHA256'],r['Dokaz slušanja']
                        if proof=='Službeni prijepis':
                            assert transcripts[e,sha]==source and 1<=int(r['Mjesto od'])<=int(r['Mjesto do'])<=pages(source),k
                        elif proof=='Strojni prijepis':
                            assert (e,source) in recordings and int(r['Mjesto od'])<=durations[source],k
                        else:
                            assert r['Status']=='Otvoreno',k
                    elif part=='Slušanje':
                        tr=r['Prijepis SHA256']
                        assert transcripts[e,sha]==tr and (pack,tr) in packets,k
                        assert 1<=int(r['Prijepis od'])<=int(r['Prijepis do'])<=pages(tr),k
                    status=r['Status']
                    if status=='Priznato svima':
                        status='Bod svima'
                    assert status in ('Bod svima','Potvrđeno','Otvoreno','Pisanje','Skupina','Izuzeto u knjižici','Povijesna iznimka') and bool(r['Obrazloženje'].strip()),k
                    assert (part=='Pisanje')==(status=='Pisanje'),k
                    codes,chapter=r['Ishod'],r['Plan']
                    if status=='Izuzeto u knjižici':
                        assert not codes and not chapter,k
                    if status=='Povijesna iznimka':
                        assert not codes and not chapter and r['Ključ SHA256'],k
                    if status=='Bod svima':
                        assert k in credit and not codes and not chapter and r['Ključ SHA256'],k
                    if status not in ('Bod svima','Otvoreno','Skupina','Izuzeto u knjižici','Povijesna iznimka') or codes:
                        assert set(codes.split('|'))<=catalog[plan],(k,codes)
                        assert all((x.startswith(chapter_prefix(plan)) or (plan=='SOC' and x.startswith('S') and x[1:].isdigit())) and x in chapters for x in chapter.split('|')),(k,chapter)
                    key,page=r['Ključ SHA256'],r['Stranica ključa']
                    if key:
                        # Odluka NCVVO-a može biti zaseban paket (PIG 2023., prvi rok).
                        source_pack = credit[k]['Paket'] if k in credit and key == credit[k]['SHA256'] else pack
                        assert (source_pack,key) in packets and 1<=int(page)<=pages(key),(k,key)
                        if key==sha and plan=='FIL':
                            # List ocjenjivača nije rješenje ni potpuna ljestvica s opisivačima.
                            assert part=='Pisanje' and k.endswith('-E1') and int(page)<int(r['Od stranice']),k
                            with fitz.open(root.parent/'izvori-skripti'/'objekti'/key[:2]/key,filetype='pdf') as doc:
                                form=' '.join(doc[int(page)-1].get_text().lower().split())
                            assert 'zadatak esejskoga tipa' in form and 'ocjenjiva' in form and 'argumentacija' in form,k
                        elif key==sha:
                            # Ljetna BIO 2010. sadrži rukopisna rješenja na istoj stranici skena.
                            assert e=='BIO-2010-I-K2' and sha=='eabfe8f6e0bd96c5339f88b7460ee5ac221aa3e4c45c211bbf2888220ba574ec',k
                            assert int(r['Od stranice'])<=int(page)<=int(r['Do stranice']),k
                    else:
                        assert not page and status!='Potvrđeno',k
                    if status=='Potvrđeno' and r['Obrazloženje'].startswith('Djelomično.'):
                        status='Djelomična veza'
                    if k in credit:
                        decision=credit[k]
                        assert decision['Knjižica SHA256']==sha,k
                        status='Bod svima'
                        if codes:
                            r['Obrazloženje']+=' Odluka NCVVO-a. '+decision['Opseg odluke']+'.'
                    seen.add(k)
                    result[k]=[k,e,part,status,codes,chapter,r['Obrazloženje'],old,prior,sha,r['Od stranice'],r['Do stranice'],key,page,url]
            sections={data[x][2] for x in seen}
            assert seen and seen=={k for k in expected[edition] if data[k][2] in sections},edition
    aggregate(result)
    with (dest/'Prosudbe.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Ispit','Sastavnica','Status','Ishod','Poglavlje','Obrazloženje','Raniji ishod','Ranije poglavlje','Izvor SHA256','Od stranice','Do stranice','Ključ SHA256','Stranica ključa','NCVVO'])
        w.writerows(result[k] for k in sorted(result))
    totals=defaultdict(Counter)
    for k,(exam,plan,part,*_) in data.items():
        totals[plan,exam,part][result[k][3] if k in result else 'Preostalo']+=1
    with (dest/'Status-sastavnica.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        groups=['Potvrđeno','Djelomična veza','Otvoreno','Pisanje','Skupina','Izuzeto u knjižici','Povijesna iznimka','Bod svima','Preostalo']
        w.writerow(['Plan','Ispit','Sastavnica','Zapisa',*groups])
        for key,c in sorted(totals.items()):
            w.writerow([*key,c.total(),*(c[x] for x in groups)])
    print(len(result),'prosudbi',Counter(r[3] for r in result.values()))
if __name__=='__main__':
    generate()
