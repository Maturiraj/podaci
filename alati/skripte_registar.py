"""Presjek javnog registra i kataloških zahtjeva. Zaustavi se pri promjeni mehanizma učitavanja."""
import csv
import re
import subprocess
from napredak import rows, root

REVS={'skripte':'c57b9b5e8c55e7b7fd7ae2f0e386009012e20824','sadrzaj':'1424bd2aa15ac0fc05d5e967bb5f93be7c4b5470'}
IDS={'NJEM':'nje','SPA':'spn','GLU':'gla','LIU':'lik'}
OUT=root/'rokovi-obradeni'/'Skripte'

def source(repo,name):
    revision=REVS[repo]
    text=subprocess.check_output(['git','-C',root.parent/repo,'show',revision+':'+name],text=True)
    return text,f'https://github.com/Maturiraj/{repo}/blob/{revision}/{name}'

def check():
    data,registry=source('skripte','app/skripte/data.js')
    cats,categories=source('sadrzaj','lib/data/subjectCategories.js')
    viewers,index=source('skripte','app/skripte/wiewers/index.js')
    shared,url=source('skripte','app/skripte/wiewers/shared/StructuredSkriptaViewer.jsx')
    page,route=source('skripte','app/skripte/page.js')
    assert 'subject={selectedSubject}' in page and 'SKRIPTE.find' in page
    assert 'getMissingSubjectIds().map((id) => [id, StructuredSkriptaViewer])' in viewers
    assert 'modules:' not in data and '_chapters: []' in shared and 'subject?.modules?.length ? subject.modules : derived' in shared
    registered={m[1]:data.count('\n',0,m.start())+1 for m in re.finditer(r'^    id: "([a-z]+)"',data,re.M)}
    generic=set(re.findall(r"^  ([a-z]+): '",cats.split('export const EXCLUDED_SUBJECTS')[0],re.M))
    special=set(re.findall(r'^  ([a-z]+): \w+Viewer,',viewers,re.M))
    assert set(registered)==generic|special and len(generic)==19 and len(special)==5
    reviewed={r['ID']:r['Nalaz'] for r in rows('analiza/HRV/revizija/Ishodi-u-skriptama.csv')}
    OUT.mkdir(exist_ok=True)
    lines=['# Revizija dostupnosti skripti po zahtjevu','',
           f'[Registar]({registry}) · [Odabir predmeta]({route}) · [Kategorije]({categories}) · [Prikazi]({index}) · [Prazna poglavlja]({url}#L451-L466)','',
           'Polazište su navedeni commitovi prije predloženih izmjena. Kontrola je ograničena na modul skripti. Provjerava dostupnost lekcija, a ne znanje učenika ili druge dijelove aplikacije. U 19 predmeta prikaz iz naslova tema stvara module s praznim popisom lekcija. Za četiri manjinska predmeta nema zasebnoga zapisa. Talijanski kao strani jezik ne zamjenjuje Talijanski jezik i književnost. Za pet predmeta s posebnim prikazom potrebna je sadržajna provjera.','','| Plan | Zahtjevi i dodatci | Nalaz |','|---|---:|---|']
    for plan in rows('analiza/Predmeti.csv'):
        p=plan['Plan']
        code=p.split('-')[0]
        id=IDS.get(code,code.lower())
        req=list(rows('analiza/'+p+'/Katalog.csv'))
        assert len(req)==len({r['ID'] for r in req})
        evidence=registry+('#L'+str(registered[id]) if id in registered else '')
        if id in special:
            status='Poseban prikaz'
            nextstep='Pregledati konkretan tekst i zadatak u prikazu'
            proof=index
        elif id in generic:
            status='Samo najava'
            nextstep='Dodati lekciju, primjer, vježbu i obrazloženo rješenje ili kriterij'
            proof=url+'#L451-L466'
        else:
            assert code in ('CES','SRP','MAG','ITA')
            status='Nema predmeta u registru'
            nextstep='Registrirati predmet i izraditi sadržaj'
            proof=route+'#L179-L200'
        with (OUT/(p+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(['ID','Vrsta','Zahtjev','Poglavlja','Dostupnost','Sadržajna revizija prije PR-a','Dalje','NCVVO','Registar','Prikaz'])
            for r in req:
                finding=reviewed.get(r['ID'],'Za pregled' if id in special else 'Nema dostupne lekcije kroz registar')
                writer.writerow([r['ID'],r['Vrsta'],r['Zahtjev'],r['Plan'],status,finding,nextstep,r['Referenca'],evidence,proof])
        lines.append(f'| [{p}]({p}.csv) | {len(req)} | {status} |')
    (OUT/'README.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':
    check()
