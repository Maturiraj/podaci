"""Pregled za urednika. Prvenstvo imaju pojedinačne prosudbe, a ne radni prijedlozi."""
import csv
import json
from collections import Counter, defaultdict
from hrv_kontekst import index,root,rows,visual_checks,awards

def route(chapter, code):
    slug=chapter.lower()
    return '/skripte/hrv/'+slug+('/vjezbe' if int(slug[1:])<=28 else '')+'#'+code

def generate():
    hr='analiza/HRV/'
    out='rokovi-obradeni/HRV/'
    matrix=index(hr+'Radna-matrica.csv')
    keys=index(out+'Provjera-ključeva.csv')
    scans=visual_checks(keys)
    credit=awards()
    decisions=index(out+'Provjerene-veze.csv')
    lessons=index(hr+'skripta/Matrica.csv')
    app=json.loads((root.parent/'skripte/app/skripte/data/hrv-components/vjezbe2027.json').read_text())
    routes={}
    for code,lesson in lessons.items():
        chapter=lesson['Dopuna']
        task,=[t for t in app[chapter.lower()]['tasks'] if t['id']==code]
        assert task['q'] and task['a']
        routes[code]=route(chapter,code)
    blank={r['Ispit'] for r in rows(out+'Prazni-obrasci.csv')}
    by_exam=Counter()
    evidence=defaultdict(list)
    totals=defaultdict(Counter)
    items=[]
    for q in rows(hr+'Pitanja.csv'):
        item=q['ID']
        edition=q['Ispit']
        old=matrix.get(item)
        new=decisions.get(item)
        status=keys[item]['Nalaz']
        if edition in blank and q['Tip'] not in ('Sažetak','Esej'):
            status='Prazan list odgovora · nedostaje ključ'
        if item in scans and scans[item]['Status']=='Potvrđeno':
            status='Vizualna provjera skena'
        elif item in scans and edition not in blank:
            status='Vizualna provjera nije potvrdila odgovor'
        if item in credit:
            status='Bod svima · '+credit[item]['Razlog']
        if q['Status']=='Izuzeto':
            assert not old and not new
            review='Izuzeto u knjižici'
            code=chapter=''
        elif new:
            review=new['Odluka']
            code=new['Ishod']
            chapter=new['Plan']
        else:
            review='Bez pojedinačne prosudbe u novom pregledu'
            code=old['Prijedlog ishoda']
            chapter=old['Plan pitanja']
        if 'crtice' in status and old:
            status='Tekst postoji, u ključu crtice. Ne bodovati automatski.'
        links=' | '.join(routes[c] for c in code.split('|') if c)
        by_exam[edition,review]+=1
        if old:
            counts=totals[edition]
            counts['active']+=1
            if new:
                if q['Tip'] in ('Esej','Sažetak'):
                    group='writing' if new['Ljestvica pisanja'] else 'missing_scale'
                elif review in ('Potvrđeno','Ispravak'):
                    group='linked'
                elif item in credit:
                    group='credited'
                elif review.startswith('Otvoreno'):
                    group='open'
                elif review.startswith('Samo vježba'):
                    group='dash'
                else:
                    assert review=='Povijesna razlika · djelomično',review
                    group='partial'
                for outcome in code.split('|'):
                    evidence[outcome,group].append(item)
            else:
                group='pending'
            counts[group]+=1
        items.append([item,edition,q['Tip'],q['PDF stranica'],review,status,code,chapter,links])
    assert len(items)==len(keys)==5222 and len(matrix)==5206
    def write(file,header,data):
        with (root/out/file).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f)
            w.writerow(header)
            w.writerows(data)
    write('Aktivne-veze.csv',['ID','Ispit','Tip','Stranica','Pregled','Ključ ili kriterij','Ishod','Poglavlje pitanja','Srodna vježba u PR-u 15'],items)
    write('Stanje-po-ispitu.csv',['Ispit','Pregled','Broj'],[(*k,v) for k,v in sorted(by_exam.items())])
    groups=['linked','partial','credited','dash','open','writing','missing_scale','pending']
    assert len(totals)==66
    assert all(c['active']==sum(c[g] for g in groups) for c in totals.values())
    write('Pregled-rokova.csv',['Ispit','Aktivno','Puna veza','Djelomična veza','Bod svima','Crtice','Otvoren ključ','Pisanje s ljestvicom','Pisanje bez ljestvice','Bez prosudbe'],
          [[exam,c['active'],*(c[g] for g in groups)] for exam,c in sorted(totals.items())])
    write('Ishodi-aplikacija.csv',['ID','Zahtjev','Poglavlje vježbe','Ruta PR 15','Puna veza s testnim zadatkom','Primjer ID','Djelomične veze s testom','Upute pisanja s ljestvicom','Primjer pisanja ID','Upute bez ljestvice','NCVVO'],
          [[k,r['Zahtjev'],r['Dopuna'],routes[k],len(evidence[k,'linked']),max(evidence[k,'linked'],default=''),
            len(evidence[k,'partial']),len(evidence[k,'writing']),max(evidence[k,'writing'],default=''),
            len(evidence[k,'missing_scale']),r['NCVVO']] for k,r in lessons.items()])
    print(len(items),'zapisa,',len(decisions),'prosudbi,',len(routes),'odredišta')
if __name__=='__main__':
    generate()
