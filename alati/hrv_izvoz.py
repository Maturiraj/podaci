"""Izvoz autorskih dopuna u modul skripti. Ne koristi izvorne knjižice ni ključeve."""
from pathlib import Path
import argparse
import json
import re
from hrv_lekcije import HR, rows


def build():
    titles = {r['Poglavlje']:r['Naslov'] for r in rows('Plan')}
    examples = {x['ID']:x for x in rows('Vjezbe')}
    tips = {'HRV-'+k:v for k,v in (line.split('|',1) for line in (HR/'postupci.txt').read_text().splitlines())}
    assert set(tips)=={x['ID'] for x in examples.values() if x['Vrsta']=='Kataloška stavka'}
    chapters = {}
    for line in (HR/'lekcije.txt').read_text().splitlines():
        h, intro, q, a = line.split('|')
        chapters[h.lower()] = dict(title=titles[h], intro=intro, texts=[],
                                   tasks=[dict(id=h+'-uvod',q=q,a=a,kind='Primjena')])
    for m in rows('skripta/Matrica'):
        x=examples[m['ID']]
        c=chapters[m['Dopuna'].lower()]
        t=dict(id=x['ID'],q=x['Zadatak'],a=x['Odgovor ili kriterij'],kind=x['Vrsta'])
        if x['ID'] in tips:
            t['hint']=tips[x['ID']]
        source=x['Polazište']
        if source:
            if source not in c['texts']:
                c['texts'].append(source)
            t['text']=c['texts'].index(source)
        c['tasks'].append(t)
    for block in re.split(r'^## H', (HR/'usporedi.md').read_text(),flags=re.M)[1:]:
        num,body=block.split(' · ',1)
        c=chapters['h'+num]
        problem,solution=body.split('<details>')
        text=problem.split('\n1. ')[0].replace('### ','').strip()
        n=len(c['texts'])
        c['texts'].append(text)
        match=r'^(\d+)\. (.+)$'
        qs=re.findall(match,problem,re.M)
        answers=dict(re.findall(match,solution,re.M))
        assert len(qs)==len(answers)==(7 if num=='31' else 6)
        for i,q in qs:
            pos=n
            if '](skripta/H32.md)' in q:
                q=re.sub(r'\[(.*?)\]\(skripta/H32.md\)',r'\1',q)
                pos=len(c['texts'])
                other=next(t for t in c['texts'] if t.startswith('Na kraju perona'))
                c['texts'].append(text+'\n\nNa peronu\n\n'+other)
            c['tasks'].append(dict(id='H'+num+'-B'+i,q=q,a=answers[i],text=pos,kind='Čitanje s dokazima'))
    for i,line in enumerate((HR/'epovi.txt').read_text().splitlines(),1):
        h,work,scene,q,a=line.split('|')
        c=chapters[h.lower()]
        assert work and scene and q and a
        c['tasks'].append(dict(id=f'{h}-E{i}',q=q,a=a,text=len(c['texts']),kind='Prepoznaj djelo'))
        c['texts'].append('Prepričan prizor\n\n'+scene)
    tasks=[t for c in chapters.values() for t in c['tasks']]
    assert len(chapters)==32 and len(tasks)==len(set(t['id'] for t in tasks))==206
    assert sum(t['kind']=='Kataloška stavka' for t in tasks)==65
    return json.dumps(chapters,ensure_ascii=False,indent=2)+'\n'


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--izlaz',type=Path,default=HR.parents[2]/'skripte/app/skripte/data/hrv-components/vjezbe2027.json')
    cli.add_argument('--provjeri',action='store_true')
    args=cli.parse_args()
    data=build()
    if args.provjeri:
        if data!=args.izlaz.read_text():
            raise SystemExit('Različita verzija dopuna')
    else:
        args.izlaz.write_text(data)
    print(args.izlaz)
