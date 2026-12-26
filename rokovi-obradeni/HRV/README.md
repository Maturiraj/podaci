# Hrvatski jezik — provjera arhivskih ključeva

[Provjera po ID-u](Provjera-ključeva.csv) · [Sažetak nalaza](Sažetak-ključeva.csv) · [Pregled po ispitu](Po-ispitu.csv)

Obrađena su **5.222 zapisa iz 66 ispitnih knjižica**. Među **2.621 prethodno praznih** zapisa pronađeno je **2.078 mogućih popuna**. Šest je izdvojeno iz digitalnih ključeva. Preostalih 2.072 očitanja iz skenova i listova s odgovorima čeka uredničku provjeru izvora i oznake. Vrijednosti odgovora obrađene su u memoriji i nisu izvezene. Tablica sadrži samo identifikator čestice, status, metodu, stranicu i provjerljivi izvor.

| Nalaz za prethodno prazne zapise | Broj |
|---|---:|
| Izdvojeno iz digitalnoga ključa | 6 |
| Očitano iz skena za provjeru | 1.338 |
| Očitana oznaka na arhivskom listu za provjeru | 734 |
| Nije pouzdano izdvojeno | 177 |
| Povezivanje za ručno očitanje | 73 |
| List LO-2 bez pouzdano očitane oznake | 148 |
| Nesklad u arhivskom dokumentu | 59 |
| Esej ili sažetak vrednuje se ljestvicom | 86 |
| Ukupno | 2.621 |

Od **2.601 postojećih zapisa**, **2.568** podudara se s izvorom, **32** nose crtice ili oznaku izuzimanja, a **jedan** ima nesklad pri dostupnom očitanju. Dva postupka za digitalne ključeve koriste položaj u PDF-u i, kad položaj nije odrediv, slijed oznake i odgovora u tekstnom sloju. Potonje ponovno čita isti tekst kojim je nastao dio postojećeg indeksa. Broj 2.568 stoga ne znači 2.568 neovisnih ručnih potvrda.

## Gdje je potrebna odluka

- **2019-IIA.** Arhivski PDF ima dvije ispunjene tablice za svih 80 zadataka. Očitane vrijednosti razlikuju se za 59 redaka, a 21 se podudara s postojećim indeksiranjem. Obje PDF stranice ostaju navedene na spornim redcima. Za odabir vrijedi utvrditi kojoj verziji ispitne knjižice pripada svaka tablica.
- **2023-II.** Jedna čestica ima nesklad u očitanim oznakama s jedne stranice oštećenog OCR sloja. Provjeriti stvarnu tabličnu ćeliju u PDF-u. Kod ostalih očitanja iz skenova provjeriti točnu pripadnost retku i oznaku kućice.
- **Zimski 2010.** U paketu su dostupni listovi LO-2 bez pouzdano očitanih oznaka. Njihovo postojanje ne potvrđuje da je objavljen ispunjeni ključ.
- **Stariji listovi i povezivanje.** Sustav traži dosljedne brojeve u stupcu ili pouzdano prepoznat zajednički broj grupe. Računa tamne i plave oznake u očekivanim kućicama. Nejasnoće mogu nastati zbog položaja, boje markiranja, preskoka broja, više dopuštenih odgovora ili naknadne službene odluke o bodovima. Rješenja eseja i sažetka određuje ljestvica.

## Obnova

Iz korijena repozitorija pokreni uz Python, PyMuPDF, NumPy, Pillow i Tesseract. Zadana arhiva je `../izvori-skripti/objekti`. Za drugi put koristi `--arhiva`, a za obradu bez prepoznavanja slike `--bez-ocr`. Generiranje s OCR-om može trajati nekoliko minuta.

~~~sh
python alati/hrv_kljucevi.py
~~~

Skript provjerava SHA-256 upotrijebljenog dokumenta i čuva jednu statusnu odluku po ulaznom ID-u. Rezultati se mogu ponoviti iz istih PDF-ova. Ni ključ ni tekst zadatka ne ulaze u izlazne artefakte.
