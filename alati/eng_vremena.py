"""Orijentacijski početci odlomaka prema lokalnom ASR-u. Ne mijenja Prosudbe.csv."""
import csv,hashlib,re
from provjeri_snimke import inspect as inspect_audio
from collections import Counter
from functools import cache
import fitz
from napredak import rows,root

archive=root.parent/'izvori-skripti'
directory=root/'analiza/ENG/slusanje'

@cache
def source(h):
    p=archive/'objekti'/h[:2]/h
    with p.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==h
    return p

@cache
def pages(h):
    with fitz.open(source(h)) as doc:
        return [' '.join(p.get_text().replace(chr(7), ' ').split()) for p in doc]

@cache
def duration(h):
    # Provjera otiska ostaje obvezna i pri čitanju spremljenog trajanja.
    status, seconds = inspect_audio(h)
    assert status == 'Dekodirano' and float(seconds) > 0, (h, status)
    return float(seconds)

# Ručno provjerene skenirane stranice ključeva. OCR pogrešno čita dio oznaka.
SCANS = {
    'ENG-A-2012-I': ('D-S010', 'b855a62cf8fee818484470bbaff412869692cb2efc5308374b97172e4d83ce10', 25),
    'ENG-B-2012-I': ('D-S011', '9d87a0ed8bc84524f8a35a7429706e0b04fec7953c1708a8a923f94fabd25738', 20),
    'ENG-A-2014-I': ('D-S019', '6b5a690d3536e8a98af9a8ea3cd8a360ae7756d79c153cf454a9456eb35a6105', 25),
    'ENG-B-2014-I': ('D-S019', '1ca63eb158f1327b305853f52e1dc9e0acda8f5aa835c8dd73a3aa6324e0e24b', 20),
    'ENG-A-2014-II': ('D-S020', '45d421cca7dba72d8c3c39eedea49263694c377d4a134551513e296e2b395606', 25),
    'ENG-B-2014-II': ('D-S020', '36471d240484280bda6804e88ee865cddd3740007cdbdfec549b41f2e627878c', 20),
    'ENG-A-2015-I': ('D-S030', '035a07597ae0bce22b6e57753b7b4fec2bddd22d0247dba19859aafaabd76efc', 25),
    'ENG-B-2015-I': ('D-S027', '11d3ec7e71a55f2550cb9f0dc365f9863bad4a5b32b1206146dca70043f579f9', 20),
    'ENG-A-2015-II': ('D-S027', '44ca9e9a7b8cfa41660933abb32d361ed1f28f3b11a0c43ed57fc5431b88210a', 25),
    'ENG-B-2015-II': ('D-S029', '1af962cbefe3f5b15e1494f8baca094478818b27aee866e20b5bb83fbae810a3', 20),
    'ENG-A-2016-I': ('D-S033', '7eb0d0b8e6748a67e02ce0b5cd133eb7af9f277c1a4820c5cc2757438e4a2338', 25),
    'ENG-B-2016-I': ('D-S032', '900c9e603d532b6501e8f8897981b0dc8e0c3675145ba22b7428daca9710faed', 20),
    'ENG-A-2016-II': ('D-S032', '6da0b8483b9f0b2342ca0cb8eee098e0a2abb2cfcb7c43365fb8facef2c41662', 25),
    'ENG-B-2016-II': ('D-S031', '8c7cc0952459c19701543534291fe0c304d45b112ce2cae99fe18bbaefb89c51', 20),
    'ENG-A-2017-I': ('D-S037', 'ec8fb30c9a465fa5acd921eae3634db0d902863dbf8b6b1673a1fe1f32a00a29', 25),
    'ENG-B-2017-I': ('D-S038', 'a50012b6eae8244abc79a75cba8fc0f12f68dbbe37bc9e961c177564a5b01e03', 20),
    'ENG-A-2017-II': ('D-S036', '749ffad37ebf5cbc299763eb46862086df3bcd87bc1224c012af91ad73026500', 25),
    'ENG-B-2017-II': ('D-S036', '4cc266fbc2fc0785d9a58536b2321452690ba072d6d9597a8d4f6f0106da0716', 20),
    'ENG-A-2018-I': ('D-S040', '9c4f21205cafa4bcdb16773910725926d09252553b5a9a9127e522c8aef47275', 25),
    'ENG-B-2018-I': ('D-S041', 'acbb5433313c47224a1cd6459699f4552be6cdf385a52aedd1efea6c05b7eb5e', 20),
    'ENG-A-2018-II': ('D-S041', '13bb1284e4b8356eca8a7b384f73643148467db28f37aabcd956dea86878ffbe', 25),
    'ENG-B-2018-II': ('D-S039', '958818c0f3ebd07a31ef5b9005b7856c6e773574d5699c9a935ea362c948cdf4', 20),
    'ENG-A-2019-I': ('D-S045', '099e274903baf007cadff6c6f2f2ca2cb206e05eec9385e2e6f3fe4fc4618cc4', 25),
    'ENG-B-2019-I': ('D-S044', '89851f1a3e562abfdb3a88a9ec2aded9da1fad0d3504966ec39b9e198897f738', 20),
    'ENG-A-2019-II': ('D-S044', '908c42bbf193c0cabcb456d6d606662aead5842606afd53a6ff70244f3ff856c', 25),
    'ENG-B-2019-II': ('D-S043', '9d87803e6af832e339fc47c783c4735bd3a3888f5853524e8133bda81cbba77c', 20),
    'ENG-A-2020-I': ('D-S047', '2086d3998b8c44fdf87c66258454c9c913945b2a02d27fe1791bc5c8e7c4db06', 25),
    'ENG-B-2020-I': ('D-S045', '03ac22a6966e74a67297876d9f10b634662bb5cdf862a708ba803dfb03a778df', 20),
    'ENG-A-2020-II': ('D-S048', 'a32e658c40dedf7df27a0e6fe78781ac2480f5e8cda6aac812714a6a034b46a0', 25),
    'ENG-B-2020-II': ('D-S049', 'f5013f0aa4ee93d137368ab8ef1bc6f6bcac9195c1ff793b3c6a8dc093d3663e', 20),
    'ENG-A-2021-I': ('D-S039', 'c8887f9dde90b2eeb7204d144dba3260c2cf6198946b9667802b4988efd71a48', 25),
    'ENG-B-2021-I': ('D-S050', 'd946f65e429232f2ff64eada3fe00130edd4962bdf217f8fde3f2c699f1cab35', 20),
}


