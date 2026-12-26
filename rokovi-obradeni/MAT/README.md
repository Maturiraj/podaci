# Matematika A i B — rokovi 2010.–2026.

Indeks obuhvaća svih **74 hrvatskih knjižica** evidentiranih u lokalnoj arhivi, po jednu knjižicu za svaku od dviju razina u 37 rokova. Obuhvaćeni su prvi i drugi rok svake godine te zimski rokovi 2010., 2011. i 2012. Za svaku knjižicu zabilježeni su izdanje, paket, putanja PDF-a unutar paketa, kontrolni zbroj i službena objava. Prijevodi, koncepti, ključevi i listovi za odgovore izostavljeni su iz indeksa.

| Razina | Knjižice | Glavni brojevi | Potpitanja | Ukupno redaka |
|---|---:|---:|---:|---:|
| A | 37 | 1.230 | 933 | 2.163 |
| B | 37 | 1.076 | 561 | 1.637 |
| Ukupno | 74 | 2.306 | 1.494 | 3.800 |

[Knjižice po rokovima](Rokovi.csv) · [Zadatci i potpitanja](Zadatci.csv) · [Brojevi po godinama](Godine.csv) · [Povezani i nepovezani ishodi](Pokrivenost.csv) · [Neobrađeni rokovi](Neobrađeni.csv)

## Oznake i izvori

ID `MAT-A-2026-II-45` znači zadatak 45 više razine u drugome roku 2026. Potpitanje ima dodatak u obliku izvornog broja, primjerice `35.1`. Zadatci i potpitanja upućuju na stranicu PDF-a. Spoji stupac **ID roka** s tablicom **Rokovi** da otvoriš službeni paket. U 32 skupine glavna oznaka rekonstruirana je iz ispisanih potpitanja. Na A u prvome roku 2010. zajednički uvod i prvo potpitanje nose istu tiskanu oznaku 29.1. Prvi zapis indeksiran je kao skupina 29, uz izričitu napomenu. Zbroj redaka služi navigaciji i ne predstavlja broj bodova ni broj neovisnih ispitnih zadataka.

Rokovi od 2025. imaju 45 glavnih brojeva na A i 35 na B. Oba roka 2026. potvrđuju raspored A 20 višestrukih izbora, 19 kratkih i šest produženih odgovora, odnosno B 20 izbora i 15 kratkih odgovora. Raniji rokovi zadržavaju raspored iz vlastitih knjižica. [NCVVO, provedeni ispiti](https://www.ncvvo.hr/kategorija/drzavna-matura/provedeni-ispiti/) · [Ispitni katalog, PDF str. 14–15](https://www.ncvvo.hr/wp-content/uploads/2026/09/MAT-2027.pdf#page=14)

## Veze na kataloške ishode

| Status veze | A | B | Ukupno |
|---|---:|---:|---:|
| Izričit signal u tekstnom sloju | 489 | 338 | 827 |
| Prijedlog prema pojmu, uvodu ili srodnom postupku | 679 | 435 | 1.114 |
| Bez veze za sada | 590 | 601 | 1.191 |
| Zajednički uvod, gledati potpitanja | 399 | 263 | 662 |
| Prepoznat sadržaj izvan današnjeg kataloga | 6 | 0 | 6 |

Veze su strojni prijedlozi na 72 današnje kataloške stavke. Izričit signal znači da je prepoznat jedan obrazac koji spaja sadržaj i radnju. Primjerice, zahtjev za volumenom geometrijskoga tijela vodi na mjerenje, a zahtjev za računanjem člana aritmetičkog ili geometrijskog niza na nizove. Dvosmisleni signali, upute ovisne o zajedničkom uvodu i općenitiji pojmovi označeni su kao prijedlog. Poglavlje plana preuzeto je iz kataloške matrice repozitorija. Stariji zadatak može provjeravati dodatne ili danas drukčije podijeljene vještine.

Automatski signal nedostaje za šest ishoda A i četiri ishoda B. Prioritet za ručnu provjeru su racionalni eksponenti obiju razina, prikazi trigonometrijskih funkcija i limes niza na A te linearne nejednadžbe na B. I zadatke o linearnoj funkciji u stvarnom kontekstu treba provjeriti na objema razinama jer opis često ne imenuje vrstu funkcije. *Bez veze* je status ove metode. Formula, graf, crtež i simboli mogu biti slabo vidljivi u tekstnom sloju. Zastup­ljenost ishoda u ispitima traži pregled izvornih PDF-ova, uključujući zadatke s već predloženim vezama. [NCVVO, ishodi B i A, PDF str. 9–13](https://www.ncvvo.hr/wp-content/uploads/2026/09/MAT-2027.pdf#page=9)

## Obnova

Iz korijena repozitorija pokreni uz Python i PyMuPDF. Zadana arhiva je `../izvori-skripti/objekti`. Druga se može zadati opcijom `--arhiva`.

~~~sh
python alati/mat_rokovi.py
~~~

Postupak provjerava SHA-256 knjižice, raspon glavnih oznaka i kontinuitet potpitanja, jedinstvenost ID-eva, veze na glavni broj, te cjelovitost popisa rokova. Analiza se radi iz teksta u memoriji. Izlaz sadrži identifikatore, lokacije, status i opis postupka. Tekst zadataka i odgovori nisu spremljeni.
