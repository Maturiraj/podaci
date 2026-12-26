"""Trag 21 izvornog nalaza u provjerenoj reviziji PR-a 15."""
import csv
from functools import cache
import json
import subprocess
from napredak import rows,root

base='c57b9b5e8c55e7b7fd7ae2f0e386009012e20824'
pr='75cb4e1c6336db762a31a32ead62711ea3a6bca4'
repo=root.parent/'skripte'
folder=root/'analiza/HRV/revizija'
prefix='app/skripte/data/hrv-components/'


@cache
def content(rev,path):
    return subprocess.check_output(['git','show',rev+':'+path],cwd=repo,text=True).splitlines()

def main(revision=pr, label='PR15'):
    url=f'https://github.com/Maturiraj/skripte/blob/{revision}/'

    report=[]
    for r in rows(folder/'Provjera-ispravaka.csv'):
        i=int(r['Br.'])
        links=[]
        def evidence(file,pattern):
            path=prefix+file
            n=next(n for n,v in enumerate(content(revision,path),1) if pattern in v)
            links.append(url+path+'#L'+str(n))
        if i in (17,18,19,20,21):
            slug='h'+str({17:18,18:23,19:24,20:31,21:32}[i])
            evidence('chapters.js','"'+slug+'":')
            evidence('vjezbe2027.json','"'+slug+'":')
            lesson=json.loads('\n'.join(content(revision,prefix+'vjezbe2027.json')))[slug]
            assert lesson['tasks'] and all(t['q'] and t['a'] for t in lesson['tasks'])
            note=f"Registrirana ruta /skripte/hrv/{slug} s vježbama. Provjera u pregledniku obuhvaća unos i prikaz rješenja."
            status='Potvrđeno postojanje' if i<20 else 'Dodano u PR-u'
        elif i==11:
            evidence('vjezbe2027.json','William Shakespeare, Hamlet · radni prijevod')
            evidence('primjeriPisanja.json','U svojem izdanju pročitaj')
            note='Dodan je cjelovit autorski esej i rad s prevedenim ulomcima. Za puni kontekst prizora učenik treba svoje izdanje. Nisu provjerene sve teme za svih šest godišnjih stavki.'
            status='Djelomično'
        elif i==12:
            for name in ('Calderónovo','Goetheove','Kafka: Preobražaj'):
                evidence('chapters.js',name)
                assert any(name in t and 'popis za čitanje' in t for t in content(revision,prefix+'chapters.js'))
            evidence('poglavlje16.jsx','U izboru za esej 2026./2027.')
            evidence('hrvKatalog.js','export const izborEseja')
            note='Usklađene oznake djela za čitanje i godišnji izbor za esej.'
            status='Ispravljeno u PR-u'
        elif i==14:
            evidence('poglavlje28.jsx','sumState.timerDuration = state.duration === 3600 ? 4800')
            evidence('poglavlje28.jsx','je li 190 riječi dovoljno')
            note='Obnova staroga trajanja od 60 minuta prelazi na 80 minuta. Cilj 200–250 odvojen od granica dopuštenoga odstupanja.'
            status='Ispravljeno u PR-u'
        elif i==15:
            evidence('poglavlje28.jsx','u knjižnicama nakon nastave')
            evidence('poglavlje28.jsx','provjeru podudaranja u radnom prostoru')
            assert not any('podudaranjaa' in t for t in content(revision,prefix+'poglavlje28.jsx'))
            note='Sačuvano je razdoblje iz izvornika i popravljen tekst o provjeri podudaranja.'
            status='Ispravljeno u PR-u'
        else:
            for ref in r['Mjesto u kodu'].split(' | '):
                path,n=ref.split(':')
                pattern=content(base,path)[int(n)-1].strip()
                assert pattern and path.startswith(prefix)
                evidence(path[len(prefix):],pattern)
            status='Zadržana pregledana pravila'
            note=r['Prosudba i dopuna']
        report.append([i,r['Područje'],r['Trenutačni nalaz'],status,note,' | '.join(dict.fromkeys(links)),r['Katalog']])
    assert [r[0] for r in report]==list(range(1,22))
    with (folder/f'Nalazi-{label}.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Br.','Područje','Polazno stanje','PR 15' if label=='PR15' else label,'Provjera','Kod u provjerenoj reviziji','Katalog'])
        w.writerows(report)
    print(len(report),'izvornih nalaza uspoređeno s',revision[:7])

if __name__=='__main__':
    main()
    main('f4535a43bc6d48bd33e8cf49132ea34590dd5627','App57')
