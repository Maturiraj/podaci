"""Kandidati za ponovnu reviziju nakon proširenja na 12 poglavlja."""
import csv, subprocess, re
from pathlib import Path
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
rev='1e45c91f5bc519cb279afcead14cb29550a94d50'
folder=root/'analiza/SOC'
# Redoslijed iz Revizija.csv, odvojeno od numeracije 29 nastavnih cjelina plana.
targets=[
'1:imaginacij','1:imaginacij','2:anketa','2:zdravo','2:hipotez','3:predindustrij','1:mikro','3:tipovi društava','12:društven','4:vrijednost',
'1:tri sociološke perspektive','1:funkcionalizam','1:durkheim','4:elementi kulture','4:simbol','4:subkultur','4:devijant','4:etiketir','4:sankcije','6:nejednak',
'6:teorije stratifikacije','6:kast','6:pokretljiv','5:identitet','5:identitet','5:identitet','6:životne šanse','8:obitelj','8:oblici obitelji','8:parsons',
'8:alternativni stilovi','8:odnosi moći','8:promjen','8:braka','8:alternativni stilovi','9:obrazovanje i nejednakost','1:djelovanje','4:norme','5:interakc','5:grupe',
'12:kolektivn','12:gomil','12:pokret','5:socijalizacij','5:sekundarn','5:agenti','5:agenti','1:struktura','5:status i uloge','1:mikro',
'1:institucij','1:struktura','5:status i uloge','1:mikro','1:institucij','8:promjen','12:modernizacij','3:globalizacij','4:kulturn','11:postindustrij']
def chapter(i):
    path=f'app/skripte/data/sociologija/poglavlje{i:02}.js'
    code=subprocess.check_output(['git','-C',root.parent/'skripte','show',rev+':'+path],text=True)
    doc=BeautifulSoup(code,'html.parser')
    assert len(doc.select('.pojm'))==(70 if i==1 else 0)
    assert len(doc.select('#l1 .cmp'))==(1 if i==1 else 0)
    assert 'fonts.googleapis' not in code and 'fonts.gstatic' not in code
    return doc,f'https://github.com/Maturiraj/skripte/blob/{rev}/{path}'
chapters={i:chapter(i) for i in range(1,13)}
with (folder/'Revizija.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
assert len(rows)==len(targets)==60
with (folder/'Poglavlja-PR27.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f)
    out.writerow(['ID','Zahtjev','Plan 29 cjelina','Kandidat u aplikaciji','Trag u gradivu','Status','Izvor'])
    for row,t in zip(rows,targets):
        num,term=t.split(':')
        doc,url=chapters[int(num)]
        candidates=doc.select('#l0 .sec-badge, #l0 .slbl, #l1 .slbl, #l1 .sec-badge, #l0 strong, #l1 strong, #l0 .prose, #l1 .prose, #l0 .cv, #l0 .sc-name, #l0 .cmp-cell, #l0 svg text')
        node=next((x for x in candidates if term in x.get_text(' ',strip=True).lower()),None)
        out.writerow([row['ID'],row['Zahtjev'],row['Plan'],f'S{int(num):02}',term,'Provjeriti lekciju, primjer i zadatak' if node else 'Bez izravnog traga u odabranom gradivu',url+(f'#L{node.sourceline}' if node else '')])
