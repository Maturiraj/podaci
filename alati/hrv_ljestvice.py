"""Provjeri izdanje i razlike ljestvica od 2023. do 2027. bez objave teksta kataloga."""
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

def extract(year, path):
    suffix={2023:'a',2024:'_novo'}.get(year,'')
    url=f'https://www.ncvvo.hr/wp-content/uploads/{year-1}/09/HRV-{year}{suffix}.pdf'
    if path.exists():
        data=path.read_bytes()
    else:
        with urllib.request.urlopen(url,timeout=45) as response:
            data=response.read()
    digest=hashlib.sha256(data).hexdigest()
    if digest!=EDITIONS[year]:
        raise ValueError(f'HRV {year} izmijenjen. Ponovno pregledati ljestvice.')
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    with fitz.open(stream=data,filetype='pdf') as doc:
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
    for year in EDITIONS:
        url,digest=extract(year,args.katalozi/f'HRV-{year}.pdf')
        offset=0 if year>=2026 else 2
        old='Odgovoriti na zadane smjernice. '
        data.append([year,'H28','10','200–250','180–275','3 × 3 × 2 = 18',('Sadržaj najmanje 1. ' if year>=2025 else old)+'Sačuvati odnose među mislima i pojedinostima. Pisati svojim riječima, bez dodavanja svojega stava.',url+f'#page={23+offset}',digest])
        changes=('Središnja tvrdnja povezuje odrednice djela s pitanjem. Bodovanje argumentacije ističe važnost ulomka za djelo.' if year<2027 else
                 'Iznimno su moguća 2 boda za nejasnu ili izostavljenu tvrdnju ako je razrada u cijelosti usmjerena na pitanje. U argumentaciji vrednovati književnopovijesni kontekst i ulogu ulomka.')
        data.append([year,'H27','11','najmanje 440','najmanje 396','5 × 3 × 2 = 30',('Središnja tvrdnja najmanje 1. ' if year>=2025 else old)+changes,url+f'#page={25+offset}',digest])
    with output.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Matura','Poglavlje','Tablica','Zadani broj riječi','Uz dopušteno odstupanje','Bodovanje','Uvjet i napomena','NCVVO','SHA256'])
        writer.writerows(data)

if __name__=='__main__':
    main()
