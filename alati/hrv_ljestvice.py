"""Provjeri izdanje i razlike ljestvica od 2016. do 2027. bez objave teksta kataloga."""
from pathlib import Path
import argparse
import hashlib
import csv
import fitz
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = {
    2023: 'e03f97d1bd9bba27619493b22beb542085d1390efc5851deba738a12dc0064a4',
    2024: 'e00102b865555920cbad922ca57570f98fc8e96201c2dc325aa1a8a1e122b4d9',
    2025: 'd5ad3f108cab33e437a2672eec498360679b52f3c871b14da5c6b4fdd6880f4b',
    2026: '1e233a3df6994faee2937fc88ec3e3991ce18c1b9e898d74c38a40642033791e',
    2027: 'ae52258eec7958fb81f2ea59fae7e198dcb56f48cbc1ffcb8960583c3232754b'
}

OLD = {
    2016: ('https://www.ncvvo.hr/wp-content/uploads/2015/08/HRVATSKI-2016.pdf', '002cf40f0214fdc56e30709cdf4812f125426e419f5cefa2135f882a2dffe9cc'),
    2017: ('https://www.ncvvo.hr/wp-content/uploads/2016/09/HRVATSKI-20171.pdf', 'aaf162aa535185d4a053907196d8a7f7e6e729c661052910ea408adbd222d39c'),
    2018: ('https://www.ncvvo.hr/wp-content/uploads/2017/10/HRVATSKI-2018.pdf', 'e97e389107aa53e342057cd2a55ed6272aef1f7722d4c30a63465e8cfc6370c1'),
    2019: ('https://www.ncvvo.hr/wp-content/uploads/2018/10/HRVATSKI-2019.pdf', 'cf0359e6ac9a8bc33d238dac77b85bac826d093b4206d8b4d25e4f21efd5925a'),
    2020: ('https://www.ncvvo.hr/wp-content/uploads/2019/10/HRVATSKI-2020_IZMJENE-I-DOPUNE.pdf', 'f409e678a44cfca3848a452795c2c51c37e76dadc28a187db2670912e38351ff'),
    2021: ('https://www.ncvvo.hr/wp-content/uploads/2020/09/HRVATSKI-2021a.pdf', '0d136d933b80eeb94cd3ed0422fd5019639b45fbe4ded3bf31c975b7e78f7d99'),
    2022: ('https://www.ncvvo.hr/wp-content/uploads/2021/09/HRV2022a.pdf', 'eee74d29d7ec1d7e60d92ce22ded7052d0e2619480a7b21fc6e9997be6eab400'),
}

def extract(year, path):
    suffix={2023:'a',2024:'_novo'}.get(year,'')
    url=f'https://www.ncvvo.hr/wp-content/uploads/{year-1}/09/HRV-{year}{suffix}.pdf'
    if year in OLD:
        url=OLD[year][0]
    if path.exists():
        data=path.read_bytes()
    else:
        with urllib.request.urlopen(url,timeout=45) as response:
            data=response.read()
    digest=hashlib.sha256(data).hexdigest()
    if digest!=(OLD[year][1] if year in OLD else EDITIONS[year]):
        raise ValueError(f'HRV {year} izmijenjen. Ponovno pregledati ljestvice.')
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    with fitz.open(stream=data,filetype='pdf') as doc:
        if year in OLD:
            return url,digest,[' '.join(p.get_text().split()) for p in doc]
        pages=[' '.join(doc[i].get_text().split()) for i in (range(22,27) if year>=2026 else range(24,29))]
    for i,words in enumerate([('200 – 250','18 bodova'),('Tablica 10.',),('440 riječi','30 bodova'),('Tablica 11.',),('10 %',)]):
        assert all(w in pages[i] for w in words), (year,i)
    assert ('nejasna ili izostaje' in pages[3]) == (year==2027)
    assert all(('barem jedan bod u sastavnici' in pages[i])==(year>=2025) for i in [2,4])
    return url, digest

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--katalozi',type=Path,default=ROOT.parent/'izvori-skripti'/'katalozi')
    args=parser.parse_args()
    output=ROOT/'rokovi-obradeni'/'HRV'/'Ljestvice.csv'
    data=[]
    for year in OLD:
        url,digest,pages=extract(year,args.katalozi/f'HRV-{year}.pdf')
        tables=[i for i,t in enumerate(pages) if 'UKUPNO 40 100' in t]
        assert len(tables)==2
        for n,level,size,minimum,table in zip(tables,'AB',[400,350],[360,315],[7,14] if year==2022 else [3,6]):
            assert all(item in pages[n] for item in [f'Tablica {table}.','50 %','15 %','35 %'])
            assert '10 %' in pages[n]+pages[n+1]
            assert str(size)+' riječi' in ' '.join(pages[max(0,n-14):n+2])
            data.append([year,'H27',table,'najmanje '+str(size),'najmanje '+str(minimum),'20 + 6 + 14 = 40',
                'Poznavanje i razumijevanje teksta, povezanost i uporaba hrvatskoga standardnog jezika. Povijesni format eseja.',
                url+f'#page={n+1}',digest,level])
    for year in EDITIONS:
        url,digest=extract(year,args.katalozi/f'HRV-{year}.pdf')
        offset=0 if year>=2026 else 2
        old='Odgovoriti na zadane smjernice. '
        data.append([year,'H28','10','200–250','180–275','3 × 3 × 2 = 18',('Sadržaj najmanje 1. ' if year>=2025 else old)+'Sačuvati odnose među mislima i pojedinostima. Pisati svojim riječima, bez dodavanja svojega stava.',url+f'#page={23+offset}',digest,'jedinstvena'])
        changes=('Središnja tvrdnja povezuje odrednice djela s pitanjem. Bodovanje argumentacije ističe važnost ulomka za djelo.' if year<2027 else
                 'Iznimno su moguća 2 boda za nejasnu ili izostavljenu tvrdnju ako je razrada u cijelosti usmjerena na pitanje. U argumentaciji vrednovati književnopovijesni kontekst i ulogu ulomka.')
        data.append([year,'H27','11','najmanje 440','najmanje 396','5 × 3 × 2 = 30',('Središnja tvrdnja najmanje 1. ' if year>=2025 else old)+changes,url+f'#page={25+offset}',digest,'jedinstvena'])
    with output.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Matura','Poglavlje','Tablica','Zadani broj riječi','Uz dopušteno odstupanje','Bodovanje','Uvjet i napomena','NCVVO','SHA256','Razina'])
        writer.writerows(data)

if __name__=='__main__':
    main()
