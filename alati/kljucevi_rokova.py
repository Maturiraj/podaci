"""Pridruži indeksiranim knjižicama kandidate iz istog paketa bez objave odgovora."""
import csv
from collections import Counter,defaultdict
import re
import unicodedata
from napredak import rows,root

dest=root/'rokovi-obradeni'
def books():
    for r in rows(dest/'MAT/Rokovi.csv'):
        yield 'MAT-'+r['Razina'],r['ID roka'],r['Paket'],r['SHA-256']
    for group in ('ENG','Jezici','Dodatni','Izborni','Ostali'):
        for r in rows(dest/group/'Cestice.csv'):
            edition=r.get('Razinski rok') or r.get('Izdanje') or r.get('Knjižica ID') or r['Rok']
            yield r.get('Plan') or r['Predmet'],edition,r['Paket'],r['SHA256']
    for r in rows('analiza/HRV/Izbor.csv'):
        if r['Uloga']=='test':
            yield 'HRV',r['Ispit'],r['Paket'],r['SHA256']

def classify(r):
    name=unicodedata.normalize('NFKD',r['Datoteka'].split('/')[-1].lower()).encode('ascii','ignore').decode()
    name=re.sub('[^a-z0-9]+',' ',name)
    if re.search('prag|odluk|praz|neispunj|koncept|prijepis|transkri|prilagodb',name):
        return
    if re.search('ocitovanje|obrazloz',name):
        return 'Očitovanje ili obrazloženja'
    if re.search('bodovanj|bodovna shema',name):
        return 'Shema bodovanja'
    if re.search('esejski zadatak',name):
        return
    if re.search('kljuc|rjesenj|rjesenim|tocnim odgovor|resenj|soluzion|megold|spravn|klic',name):
        return 'Ključ ili rješenja po nazivu'
    if re.search('ispunjen|popunjen|s[a]? odgovorima',name):
        return 'Mogući označeni list'
    if re.search('list.*odg|\\blo [12]\\b',name):
        return 'Provjeriti list, moguć prazan obrazac'
    if r['Procjena vrste']=='Ključ ili rješenja':
        return 'Provjeriti klasifikaciju'

def main():
    lookup=defaultdict(list)
    index={}
    for r in rows('podaci/PDF.csv'):
        index[r['Paket'],r['SHA256']]=r['Datoteka']
        if kind:=classify(r):
            lookup[r['Paket']].append((kind,r['SHA256'],r['Datoteka']))
    urls={r['ID']:r['URL'] for r in rows('podaci/Paketi.csv')}
    writing={r['SHA256'] for r in rows(dest/'Ostali/Cestice.csv') if r['Oblik']=='Pisanje'}
    data=[]
    counts=Counter()
    for plan,edition,pack,digest in sorted(set(books())):
        matches=sorted(set(x for x in lookup[pack] if x[1]!=digest))
        if not matches:
            matches=[('Pisanje bez zasebnog ključa' if digest in writing else 'Nema kandidata u istom paketu','','')]
        counts[matches[0][0]]+=1
        for kind,h,name in matches:
            data.append([plan,edition,pack,digest,index[pack,digest],kind,h,name,urls[pack]])
    assert len(set(r[0] for r in data))==35
    with (dest/'Kandidati-kljuceva.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Plan','Ispit ili knjižica','Paket','SHA256 ispita','Datoteka','Signal','SHA256 kandidata','Kandidat','NCVVO'])
        w.writerows(data)
    print(sum(counts.values()),counts)
if __name__=='__main__':
    main()
