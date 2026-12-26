"""Sažetak pregleda i popis otvorenih stavki po predmetu.

python alati/pregled_sazetak.py ETI Etika "dodatna napomena"
"""
import csv,sys,pathlib,collections
root=pathlib.Path(__file__).resolve().parents[1]
def readme(subject,title,extra=''):
    R=lambda f:list(csv.DictReader(open(root/f,encoding='utf-8-sig',newline='')))
    r=[x for x in R('rokovi-obradeni/Prosudbe.csv') if x['ID'].startswith(subject+'-')]
    if not r:
        return
    c=collections.Counter(x['Status'] for x in r)
    L=[f'# {title} · sadržajna provjera knjižica','',f'Pregledano je {len(r)} zapisa iz {len({x["Ispit"] for x in r})} knjižica ili razinskih rokova uz knjižicu, ključ i katalog za 2027. Pregled su izradili modeli prema službenim izvorima i nije zamjena za potvrdu predmetnoga stručnjaka.','','| Odluka | Zapisa |','|---|---:|']
    L+=[f'| {k} | {v} |' for k,v in c.most_common()]
    L+=['','[Prosudbe prema ID-u](../../../rokovi-obradeni/Prosudbe.csv) čuvaju ishod, poglavlje, stranice i otiske izvora. Djelomična veza pokriva samo dio današnjega zahtjeva. Povijesna iznimka ima ključ, ali nema odgovarajući ishod u katalogu za 2027.','']
    if extra:L+=[extra,'']
    o=[x for x in r if x['Status']=='Otvoreno']
    if o:
        L+=['## Otvorene stavke','','Ne bodovati automatski i ne preuzimati u vježbe bez odluke predmetnoga stručnjaka.','','| ID | Knjižica, str. | Ključ, str. | Razlog |','|---|---:|---:|---|']
        L+=[f"| {x['ID']} | {x['Od stranice']} | {x['Stranica ključa'] or '—'} | {x['Obrazloženje'].replace('|','/')} |" for x in o]
    (root/'analiza'/subject/'pregled/README.md').write_text('\n'.join(L).rstrip()+'\n',encoding='utf-8')
if __name__=='__main__':readme(*sys.argv[1:])
