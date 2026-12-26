"""Odvoji ključ s razradom bodovanja od lista za upis bodova."""
from collections import Counter
import csv
from napredak import rows,root
from prosudbe import pages

detailed='a2dff0a155fbdcef9c504ca39e3b79d4180084958150d8373b524f4db27d29f2'
missing={'FIL-2012-II-K2-E1'} | {f'FIL-{y}-{r}-K2-E1' for y in (2013,2014) for r in ('I','II')}

def main():
    result=[]
    for r in rows('rokovi-obradeni/Prosudbe.csv'):
        k=r['ID']
        if not (k.startswith('FIL-') and k.endswith('-E1')):
            continue
        assert r['Status']=='Pisanje' and r['Sastavnica']=='Pisanje'
        h=r['Ključ SHA256']
        start=r['Stranica ključa']
        if k in missing:
            assert not h and not start,k
            status='Bez priloga za esej u paketu'
        elif k=='FIL-2011-II-K2-E1':
            assert h==detailed and pages(h)==4 and start=='1'
            start='1–4'
            status='Razrađeni kriteriji teme'
        else:
            assert h and start and h!=detailed and 'obraz' in r['Obrazloženje'].lower(),k
            status='Obrazac bez punih opisivača'
        result.append([k,status,r['Od stranice'],r['Do stranice'],start,r['Izvor SHA256'],h,r['NCVVO']])
    assert len(result)==34 and len({r[0] for r in result})==34
    with (root/'analiza/FIL/Eseji.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Dokaz o bodovanju','Od stranice','Do stranice','Stranice dokaza ili prvi obrazac','Knjižica SHA256','Dokaz SHA256','NCVVO'])
        w.writerows(result)
    print(Counter(r[1] for r in result))

if __name__=='__main__':
    main()
