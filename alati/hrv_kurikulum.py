"""Nadogradnja osnovnog izvoza iz PR-a 15. Izvorne identifikatore zadržavamo radi nacrta."""
from pathlib import Path
import argparse, csv, json
from hashlib import sha256
from hrv_izvoz import build,HR,rows

def extend():
    chapters=json.loads(build())
    sources={x['Oznaka polazišta']:x['Polazište'] for x in rows('Vjezbe') if x['Polazište']}
    tips={}
    for line in (HR/'kurikulum.txt').read_text().splitlines():
        code,hint,answer=line.split('|')
        assert hint and code not in tips
        tips[code]=(hint,answer)
    assert len(tips)==40
    for n,line in enumerate((HR/'citanje-djela.txt').read_text().splitlines(),1):
        num,hint,answer,essay=line.split('|')
        assert int(num)==n
        work=f'D15-{n:03}' if n<=16 else f'D16-{n-16:03}'
        tips[work]=(hint,answer)
        tips[f'D21-{n:03}']=(hint+' Za esej uz svaku tvrdnju navedi pojedinost iz djela i objasni vezu s tezom.',essay)
    for line in (HR/'nacrti-2027.txt').read_text().splitlines():
        num,hint,answer=line.split('|')
        tips['D22-0'+num]=(hint,answer)
    assert len(tips)==88
    evidence=[]
    for slug,c in chapters.items():
        for t in c['tasks']:
            if not t['id'].startswith('HRV-D'):continue
            code=t['id'][4:]
            t['hint'],answer=tips.pop(code)
            if answer:t['a']=answer
            context=''
            if code=='D13-019':
                context='Članak\n'+sources['N']+'\n\nTablica T\n'+sources['T']
                t['q']='Usporedi način obraćanja u posljednjoj rečenici članka s prikazom podataka u tablici T. Objasni svrhu svakoga prikaza.'
            if code=='D13-026':
                context='Tekst L\n'+sources['L']+'\n\nTekst R\n'+sources['R']
            if code=='D13-011':
                context='Pripovjedačica odlazi kući s očevim pismom.'
            if code=='D14-010':
                context='Autorska preradba za društvene mreže\n„Duh mi je poslao vijest. Prije dijeljenja čekam reakciju iz prvog reda. #ProvjeriIzvor”\n\nPrizor iz Hamleta, prepričan za usporedbu\nPrinc je od Duha čuo da mu je stric ubio oca. Glumci će pred dvorom odigrati prizor nalik ubojstvu. Hamlet moli Horacija da s njim prati kraljevu reakciju.'
                t['q']='Usporedi učinak dosjetke iz objave s Hamletovom dvojbom u drami. Koji bi prikaz odabrao za svoj čitateljski klub i zašto?'
            if code=='D14-012':
                t['q']='Usporedi Petrarkin sonet 61 i pjesmu „Blaženi čas i hip” Šiška Menčetića. Kako se europska tradicija prilagođuje hrvatskomu izrazu? Pronađi dokaz u svojem izdanju obaju tekstova.'
            if context:
                c['texts'].append(context)
                t['text']=len(c['texts'])-1
            if 'text' in t:context=c['texts'][t['text']]
            assert t['hint'] and t['a'] and t['q']
            fingerprint=sha256(json.dumps([c['intro'],t,context],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
            page='/skripte/hrv/'+slug+('/vjezbe' if int(slug[1:])<=28 else '')+'#'+t['id']
            evidence.append([t['id'],page,t['q'],t['hint'],t['a'],fingerprint])
    assert len(evidence)==88 and not tips
    return json.dumps(chapters,indent=2,ensure_ascii=False)+'\n',sorted(evidence)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('izlaz',type=Path)
    cli.add_argument('--provjeri',action='store_true')
    args=cli.parse_args()
    data,evidence=extend()
    table=HR/'revizija/Kurikulum.csv'
    if args.provjeri:
        assert data==args.izlaz.read_text()
        with table.open(encoding='utf-8-sig',newline='') as f:assert evidence==list(csv.reader(f))[1:]
    else:
        args.izlaz.write_text(data)
        with table.open('w',encoding='utf-8-sig',newline='') as f:
            out=csv.writer(f)
            out.writerow(['ID','Ruta','Zadatak','Uputa ili primjer','Ogledni odgovor ili kriterij','SHA256 sadržaja'])
            out.writerows(evidence)
