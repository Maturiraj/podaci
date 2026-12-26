"""Pretvori izvorne tekstove za H27 i H28 u podatke za prikaz u aplikaciji."""
import argparse
import json
from pathlib import Path
from napredak import root

TARGET=root.parent/'skripte/app/skripte/data/hrv-components/primjeriPisanja.json'

def parse(name):
    source=(root/'analiza/HRV/pisanje'/(name+'.md')).read_text().strip()
    assert '<' not in source and '>' not in source
    title, prompt, response, checks=source.split('\n## ')
    kind, response=response.split('\n\n',1)
    intro, prompt=prompt.strip().split('\n\n',1)
    assert intro=='Polazište' and kind in ('Esej','Sažetak')
    questions=[q.split('|') for q in checks.strip().split('\n\n')[1:]]
    assert len(questions)==4 and all(len(q)==2 and all(q) for q in questions)
    size=len(response.split())
    if kind=='Esej':
        assert size>=440
    else:
        assert 200<=size<=250
        assert 600<=len(prompt.split('\n\n',1)[1].split())<=800
    return {'title':title[2:].strip(),'kind':kind,'prompt':prompt.strip().split('\n\n'),
            'paragraphs':response.strip().split('\n\n'),'size':size,'checks':questions}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--provjeri',action='store_true')
    parser.add_argument('--sva-djela',action='store_true',help='Uključi svih šest stavki godišnjega izbora')
    parser.add_argument('--izlaz',type=Path)
    args=parser.parse_args()
    target=args.izlaz or TARGET
    names=['Hamlet','Knjiznica']
    if args.sva_djela or (args.provjeri and 'Matos' in json.loads(target.read_text())):
        names+=['Stranac','Zlocin','Stanac','Matos','Simic']
    data={name:parse(name) for name in names}
    serialized=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    if args.provjeri:
        assert target.read_text()==serialized
    else:
        if target.exists() and json.loads(target.read_text()).keys()-data.keys():
            raise SystemExit('Izvoz bi uklonio primjere. Provjeri --sva-djela i --izlaz.')
        target.write_text(serialized)
    print({name:x['size'] for name,x in data.items()})
