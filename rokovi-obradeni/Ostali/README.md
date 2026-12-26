# Klasični i manjinski jezici — ispitne knjižice 2010.–2026.

[Čestice](Cestice.csv) · [Veze na ishode i poglavlja](Veze.csv) · [Knjižice](Knjizice.csv) · [Ishodi s prijedlozima i bez njih](Pokrivenost.csv) · [Nedostatci izvora](Nedostatci.csv)

Obuhvaćeno je sedam današnjih planova. Za **160 od 168** kombinacija plana, godine i roka iz lokalne evidencije pronađena je ispitna knjižica. U tablicama su 282 knjižice u 177 izdanja. Broj izdanja viši je od broja rokova zato što su starije A i B knjižice materinskoga Talijanskog zasebne. Obje povijesne razine povezuju se s današnjim planom ITA. LAT-A i LAT-B su zasebni planovi. Nazivi rokova ne impliciraju da je ispit održan kad je u arhivi dostupan samo prag ili druga pomoćna datoteka.

| Plan | Rokovi s knjižicom | Čestice |
|---|---:|---:|
| LAT-A, viša razina | 25 | 1.590 |
| LAT-B, osnovna razina | 27 | 1.415 |
| GRK, Grčki jezik | 20 | 1.610 |
| CES, Češki jezik | 2 | 112 |
| SRP, Srpski jezik | 33 | 2.004 |
| MAG, Mađarski jezik | 18 | 1.006 |
| ITA, Talijanski materinski jezik | 35 | 2.084 |
| Ukupno | 160 | 9.821 |

## Kako provjeriti jedan redak

Čestica ima stabilan ID, plan, rok, oznaku knjižice, tiskani broj, stranicu PDF-a, naziv datoteke, SHA-256 i poveznice na službeni paket i objavu. Primjerice, `ITA-2026-II-28` vodi na česticu 28 drugoga roka materinskoga Talijanskog. Za 2026. pregled brojeva potvrđuje LAT-A 70, LAT-B 55 i GRK 70 na prvome roku. Na drugome roku ITA 2026. prepoznato je svih 48 glavnih brojeva. SRP-ov broj 56 s pet tiskanih potpitanja indeksiran je kao zajednička uputa i pet odvojenih čestica.

Oznaka `E` je urednička oznaka sastavnice pisanja, čije je sidro stranica s prepoznatom uputom. Oznaka „Samo naslovnica” znači da za konkretnu uputu nije potvrđena stranica. Godišnje varijante i pojedinačne alternative pisanih radova nisu razdvojene u posebne čestice ako titule ne daju pouzdano sidro. Tiskana potpitanja vode se zasebno kad se može povezati njihov broj s glavnim zadatkom. Brojevi redaka uključuju zajedničke upute i pisanje, a ne predstavljaju bodove.

## Veze na kataloške ishode

[Veze](Veze.csv) vode iz ID-a čestice u današnji ishod ili poglavlje plana kada je u tekstnom sloju prepoznata dovoljno specifična radnja. „Uputa skupine” označava da je veza izvedena iz zajedničke upute. „Samo poglavlje” označava temu bez dovoljno precizne veze s jednim ishodom. „Veza na sastavnicu” je veza pisanja s današnjim katalogom i ne tvrdi da su u povijesnom roku vrijedili isti kriteriji. Za ostale čestice stupci ishoda i poglavlja ostaju prazni uz obrazloženje.

Analiza koristi prepoznatljive izraze izvornoga jezika i odabrane hrvatske upute u knjižicama klasičnih jezika. Posebno je ograničena za zadatke o autoru, opusu i kulturi koji ovise o poznavanju ulomka te za skupne zadatke bez izdvojene ili izričite upute. Grčki oblici, stariji OCR i prelom redaka dodatno ograničavaju automatsko povezivanje. [Pokrivenost](Pokrivenost.csv) pokazuje samo pronađene prijedloge. Potrebna je stručna potvrda prije nego što se neka veza koristi kao ogledni zadatak za pojedini ishod. Tekst pitanja i ključevi nisu u izlaznim tablicama.

## Osam rokova bez potvrđene knjižice

- CES, prvi rok 2014., 2019., 2020. i 2021.
- GRK, drugi rok 2012. i prvi rok 2014.
- MAG, drugi rok 2012. i prvi rok 2014.

[Tablica izvora](Nedostatci.csv) čuva poveznicu za svaku od tih kombinacija. Obrada se odnosi na dostupne knjižice u lokalnoj arhivi. Dopuna arhive omogućila bi provjeru dodatnih izdanja.

## Obnova

Iz korijena repozitorija pokreni uz Python i PyMuPDF. Zadana arhiva je `../izvori-skripti/objekti`; drugi lokalni put može se zadati opcijom `--arhiva`.

~~~sh
python alati/ostali_rokovi.py
~~~

Postupak provjerava sadržaj naslovnice i kontrolni zbroj PDF-a, razlikuje test i pisanje, naslove i knjižice za stare razine te provjerava jedinstvenost čestice i postojanje odabranih ishoda i poglavlja.
