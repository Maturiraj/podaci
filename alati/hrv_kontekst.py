"""Primijeni pojedinačne prosudbe na radnu matricu bez gubitka starijih prijedloga."""
import csv
from pathlib import Path
from napredak import rows, root

def index(path):
    data = list(rows(path))
    keyed = {x['ID']:x for x in data}
    assert len(keyed)==len(data)
    return keyed

def decisions(path):
    for file in sorted(path.glob('Kontekst*.csv')):
        with file.open(encoding='utf-8-sig', newline='') as f:
            yield from csv.DictReader(f,delimiter=';')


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
    scales={(r['Matura'],r['Poglavlje'],r['Razina']):r for r in rows(out+'Ljestvice.csv')}
    scans=index(hr+'pregled/Kljucevi-2023.csv')
    for record in decisions(root/hr/'pregled'):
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
        keypage=k['PDF stranica ključa']
        if writing:
            assert k['Nalaz']=='Vrednuje se ljestvicom'
            assert all(chapter==outcomes[c]['Plan'] for c in codes)
        elif q in scans:
            assert q.startswith('2023-') and scans[q]['Status']=='Potvrđeno' and k['SHA-256']
            keypage=scans[q]['Stranica']
            assert keypage in ('1','2','3')
        elif k['Nalaz']=='Arhivski ključ označava izuzimanje ili crtice':
            assert q.startswith(('2020-IA-', '2020-IB-')) and source['Tip']=='Izbor' and k['SHA-256'] in source['Izvor ključa'],(q,k['Nalaz'])
        elif k['Nalaz']=='Izdvojeno iz arhivskog ključa':
            assert k['SHA-256'] and keypage and not source['Ključ']
        else:
            assert k['Nalaz']=='Podudara se s postojećim zapisom' and k['SHA-256'] in source['Izvor ključa'],(q,k['Nalaz'])
        previous=(m['Prijedlog ishoda'],m['Plan pitanja'])
        change='Potvrđeno' if previous==(code,chapter) else 'Ispravak'
        level=source['Ispit'][-1] if int(q[:4])<=2022 else 'jedinstvena'
        scale=scales.get((q[:4],chapter,level)) if writing else None
        if writing:
            change='Zahtjevi iz upute · povijesna ljestvica' if scale else 'Zahtjevi iz upute · provjeriti ljestvicu'
        if record['Obrazloženje'].startswith('Djelomično.'):
            change='Povijesna razlika · djelomično'
        if 'crtice' in k['Nalaz']:
            change='Samo vježba · crtice u ključu'
        result.append([q,*previous,code,chapter,change,record['Obrazloženje'],'|'.join(lessons[c]['Mjesto'] for c in codes),
                       source['SHA256'],record['Od stranice'],record['Do stranice'],k['SHA-256'],keypage,source['URL paketa'],scale['NCVVO'] if scale else ''])
    for edition in {questions[q]['Ispit'] for q in seen}:
        expected={q for q in matrix if questions[q]['Ispit']==edition}
        assert expected <= seen,(edition,expected-seen)
    with (root/out/'Provjerene-veze.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['ID','Raniji ishod','Raniji plan','Ishod','Plan','Odluka','Obrazloženje','Vježba','Knjižica SHA256','Od stranice','Do stranice','Ključ SHA256','Stranica ključa','NCVVO','Ljestvica pisanja'])
        writer.writerows(result)
    print(len(result),'prosudbi,',sum(x[5]=='Ispravak' for x in result),'izmjena')
if __name__=='__main__':
    main()
