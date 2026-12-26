"""Primijeni pojedinačne prosudbe na radnu matricu bez gubitka starijih prijedloga."""
import csv
from pathlib import Path
from napredak import rows, root

def index(path):
    data = list(rows(path))
    keyed = {x['ID']:x for x in data}
    assert len(keyed)==len(data)
    return keyed

def main():
    hr='analiza/HRV/'
    out='rokovi-obradeni/HRV/'
    matrix=index(hr+'Radna-matrica.csv')
    questions=index(hr+'Pitanja.csv')
    outcomes=index(hr+'Katalog.csv')
    chapters={r['Poglavlje'] for r in rows(hr+'Plan.csv')}
    lessons=index(hr+'skripta/Matrica.csv')
    keys=index(out+'Provjera-ključeva.csv')
    seen=set()
    result=[]
    with (root/hr/'pregled/Kontekst.csv').open(encoding='utf-8-sig',newline='') as f:
        for record in csv.DictReader(f,delimiter=';'):
            q=record['ID']
            assert q not in seen and record['Obrazloženje']
            seen.add(q)
            m=matrix[q]
            source=questions[q]
            k=keys[q]
            code,chapter=record['Ishod'],record['Plan']
            codes=code.split('|')
            assert chapter in chapters and all(c in outcomes for c in codes)
            assert int(record['Od stranice'])<=int(source['PDF stranica'])<=int(record['Do stranice'])
            writing=source['Tip'] in ('Esej','Sažetak')
            if writing:
                assert k['Nalaz']=='Vrednuje se ljestvicom'
                assert all(chapter==outcomes[c]['Plan'] for c in codes)
            else:
                assert k['Nalaz']=='Podudara se s postojećim zapisom' and k['SHA-256'] in source['Izvor ključa']
            previous=(m['Prijedlog ishoda'],m['Plan pitanja'])
            change='Potvrđeno' if previous==(code,chapter) else 'Ispravak'
            if writing:
                change='Zahtjevi iz upute · provjeriti ljestvicu'
            if record['Obrazloženje'].startswith('Djelomično.'):
                change='Povijesna razlika · djelomično'
            result.append([q,*previous,code,chapter,change,record['Obrazloženje'],'|'.join(lessons[c]['Mjesto'] for c in codes),
                           source['SHA256'],record['Od stranice'],record['Do stranice'],k['SHA-256'],k['PDF stranica ključa'],source['URL paketa']])
    with (root/out/'Provjerene-veze.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['ID','Raniji ishod','Raniji plan','Ishod','Plan','Odluka','Obrazloženje','Vježba','Knjižica SHA256','Od stranice','Do stranice','Ključ SHA256','Stranica ključa','NCVVO'])
        writer.writerows(result)
    print(len(result),'prosudbi,',sum(x[5]=='Ispravak' for x in result),'izmjena')
if __name__=='__main__':
    main()
