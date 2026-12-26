"""Provjeri izvorne dokumente i položaj ključeva za cjelovite snimke."""
from collections import Counter
import fitz
from eng_vremena import rows, source


def main():
    schedule = {r['Ispit']:r for r in rows('rokovi-obradeni/Raspored-snimki.csv')
                if r['Status']=='Jedna snimka' and r['Ispit'].startswith('ENG-')
                and 2010 <= int(r['Ispit'].split('-')[2]) <= 2013}
    papers = {(r['Rok'],r['SHA256'],r['Paket']) for r in rows('rokovi-obradeni/ENG/Cestice.csv')
              if r['Sastavnica']=='Slušanje'}
    candidates = {(r['Ispit ili knjižica'],r['SHA256 ispita'],r['SHA256 kandidata'])
                  for r in rows('rokovi-obradeni/Kandidati-kljuceva.csv')
                  if (r['Ispit ili knjižica'],r['SHA256 ispita'],r['Paket']) in papers}
    locations = list(rows('analiza/ENG/slusanje/Lokacije.csv'))
    assert len(locations)==len(schedule)==20
    assert {r['Ispit'] for r in locations}==set(schedule)
    for r in locations:
        exam,book,key = r['Ispit'],r['Knjižica SHA256'],r['Ključ SHA256']
        assert (exam,book,key) in candidates
        assert schedule[exam]['Knjižica SHA256']==book and not schedule[exam]['Broj dijela']
        source(book)
        source(schedule[exam]['Snimka SHA256'])
        with fitz.open(source(key)) as doc:
            assert 1 <= int(r['Stranica ključa']) <= len(doc)
    print(Counter(r['Tip'] for r in locations))


if __name__ == '__main__':
    main()
