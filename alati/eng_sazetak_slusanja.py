"""Odvoji pokrivenost vremenima, mjerenja zvuka i završne prosudbe po roku."""
from collections import Counter
import csv
from napredak import rows,root

folder='analiza/ENG/slusanje/'
items={r['Čestica']:r['Rok'] for r in rows('rokovi-obradeni/ENG/Cestice.csv') if r['Sastavnica']=='Slušanje'}
status={r['ID']:r['Status'] for r in rows('rokovi-obradeni/Prosudbe.csv') if r['ID'] in items}
total=Counter(items.values())
times=Counter()
doubts=Counter()
matched=Counter()
verified=Counter()
unresolved=Counter()
pending=Counter()
seen=set()
for t,r in zip(rows(folder+'Vremena.csv'),rows(folder+'Ponavljanja.csv'),strict=True):
    ident=t['ID']
    assert ident==r['ID'] and ident not in seen
    assert (t['Prvi prolaz s'],t['Ponavljanje s'])==(r['Prvi prolaz s'],r['Prijedlog ponavljanja s'])
    seen.add(ident)
    exam=items[ident]
    times[exam]+=1
    doubts[exam]+=int(t['Status']=='Dvojba')
    matched[exam]+=int(r['Signal']=='Podudaranje')
for ident,exam in items.items():
    if status.get(ident)=='Potvrđeno':
        verified[exam]+=1
    elif ident in status:
        unresolved[exam]+=1
    elif ident not in seen:
        pending[exam]+=1
counts=[total,times,matched,doubts,verified,unresolved,pending]
def order(exam):
    _,level,year,period=exam.split('-')
    return year,period,level
with (root/folder/'Po-rokovima.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['Ispit','Čestica','S vremenima','Podudaranje zvuka','Dvojbe u bilješkama','Potvrđene prosudbe','Ostale prosudbe','Bez vremena i prosudbe'])
    for exam in sorted(total,key=order):
        writer.writerow([exam,*[c[exam] for c in counts]])
print(len(total),[sum(c.values()) for c in counts])
