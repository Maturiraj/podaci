"""Ne prenosi iznimku na druge inačice. Povezivanje po ID-u nije pravilo za automatsko bodovanje."""
import csv
import fitz
import hashlib
import re
from napredak import rows,root

# Otisak, cilj u indeksu, primjenjivost i vrsta odluke. Više ciljeva razdvojeno je zarezom.
notes="""629531023e2a MAT-B-2025-I-27 Bod svima zbog neprecizne formulacije
0b79b4e44560 MAT-A-2023-I-20 Bod svima zbog mjernih jedinica
64b6043d89ee PIG-2023-I-P32 Bod svima zbog formulacije
0f757205aa80 SPA-A-2021-I-R34 Bod svima
b44a4ec785b3 BIO-2021-I-K2-P52.1 Posebna prilagodba tiska 14 i A3 28. Provjeriti primjenu na prilagođenoj inačici
b33c07a40a97 ENG-B-2020-I-R15 Samo odobrena prilagodba tiska 14 pt, istaknutih riječi i proreda 1,5. Dodatna priznata mogućnost
166f42d52b07 TAL-A-2020-I-R13 Bod svima u čitanju
d095e87f1c56 MAG-2020-I-38,MAG-2020-I-55 Po bod svima za svaki od dva zadatka
8b05a14e0b5a LAT-B-2020-I-30 Bod svima
06dd62168449 ITA-2018-I-A-33 Bod svima na povijesnoj višoj razini materinskog jezika
a73466ecbe3e BIO-2018-I-K2-P55.2 Bod svima za podzadatak izvan kataloga
5acc599fd614 FIZ-2018-I-K1-P6 Priznata dva odgovora. Ne dodijeliti bod svima
8c5056ee3b71 KEM-2018-I-K1-P14 Bod svima u prvoj knjižici
32e58ff42d7f GEO-2017-I Ispravak ključa. Usporediti verzije prije odabira ključa
e4afd8ef9d81 MAT-B-2014-II-23.1 Samo prilagodba tiska 14 pt
a307068c3eb4 ENG-A-2014-I Samo jedna ispitna prostorija. Ne prenositi dodatne bodove na simulaciju
27dd1a9ba610 FRA-A-2014-I-L21 Bod svima u slušanju, skupina 4
e44945155c30 KEM-2014-I-K1-P21 Bod svima
b6d7b4159c67 MAT-B-2014-I-19 Samo talijanski prijevod
32af092cbe52 ENG-A-2013-I-L25 Bod svima u slušanju, skupina 4
b12f9d1692a4 KEM-2013-I-K1-P9 Bod svima
b3dfbd8f0ab7 LAT-A-2012-I-7 Dva boda svima
7166bace899a LAT-A-2012-I-58 Bod svima
235bb90c4a17 GEO-2012-I-K1-P28.4 Bod svima samo za 28.4. Prva knjižica, četvrti par
f1add660cd9d INF-2012-I-P1 Bod svima
34be36bc38a6 KEM-2012-I-K2-P3.4 Samo talijanska manjina, druga knjižica
fab485971144 KEM-2012-I-K1-P14,KEM-2012-I-K1-P16 Po bod svima za svaki od dva zadatka prve knjižice
807a0581dc25 POV-2012-I-P13 Bod svima
47c158ee285d KEM-2011-II-K1-P7 Bod svima u prvoj knjižici
ca33fcee5e52 ENG-B-2011-I-R7 Bod svima u travanjskom paketu, skupina 2
8bde36f47ef9 POV-2011-I-P33 Bod svima"""