def key_location(exam, book, key, n):
    cover = pages(book)[0]
    sheets = pages(key)
    year = int(exam.split('-')[2])
    school = f'{year-1}./{year}.'
    if exam in SCANS:
        variant, expected, last = SCANS[exam]
        assert len(sheets) == 1 and key == expected and 1 <= n <= last, exam
        booklet = 3 if year in (2012, 2014, 2015, 2016) and exam[4] == "A" else 2
        assert f"ENG {exam[4]} IK-{booklet} {variant}" in cover, exam
        return 1
    assert school in sheets[0], exam
    if year == 2021:
        variant = {'A': 'D-S043', 'B': 'D-S054'}[exam[4]]
        assert f'ENG {exam[4]} IK-2 {variant}' in cover, exam
        assert f'ENG {exam[4]} {variant}' in sheets[0], exam
    else:
        assert school in cover, exam
    matches = []
    for i, text in enumerate(sheets, 1):
        parts = re.split('SLUŠANJ[AE]', text)
        if len(parts)>1 and re.search(r'\b'+str(n)+r'\.? [A-H]\b', parts[-1]):
            matches.append(i)
    assert len(matches) == 1, (exam, n, matches)
    return matches[0]


def build():
    # Vremena ne smiju promijeniti prosudbu prema službenom prijepisu.
    reviewed = {r['ID']:r for r in rows('rokovi-obradeni/Prosudbe.csv')
                if r['Sastavnica']=='Slušanje' and r['Ispit'].startswith('ENG-')}
    locations = {r['Ispit']:r for r in rows('analiza/ENG/slusanje/Lokacije.csv')}
    audio = {}
    for r in rows('rokovi-obradeni/Raspored-snimki.csv'):
        if r['Status'] not in ('Numerirani dio','Jedna snimka') or not r['Ispit'].startswith('ENG-'):
            continue
        part = r['Broj dijela']
        assert (r['Status']=='Jedna snimka') == (part=='')
        k = (r['Ispit'], part or '0')
        assert k not in audio, k
        audio[k] = r
    items={r['Čestica']:r for r in rows('rokovi-obradeni/ENG/Cestice.csv') if r['Sastavnica']=='Slušanje'}
    keys=list(rows('rokovi-obradeni/Kandidati-kljuceva.csv'))
    requirements={r['ID']:r for p in 'AB' for r in rows(f'rokovi-obradeni/Skripte/ENG-{p}.csv')}
    result=[]
    for f in sorted(directory.glob('20*.txt')):
        counts=Counter()
        period, sep, only = f.stem.rpartition('-')
        if only not in ('A','B'):
            period, only = f.stem, ''

        for line in f.read_text().splitlines():
            level,part,start,repeat,outcome,note=line.split(' ',5)
            exam='ENG-'+level+'-'+period
            counts[exam]+=1
            n=counts[exam]
            ident=exam+'-L'+str(n)
            item=items[ident]
            row=audio[exam,part]
            book=item['SHA256']
            h=row['Snimka SHA256']
            group = int(item['Skupina'])
            assert book==row['Knjižica SHA256'] and 1 <= group <= 4
            if part=='0':
                assert locations[exam]['Knjižica SHA256']==book
            else:
                assert int(part)==2*group
            assert 0<=int(start)<int(repeat)<duration(h)
            page=int(item['PDF stranica'])
            text=pages(book)[page-1]
            if group==1:
                assert n<=5 and re.search(r'Questions 1[-–]5',text),ident
            else:
                number=re.compile(r'(?<![-–])\b'+str(n)+r' (?=[A-Za-z])')
                if not number.search(text):
                    assert number.search(pages(book)[page]),ident
                    page+=1
            candidates = [k for k in keys if k['SHA256 ispita']==book and k['Paket']==item['Paket']
                          and k['Ispit ili knjižica']==exam]
            if part=='0':
                key = locations[exam]['Ključ SHA256']
                assert any(k['SHA256 kandidata']==key for k in candidates)
                key_page = int(locations[exam]['Stranica ključa'])
                assert 1 <= key_page <= len(pages(key))
                if ident=='ENG-A-2013-I-L25':
                    assert note.startswith('?') and 'svima' in note, ident
            else:
                selected = [k['SHA256 kandidata'] for k in candidates if k['Signal'].startswith('Ključ')]
                if exam in SCANS:
                    selected = [hkey for hkey in selected if hkey == SCANS[exam][1]]
                key, = selected
                key_page = key_location(exam, book, key, n)
            code=('ENG-A-10-' if level=='A' else 'ENG-B-46-')+outcome.zfill(3)
            chapter='ENG-A N1' if level=='A' else 'ENG-B 11'
            if ident in reviewed:
                record = reviewed[ident]
                assert (code, book, key, str(key_page)) == (
                    record['Ishod'], record['Izvor SHA256'], record['Ključ SHA256'],
                    record['Stranica ključa']), ident
                assert note.lstrip('?') == record['Obrazloženje'], ident
                assert note.startswith('?') == (record['Status']!='Potvrđeno'), ident
                chapter = record['Poglavlje']
            assert chapter in requirements[code]['Poglavlja'].split(', ')
            result.append([ident,part,start,repeat,'Dvojba' if note.startswith('?') else 'Za preslušavanje',code,chapter,note.lstrip('?'),page,key_page,h,book,key,row['NCVVO']])
        expected = {'ENG-'+l+'-'+period:25 if l=='A' else 20 for l in (only or 'AB')}
        assert counts == expected, f
    assert len({r[0] for r in result}) == len(result), 'Dvostruka oznaka čestice'
    return result


def write_times(result, path):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','Dio','Prvi prolaz s','Ponavljanje s','Status','Prijedlog ishoda','Prijedlog poglavlja','Provjeriti','PDF stranica','Stranica ključa','Snimka SHA256','Knjižica SHA256','Ključ SHA256','Paket NCVVO'])
        w.writerows(result)
    print(len(result),Counter(r[4] for r in result))


def main():
    write_times(build(), directory/'Vremena.csv')


if __name__=='__main__':
    main()
