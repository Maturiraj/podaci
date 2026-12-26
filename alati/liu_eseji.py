"""Pregled uputa za pisanje i crtanje u ranijem obliku druge knjižice."""
import csv,hashlib,re
import fitz
from napredak import root,rows
from povezivanje_podzadatci import texts
from prosudbe import dest
folder=root/'analiza/LIU'
def main():
    catalog=root.parent/'izvori-skripti/katalozi/LIU-2027.pdf'
    assert hashlib.sha256(catalog.read_bytes()).hexdigest()=='511fbbb9ba16c0b2123317e3b8b05022e39e5acd2e384947105eca69f3891f2e'
    with fitz.open(catalog) as doc:
        listing='\n'.join(p.get_text() for p in doc)
    listing=listing.rsplit('POPIS LIKOVNIH PRIMJERA',1)[1].split('3. STRUKTURA ISPITA')[0]
    assert [int(n) for n in re.findall(r'(?m)^\s*(\d+)\.\s',listing)]==list(range(1,31))
    source={r['Čestica']:r for r in rows(dest/'Dodatni/Cestice.csv') if r['Predmet']=='LIU' and r['Vrsta']=='esej'}
    available={r['ID'] for r in rows(dest/'Skripte/LIU.csv')}
    data=(folder/'razrada/Eseji.txt').read_text().splitlines()
    result=[]
    assert len(data)==5*len(source)==50
    for i in range(0,len(data),5):
        exam,end,keyrange=data[i].split()
        book=f'LIU-{exam}-K2'
        pid=book+'-E1'
        src=source.pop(pid)
        file=folder/f'pregled/Kontekst-{book}.csv'
        with file.open(encoding='utf-8-sig') as f:
            parent,=csv.DictReader(f,delimiter=';')
        h=parent['Ključ SHA256']
        assert parent['ID']==pid and parent['Do stranice']==end
        assert parent['Stranica ključa']==keyrange.split('-')[0] and int(keyrange.split('-')[-1])<=len(texts(h))
        pages=texts(src['SHA256'])
        assert 'Esej' in pages[3]
        codes=set()
        chapters=set()
        for g in range(1,5):
            parts=data[i+g].split('|')
            assert len(parts)==5
            for n,entry in enumerate(parts,1):
                ch,note=entry.split(' ',1)
                chapter=f'LIU-{int(ch):02}'
                arch=exam in ('2010-II','2011-II','2012-I','2014-I')
                code={'3':'10-002','8':'10-003','10':'11-002','11':'11-001','14':'11-005','15':'12-001','16':'12-002','25':'11-007' if arch else '10-008'}.get(ch,'11-001' if arch else '10-001')
                code='LIU-'+code
                assert code in available
                pos=int(end)-int(g==1 and exam.startswith('2011'))
                if exam[:4]>='2012':
                    assert f'{g}.{n}.' in pages[pos-1],(exam,g,n)
                state='Izvan popisa u 2.2.' if ch=='25' else 'Prijedlog veze'
                if ch=='25':
                    chapter=code=''
                if ch!='25':
                    codes.add(code)
                    chapters.add(chapter)
                result.append([f'{pid}.{g}.{n}',note,pos,chapter,code,state,keyrange,'Rukopisni primjer' if exam in ('2011-I','2012-I','2012-II') else 'Ključ',src['SHA256'],h,src['NCVVO']])
        for col,values in [('Ishod',codes),('Plan',chapters)]:
            assert set(parent[col].split('|'))==values
    assert not source and len(result)==200
    with (folder/'Eseji.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Vještina ili podatak','Stranica upute','Plan','Prijedlog ishoda','Provjera','Raspon ključa za esej','Izvor provjere','Knjižica SHA256','Ključ SHA256','NCVVO'])
        w.writerows(result)
    print(len(result),'uputa u deset eseja LIU')
if __name__=='__main__':
    main()
