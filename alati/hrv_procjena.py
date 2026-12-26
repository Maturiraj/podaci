"""Drugi pregled srodnih pitanja prema str. 17 kataloga. Izvornici ostaju lokalni."""
import csv, re, fitz
from functools import cache
from hashlib import sha256
from napredak import rows,root

# Urednička odluka za pojedine čestice. Ne proširuj je na nove rokove po sličnosti.
groups=[
('018','2015-IIB-77 2024-I-25 2024-I-29 2024-II-24 2024-II-27 2025-I-22 2026-I-24 2026-II-25','Prepoznati stil, odstupanje ili obilježje vrste. Ne traži se procjena primjerenosti izbora publici.'),
('018','2018-IA-28 2018-IB-30 2018-IIA-29 2023-I-30 2023-II-26 2025-I-27 2026-I-27 2026-I-30','Pronaći izraz, postupak ili odgovarajući opis. Učinak na ostvarenje namjene nije predmet samostalne procjene.'),
('018','2019-IIA-29 2022-IIA-23 2023-I-29 2023-II-27 2025-II-27','Protumačiti značenje ili učinak stilskog izbora. Ponuđene mogućnosti traže zaključak o postupku, bez vrednovanja njegove uspješnosti.'),
('019','2021-IIA-29 2025-II-29 2026-I-25 2026-II-29','Prepoznati organizacijsko obilježje, dio teksta ili njegov sadržaj. Ne prosuđuje se prikladnost takvog ustroja za namjenu.'),
('019','2023-II-29 2025-II-26','Odrediti funkciju dijela teksta. Zadatak ne traži vrednovanje toga koliko raspored ili povezanost dijelova pomažu ostvarenju namjene.'),
('020','2020-IIA-30 2022-IIB-24 2023-I-25 2023-II-25 2025-II-30','Izdvojiti primjer, činjenicu ili stav bez provjere izvora i opravdanosti tvrdnje.'),
('020','2022-IA-15','Pitanje o postupku koji stvara dojam vjerodostojnosti u književnom prikazu. Ne provjerava pouzdanost obavijesnog izvora.'),
('020','2024-I-30','Treba prepoznati obilježje koje pridonosi objektivnosti izlaganja. To ne potvrđuje točnost tvrdnje ili vjerodostojnost izvora.'),
]

@cache
def pages(h):
    p=root.parent/'izvori-skripti'/'objekti'/h[:2]/h
    data=p.read_bytes()
    assert sha256(data).hexdigest()==h
    with fitz.open(stream=data,filetype='pdf') as pdf:
        return [' '.join(page.get_text().split()) for page in pdf]

def main():
    directory='rokovi-obradeni/HRV/'
    items={r['ID']:r for r in rows(directory+'Provjerene-veze.csv')}
    data=[]
    for code,ids,note in groups:
        for ident in ids.split():
            r=items[ident]
            h=r['Knjižica SHA256']
            k=r['Ključ SHA256']
            text=pages(h)[int(r['Do stranice'])-1]
            assert re.search(r'\b'+ident.split('-')[-1]+r'\.\s*.*?\s*A\.',text),ident
            assert 1<=int(r['Stranica ključa'])<=len(pages(k))
            data.append([ident,r['Ishod'],'HRV-17-'+code,note,r['Od stranice'],r['Do stranice'],h,r['Stranica ključa'],k,r['NCVVO']])
    assert len({r[0] for r in data})==len(data)==34
    with (root/directory/'Procjena-teksta.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Zadržan ishod','Razmotren nepotvrđen ishod','Razlog','Od stranice','Do stranice','Knjižica SHA256','Stranica ključa','Ključ SHA256','NCVVO'])
        w.writerows(sorted(data))
if __name__=='__main__':
    main()
