"""Lokalna provjera sadržaja prijedloga za Hrvatski. Izvorne grane ostaju neizmijenjene."""
import argparse
import json
import subprocess
from pathlib import Path
from hrv_prizori import apply
from hrv_tablica import correct
from hrv_upute import generate

path='app/skripte/data/hrv-components/vjezbe2027.json'


def read(repo, ref):
    raw=subprocess.check_output(['git','-C',repo,'show',ref+':'+path],text=True)
    return json.loads(raw)


def merged(repo):
    base=read(repo,'f4535a4')
    target=read(repo,'63ae43f')
    assert target==json.loads(generate())
    table=read(repo,'a411602')
    assert table==json.loads(correct(json.dumps(base,ensure_ascii=False)))
    target=json.loads(correct(json.dumps(target,ensure_ascii=False)))
    matos=read(repo,'880d4aa')
    assert matos['h29']['tasks'][0]['id']=='H29-uvod'
    h29=base['h29']
    h29['intro']=target['h29']['intro']=matos['h29']['intro']
    answer=matos['h29']['tasks'][0]['a']
    task=target['h29']['tasks'][0]
    assert task['id']=='H29-uvod' and task['hint'] and task['a']==h29['tasks'][0]['a']
    h29['tasks'][0]['a']=task['a']=answer
    assert matos==base
    assert apply(read(repo,'f4535a4'))==read(repo,'f668dce')
    result=apply(target)
    tasks=[t for c in result.values() for t in c['tasks']]
    assert len({t['id'] for t in tasks})==len(tasks)==206
    assert all(t['hint'] for t in tasks)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo',type=Path)
    parser.add_argument('izlaz',type=Path)
    parser.add_argument('--provjeri',action='store_true')
    args=parser.parse_args()
    text=json.dumps(merged(args.repo),ensure_ascii=False,indent=2)+'\n'
    if args.provjeri:
        assert args.izlaz.read_text()==text
    else:
        args.izlaz.write_text(text)
