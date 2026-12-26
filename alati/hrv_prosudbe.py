"""Svaka promjena zahtjeva, teksta ili zadatka traži novi pregled iste stavke."""
from hashlib import sha256
from pathlib import Path
import csv
import json
from napredak import rows,root
from hrv_aktivne_veze import route

def check():
    folder=root/'analiza/HRV/revizija'
    target=folder/'Provjera-PR15.csv'
    content=json.loads((root.parent/'skripte/app/skripte/data/hrv-components/vjezbe2027.json').read_text())
    topics={'HRV-'+code:note for code,note in (line.split('|') for line in (folder/'Prosudbe-PR15.txt').read_text().splitlines())}
    result=[]
    for req in rows('analiza/HRV/Katalog.csv'):
        if req['Vrsta']!='Kataloška stavka':
            continue
        code=req['ID']
        (slug,chapter,task),=[(s,c,t) for s,c in content.items() for t in c['tasks'] if t['id']==code]
        passage=chapter['texts'][task['text']] if 'text' in task else ''
        assert task['hint'] and task['q'] and task['a'] and chapter['intro']
        evidence=[req,slug,chapter['intro'],passage,task,topics.pop(code)]
        fingerprint=sha256(json.dumps(evidence,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        status="Pregledan primjer"
        result.append([code,req['Zahtjev'],route(slug,code),status,evidence[-1],fingerprint])
    assert not topics and len(result)==65
    old=list(rows(target))
    changes={r[0] for r in result if r not in [list(x.values()) for x in old]}
    if changes or len(old)!=len(result):
        raise ValueError(f'Ponovno pregledaj sadržaj i potvrdi samo pregledane ID-ove {sorted(changes)}')
    print(len(result),'pregledanih primjera odgovara sadržaju PR-a')
if __name__=='__main__':
    check()
