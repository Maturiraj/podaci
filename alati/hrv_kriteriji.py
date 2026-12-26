"""Odvojeni trag kriterija pisanja. Ne mijenja oznake uputa za pisanje."""
import csv
from hashlib import sha256
import fitz
from napredak import root, rows

folder='rokovi-obradeni/HRV/'
requirements={
 'HRV-20-006':('H28','važne pojedinosti kojima se podupiru osnovne misli. Ne navode se suvišne pojedinosti.', 'Izbor pojedinosti za sažetak prema važnosti za osnovne misli'),
 'HRV-21-007':('H27','Raspon rječnika širok je i primjeren stilu školskoga eseja.', 'Raspon i stilska primjerenost rječnika u eseju'),
 'HRV-21-008':('H27','Dosljedno se i točno upotrebljavaju književnopovijesni i književnoteorijski pojmovi.', 'Točna uporaba stručnih pojmova u tumačenju djela'),
}

def main():
    scales={(int(r['Matura']),r['Poglavlje']):r for r in rows(folder+'Ljestvice.csv') if int(r['Matura'])>=2023}
    lessons={r['ID']:r['Ruta PR 15'] for r in rows(folder+'Ishodi-aplikacija.csv')}
    tasks={r['ID']:r for r in rows(folder+'Aktivne-veze.csv')}
    result=[]
    for year in range(2023,2028):
        data=(root.parent/f'izvori-skripti/katalozi/HRV-{year}.pdf').read_bytes()
        digest=sha256(data).hexdigest()
        with fitz.open(stream=data,filetype='pdf') as doc:
            pages=[' '.join(p.get_text().split()) for p in doc]
        for code,(chapter,pattern,why) in requirements.items():
            entry=scales[year,chapter]
            assert digest==entry['SHA256']
            page,=[i for i,s in enumerate(pages,1) if pattern in s]
            url=entry['NCVVO'].split('#')[0]+'#page='+str(page)
            for term in (['I','II'] if year<2027 else ['']):
                question=f"{year}-{term}-"+('S1' if chapter=='H28' else 'E1') if term else ''
                if term:
                    assert tasks[question]['Poglavlje pitanja']==chapter
                    assert tasks[question]['Tip']==('Sažetak' if chapter=='H28' else 'Esej')
                result.append([year,question,code,why,lessons[code],entry['Tablica'],page,url,digest])
    assert len(result)==27
    with (root/folder/'Kriteriji-pisanja.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Godina','Povijesni zadatak','Ishod','Veza s kriterijem','Vježba','Tablica','PDF stranica','NCVVO','SHA256'])
        w.writerows(result)
if __name__=='__main__':
    main()
