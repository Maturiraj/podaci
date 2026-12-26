"""Usporedba matrice, pojedinačnih odluka i dvaju zaključanih izdanja."""
import csv, json, subprocess
from collections import Counter
from napredak import root, rows
from hrv_kurikulum import extend

def read(repo, sha, name):
    return json.loads(subprocess.check_output(['git','show',sha+':'+name],cwd=root.parent/repo))

def chapter_data(app):
    sha=read('app',app,'integration/modules.lock.json')['modules']['skripte']['baseCommit']
    return read('skripte',sha,'app/skripte/data/hrv-components/vjezbe2027.json')

def exercises(chapters):
    out={}
    for slug,c in chapters.items():
        for t in c['tasks']:
            assert t['id'] not in out
            path='/skripte/hrv/'+slug+('/vjezbe' if int(slug[1:])<=28 else '')+'#'+t['id']
            out[t['id']]=(path,c['intro'],t,c['texts'][t['text']] if 'text' in t else '')
    assert len(out)==206
    return out

def index(path):
    data=list(rows(path))
    out={x['ID']:x for x in data}
    assert len(data)==len(out)
    return out

def main():
    before=exercises(chapter_data('8872ca32851832953863bf200b3b1e1c427adc0a'))
    current=chapter_data('d618c162d62e524820da7928f828ad3cd3c04cc5')
    after=exercises(current)
    data,add=extend()
    assert json.loads(data)==current
    folder='analiza/HRV/revizija/'
    with (root/folder/'Kurikulum.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))[1:]==add
    first=index(folder+'Provjera-PR15.csv')
    assert all(before[k]==after[k] and after[k][0]==r['Ruta'] for k,r in first.items())
    h=lambda items:{k for k,v in items.items() if v[2].get('hint')}
    assert h(before)==set(first) and h(after)-h(before)=={v[0] for v in add}
    assert len(first)==65 and len(add)==88
    old=index('analiza/HRV/Radna-matrica.csv')
    new=index('rokovi-obradeni/HRV/Provjerene-veze.csv')
    active=index('rokovi-obradeni/HRV/Aktivne-veze.csv')
    assert new.keys()==old.keys() and len(old)==5206
    assert {k for k,v in active.items() if v['Pregled']!='Izuzeto u knjižici'}==set(old)
    groups=Counter()
    for k,r in old.items():
        v=new[k]
        a=active[k]
        prior=(r['Prijedlog ishoda'],r['Plan pitanja'])
        final=(v['Ishod'],v['Plan'])
        assert prior==(v['Raniji ishod'],v['Raniji plan']),k
        assert final==(a['Ishod'],a['Poglavlje pitanja']),k
        links=[after[i][0] for i in v['Ishod'].split('|')]
        assert links==a['Srodna vježba u PR-u 15'].split(' | '),k
        groups[prior[0]!=final[0],prior[1]!=final[1]]+=1
    print('Promjena ishoda, poglavlja',groups)
    assert groups=={(False,False):2943,(True,False):1214,(False,True):554,(True,True):495}

if __name__=='__main__':
    main()
