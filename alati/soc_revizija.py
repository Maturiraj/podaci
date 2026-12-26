"""Provjeri nalaze uz jedino registrirano poglavlje zaključane verzije."""
import csv
from collections import Counter
import subprocess
from napredak import root, rows

REV='c57b9b5e8c55e7b7fd7ae2f0e386009012e20824'
DIR='app/skripte/data/sociologija/'
URL=f'https://github.com/Maturiraj/skripte/blob/{REV}/{DIR}'

def source(file):
    return subprocess.check_output(['git','-C',root.parent/'skripte','show',REV+':'+DIR+file],text=True)

def main():
    directory=root/'analiza/SOC'
    assert source('index.js').count('implemented: true')==1
    lesson=source('poglavlje01.js').splitlines()
    requirements={r['ID']:r for r in rows('rokovi-obradeni/Skripte/SOC.csv')}
    seen={}
    audit=[]
    for line in (directory/'revizija.txt').read_text().splitlines():
        code,anchors,note=line.split('|')
        k='SOC-'+code
        r=requirements[k]
        traces=[]
        for anchor in anchors.split(',') if anchors else []:
            a,*b=map(int,anchor.split('-'))
            assert 0<a<=(b or [a])[0]<=len(lesson)
            traces.append(URL+'poglavlje01.js#L'+anchor.replace('-','-L'))
        canonical=seen.setdefault(r['Zahtjev'],k)
        status='Usporediti i dopuniti S01' if traces else 'Nema zasebne obrade'
        audit.append([k,canonical,r['Zahtjev'],r['Poglavlja'],status,' | '.join(traces) or URL+'index.js',note,r['NCVVO']])
    assert [r[0] for r in audit]==list(requirements)
    assert len(seen)==57,len(seen)
    with (directory/'Revizija.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['ID','Prvi jednaki tekst','Zahtjev','Plan','Nalaz','Mjesto u modulu','Potrebna izmjena ili provjera','Katalog'])
        writer.writerows(audit)
    print('SOC',len(seen),'različitih formulacija',Counter(r[4] for r in audit))

if __name__=='__main__':
    main()