def generate():
    data={s[0]:(s[1].split(','),s[2]) for s in (line.split(' ',2) for line in notes.splitlines())}
    credits=list(rows('analiza/HRV/pregled/Bodovi.csv'))
    packets={r['ID']:r for r in rows('podaci/Paketi.csv')}
    index={}
    dest=root/'rokovi-obradeni'
    for folder in ['MAT','ENG','Izborni','Dodatni','Jezici','Ostali']:
        file='Zadatci.csv' if folder=='MAT' else 'Cestice.csv'
        for r in rows(dest/folder/file):
            index[r.get('Čestica',r.get('ID'))]=r
    for sub in rows(dest/'Povezivanje.csv'):
        if sub['Status']=='Pregledana numeracija':
            index[sub['Podzadatak']]=index[sub['Roditeljska čestica']]
    math={r['ID roka']:r for r in rows(dest/'MAT/Rokovi.csv')}
    inspected={
        'POV-2011-I-P33':('5647574d','33. Koji niz određuje točan kronološki slijed događaja iz doba reformacije','POV-15-001','POV-15','Odluka za pitanje 33. Usporedba vremenskih odrednica služi samo vježbi.'),
        'POV-2012-I-P13':('273fb3c3','13. Koji je hrvatski ban posebnim zakonom potvrdio županijsku podjelu','POV-18-001','POV-21','Sken odluke na stranici 1 navodi neispravan ključ. Veza s kartom ostaje nastavna.'),
        'BIO-2018-I-K2-P55.2':('c2b54937','55.2. Kako se naziva i kojim je brojem','','','Bod priznat svima. Podzadatak nije bio u skladu s tadašnjim katalogom. Ne izvoditi vezu s današnjim ishodom iz odluke.'),
        'GEO-2012-I-K1-P28.4':('fb163505','pridružite mora','GEO-14-013','GEO-09','Dijelovi svjetskoga mora. Četvrta luka zasebna je čestica.'),
        'MAT-A-2023-I-20':('cadb0a75','volumen tijela koje nastaje rotacijom','MAT-A-13-010','MAT-A P11','Rotacijom nastaje valjak. Ponuđene jedinice označuju površinu, a traži se volumen.'),
        'MAT-B-2025-I-27':('a1fc8faa','upisana je kružnica','MAT-B-10-008','MAT-B P13','Podatci su geometrijski nemogući. Površina trokuta manja je od površine kruga koji bi trebao sadržavati.'),
        'PIG-2023-I-P32':('94a7d765','ured Vlade Republike Hrvatske','PIG-09-015','PIG-16','Djelomično. Netočna institucionalna pripadnost u pitanju. U nastavi razlikovati uloge institucija i odgovornost za suzbijanje korupcije.'),
    }
    out=[]
    seen=set()
    for doc in rows('podaci/PDF.csv'):
        name=doc['Datoteka']
        if not re.search('prizna|odluk|pogre|isprav|poništ|ponist|obavijes',name,re.I) or re.search('prag|bodovn|minimal|ocjen',name,re.I):
            continue
        pack=doc['Paket']
        sha=doc['SHA256']
        file=root.parent/'izvori-skripti'/'objekti'/sha[:2]/sha
        assert hashlib.sha256(file.read_bytes()).hexdigest()==sha
        awards=[r['ID'] for r in credits if r['SHA256']==sha and r['Paket']==pack]
        if awards:
            ids,comment=awards,'Bod svima prema odluci NCVVO-a'
            status='Provjereno u Hrvatskom'
        else:
            ids,comment=data.get(sha[:12],([''],'Pregledati dokument'))
            seen.add(sha[:12])
            status='Prijedlog veze prema oznaci'
        for code in ids:
            row=index.get(code)
            result=status
            if not awards and not row:
                result='Cijela inačica ili nerazriješena oznaka'
            elif row and row.get('Paket') and row['Paket']!=pack:
                result='Provjeriti različite pakete'
            proof=['']*6
            if code in inspected:
                prefix,phrase,outcome,chapter,note=inspected[code]
                book=math[row['ID roka']] if 'ID roka' in row else row
                digest=book.get('SHA-256',book.get('SHA256'))
                if outcome:
                    plan=outcome.rsplit('-',2)[0]
                    requirement,=[x for x in rows(dest/'Skripte'/(plan+'.csv')) if x['ID']==outcome]
                    assert chapter in requirement['Poglavlja']
                else:
                    assert not chapter and code=='BIO-2018-I-K2-P55.2' and comment.startswith('Bod svima')
                    with fitz.open(file) as decision:
                        text=' '.join(decision[0].get_text().split())
                        assert '55.2. svim pristupnicima' in text and '55.2. nije u skladu' in text
                page=int(row['PDF stranica'])
                path=root.parent/'izvori-skripti'/'objekti'/digest[:2]/digest
                assert digest.startswith(prefix) and hashlib.sha256(path.read_bytes()).hexdigest()==digest
                with fitz.open(path) as pdf:
                    assert phrase in ' '.join(pdf[page-1].get_text().split())
                assert packets[book['Paket']]['Objava']==packets[pack]['Objava']
                result='Provjerena odluka i knjižica'
                proof=[outcome,chapter,note,digest,page,packets[book['Paket']]['URL']]
            out.append([code,result,comment,pack,name,sha,packets[pack]['URL'],packets[pack]['Objava'],*proof])
    assert not set(data)-seen,set(data)-seen
    with (dest/'Odluke-bodovanje.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID ili kandidat','Provjera','Opseg odluke','Paket','Datoteka','SHA256','NCVVO','Objava','Ishod','Poglavlje','Prosudba','Knjižica SHA256','PDF stranica','Knjižica URL'])
        w.writerows(sorted(out))
    print(len(out),'redaka iz',len(set(x[5] for x in out)),'dokumenata')
if __name__=='__main__':
    generate()
