# Matura 2027 · podaci za skripte

[Kratki pregled napretka](NAPREDAK.md) · [Pojedinosti po fazama](Napredak-pojedinosti.md) · [Katalozi i vremenici](rokovi-obradeni/Katalozi/README.md)

Za obnovu nakon sadržajnog pregleda pokreni `python alati/obnovi_pregled.py` iz korijena repozitorija. Koriste se spremljeni izvodi i susjedna mapa `../skripte` s izmjenama iz PR-a 15. Knjižice se ne preuzimaju ponovno. Za zasebnu provjeru dostupnosti skripti prema osnovnim commitovima pokreni `python alati/skripte_registar.py` uz repozitorije `../skripte` i `../sadrzaj`. [Popis razlika između zadatka i plana](rokovi-obradeni/Razlike-poglavlja.csv) služi za odabir primjera za pregled.

**Faze 3–6** · [Hrvatski i provjere](analiza/HRV/Faze.md) · [32 cjeline za učenje](analiza/HRV/skripta/README.md) · [Prvi rok za deset drugih predmeta](pilot/README.md)

**28 predmeta · 35 planova · 809 predloženih poglavlja** za školsku godinu 2026./2027. Razdvojene su razine matematike, engleskog, francuskog, njemačkog, španjolskog, talijanskog i latinskog jezika. Manjinski programi obuhvaćaju češki, srpski, mađarski te talijanski jezik i književnost. Talijanski kao strani jezik ima zaseban katalog.

[Analiza pitanja i skripti](analiza/README.md) · [Pokrivenost kataloga po predmetima](pokrice/README.md) · [Početna provjera i vanjske skripte](provjera/README.md) · [Plan poglavlja](podaci/Poglavlja-2027.csv) · [Katalozi i kalendari](podaci/Katalozi.csv) · [Usporedba priprema](Usporedba.md) · [Vanjski izvori](podaci/Izvori.csv) · [Obnova i Python](Obnova.md)

Polazište su [službeni katalozi](https://www.ncvvo.hr/ispitni-katalozi-za-drzavnu-maturu-2026-2027/), [izmijenjeni prvi rok](https://www.ncvvo.hr/izmijenjen-kalendar-i-vremenik-provedbe-ispita-drzavne-mature-u-sk-god-2026-2027-prvi-rok/) i [drugi rok](https://www.ncvvo.hr/kalendar-i-vremenik-provedbe-ispita-drzavne-mature-prvi-i-drugi-rok-2026-2027/). Datumi su dan i mjesec u 2027. Dva datuma u jednom roku označavaju dva dana ispita. Broj poglavlja procijenjen je prema sadržaju i uključuje predložene dopune. NCVVO ne propisuje broj poglavlja.

## Planovi

| Predmet i razina | Poglavlja | Prvi rok | Drugi rok | Izvori |
|---|---:|---|---|---|
| [Sociologija](predmeti/SOC.md) | 29 | 4. 6. | 30. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/SOC-2027.pdf) · [Rokovi](rokovi/SOC.csv) |
| [Hrvatski jezik](predmeti/HRV.md) | 32 | 16. 6., 17. 6. | 23. 8., 24. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/HRV-2027.pdf) · [Rokovi](rokovi/HRV.csv) |
| [Matematika · A](predmeti/MAT-A.md) | 26 | 24. 6. | 30. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/MAT-2027.pdf) · [Rokovi](rokovi/MAT-A.csv) |
| [Matematika · B](predmeti/MAT-B.md) | 24 | 24. 6. | 30. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/MAT-2027.pdf) · [Rokovi](rokovi/MAT-B.csv) |
| [Engleski jezik · A](predmeti/ENG-A.md) | 21 | 18. 6. | 27. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/ENG-2027.pdf) · [Rokovi](rokovi/ENG-A.csv) |
| [Engleski jezik · B](predmeti/ENG-B.md) | 16 | 18. 6. | 27. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/ENG-2027.pdf) · [Rokovi](rokovi/ENG-B.csv) |
| [Kemija](predmeti/KEM.md) | 45 | 4. 6. | 25. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/KEM-2027.pdf) · [Rokovi](rokovi/KEM.csv) |
| [Fizika](predmeti/FIZ.md) | 32 | 7. 6. | 26. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/FIZ-2027.pdf) · [Rokovi](rokovi/FIZ.csv) |
| [Biologija](predmeti/BIO.md) | 28 | 10. 6. | 31. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/BIO-2027.pdf) · [Rokovi](rokovi/BIO.csv) |
| [Francuski jezik · A](predmeti/FRA-A.md) | 21 | 3. 6. | 19. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/FRA-2027.pdf) · [Rokovi](rokovi/FRA-A.csv) |
| [Francuski jezik · B](predmeti/FRA-B.md) | 17 | 3. 6. | 19. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/FRA-2027.pdf) · [Rokovi](rokovi/FRA-B.csv) |
| [Latinski jezik · A](predmeti/LAT-A.md) | 24 | 3. 6. | 3. 9. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/LAT-2027.pdf) · [Rokovi](rokovi/LAT-A.csv) |
| [Latinski jezik · B](predmeti/LAT-B.md) | 18 | 3. 6. | 3. 9. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/LAT-2027.pdf) · [Rokovi](rokovi/LAT-B.csv) |
| [Likovna umjetnost](predmeti/LIU.md) | 26 | 7. 6. | 26. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/LIU-2027.pdf) · [Rokovi](rokovi/LIU.csv) |
| [Njemački jezik · A](predmeti/NJEM-A.md) | 22 | 8. 6. | 20. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/NJEM-2027.pdf) · [Rokovi](rokovi/NJEM-A.csv) |
| [Njemački jezik · B](predmeti/NJEM-B.md) | 18 | 8. 6. | 20. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/NJEM-2027.pdf) · [Rokovi](rokovi/NJEM-B.csv) |
| [Filozofija](predmeti/FIL.md) | 24 | 8. 6. | 23. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/FIL-2027.pdf) · [Rokovi](rokovi/FIL.csv) |
| [Španjolski jezik · A](predmeti/SPA-A.md) | 20 | 9. 6. | 2. 9. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/SPA-2027.pdf) · [Rokovi](rokovi/SPA-A.csv) |
| [Španjolski jezik · B](predmeti/SPA-B.md) | 17 | 9. 6. | 2. 9. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/SPA-2027.pdf) · [Rokovi](rokovi/SPA-B.csv) |
| [Logika](predmeti/LOG.md) | 21 | 9. 6. | 27. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/LOG-2027.pdf) · [Rokovi](rokovi/LOG.csv) |
| [Povijest](predmeti/POV.md) | 31 | 10. 6. | 31. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/POV-2027.pdf) · [Rokovi](rokovi/POV.csv) |
| [Psihologija](predmeti/PSI.md) | 24 | 11. 6. | 25. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/PSI-2027.pdf) · [Rokovi](rokovi/PSI.csv) |
| [Informatika](predmeti/INF.md) | 24 | 11. 6. | 1. 9. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/11/INF_2027.pdf) · [Rokovi](rokovi/INF.csv) |
| [Politika i gospodarstvo](predmeti/PIG.md) | 23 | 14. 6. | 1. 9. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/PIG-2027.pdf) · [Rokovi](rokovi/PIG.csv) |
| [Geografija](predmeti/GEO.md) | 26 | 14. 6. | 2. 9. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/GEO-2027.pdf) · [Rokovi](rokovi/GEO.csv) |
| [Grčki jezik](predmeti/GRK.md) | 21 | 23. 6. | 18. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/GRK-2027.pdf) · [Rokovi](rokovi/GRK.csv) |
| [Talijanski jezik · A](predmeti/TAL-A.md) | 21 | 23. 6. | 3. 9. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/TAL-2027.pdf) · [Rokovi](rokovi/TAL-A.csv) |
| [Talijanski jezik · B](predmeti/TAL-B.md) | 17 | 23. 6. | 3. 9. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/TAL-2027.pdf) · [Rokovi](rokovi/TAL-B.csv) |
| [Glazbena umjetnost](predmeti/GLU.md) | 24 | 25. 6. | 24. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/GLU-2027.pdf) · [Rokovi](rokovi/GLU.csv) |
| [Vjeronauk](predmeti/VJE.md) | 22 | 25. 6. | 20. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/VJE-2027.pdf) · [Rokovi](rokovi/VJE.csv) |
| [Etika](predmeti/ETI.md) | 20 | 25. 6. | 20. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/ETI-2027.pdf) · [Rokovi](rokovi/ETI.csv) |
| [Češki jezik](predmeti/CES.md) | 17 | 1. 6., 2. 6. | 18. 8., 19. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/CES-2027.pdf) · [Rokovi](rokovi/CES.csv) |
| [Srpski jezik](predmeti/SRP.md) | 19 | 1. 6., 2. 6. | 18. 8., 19. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/SRP-2027.pdf) · [Rokovi](rokovi/SRP.csv) |
| [Mađarski jezik i književnost](predmeti/MAG.md) | 19 | 1. 6., 2. 6. | 18. 8., 19. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/MAG-2027.pdf) · [Rokovi](rokovi/MAG.csv) |
| [Talijanski jezik i književnost](predmeti/ITA.md) | 20 | 1. 6., 2. 6. | 18. 8., 19. 8. | [Katalog](https://www.ncvvo.hr/wp-content/uploads/2026/09/ITA-2027.pdf) · [Rokovi](rokovi/ITA.csv) |

## Što je provjereno

- Svaki plan ima poveznicu na službeni PDF, početnu stranicu ishoda i strukture, redoslijed poglavlja, način obrade i dodatnu literaturu. [Strojno pronađene stranice](podaci/Tragovi-kataloga.csv) pokrivaju 515 od 809 naslova. To su podudarnosti riječi. Predmetni recenzent tek treba potvrditi redak i pokrivenost ishoda u radnoj tablici. Za ostale naslove treba ručno provjeriti katalog, osobito prijevode i jezične vještine.
- [Registar vanjskih izvora](podaci/Izvori.csv) sadrži 97 zapisa po predmetu i namjeni. Za 75 je dohvaćena stranica ili PDF. Registar uključuje stručne izvore, udžbenike i nastavne materijale. Sedam izravnih online skripti pokriva pet predmeta. Ne pretpostavljamo da je svaka stranica potpuna priprema za našu maturu.
- [Arhiva NCVVO-a](https://www.ncvvo.hr/kategorija/drzavna-matura/provedeni-ispiti/) obuhvaća 37 rokova od 2009./2010. do 2025./2026. i jednu objavu probnih ispita. Python je zabilježio 2.546 poveznica i 2.479 različitih adresa. Lokalno je obrađeno 2.194 adresa, s 12.310 zapisa o prilozima i 11.793 datoteke nakon uklanjanja duplikata prema SHA-256. Brojevi uključuju prijevode, audio za slušanje, obrasce i pomoćne materijale.
- [Nepotpuni dohvat](podaci/Nedostupno.csv) ima 285 različitih adresa. Od toga 207 su pragovi, 56 poveznice bez naslova, 14 analize, četiri probni paketi, tri poveznice povezane s Glazbenom umjetnosti i jedna oštećena arhiva rezultata. Prazne oznake na starim stranicama često stoje uz naslovljene poveznice. Bez usporedbe sadržaja ne tretiraju se kao potvrđeni duplikati. Samostalni glazbeni primjeri ostaju poveznice.
- [Indeks PDF-ova](podaci/PDF.csv) sadrži broj stranica i procjenu vrste dokumenta. Uspješno je otvoreno 9.762 različitih PDF-ova. Oznaka nula zahtijeva provjeru i obuhvaća i datoteke s metapodatcima sustava macOS. Broj stranica nije mjera kvalitete sadržaja.
- Pravila aktualne mature imaju prednost pred starim ispitima. [NCVVO u objavi za prvi rok 2026.](https://www.ncvvo.hr/drzavna-matura-2025-2026-prvi-rok/) navodi da se materijali mogu koristiti isključivo besplatno za kvalitetniju pripremu učenika. Ne preuzimati tekstove tuđih skripti ili snimke u komercijalni proizvod bez odgovarajućih prava.

## Kako pronaći podatak

Za S15 otvori [sociologiju](predmeti/SOC.md), provjeri [katalog na stranici 10](https://www.ncvvo.hr/wp-content/uploads/2026/09/SOC-2027.pdf#page=10) i potraži „pokretljivosti”. Iz [rokova](rokovi/SOC.csv) odaberi prvi rok 2024. Prema ID-u paketa u [PDF indeksu](podaci/PDF.csv) pronađi knjižicu te provjeri polazni tekst uz zadatak 30. Broj zadatka tek nakon provjere poveži s poglavljem.

| Datoteka | Svrha |
|---|---|
| [Rokovi](podaci/Rokovi.csv) i [pokrivenost](podaci/Pokrivenost.csv) | Sve službene objave i status po roku. |
| [Paketi](podaci/Paketi.csv) i [datoteke](podaci/Datoteke.csv) | ID je izveden iz URL-a. SHA-256 identificira sadržaj. |
| [Podjela po predmetu](podaci/Po-predmetu.csv) | Uparivanje prema izvornoj oznaci predmeta i razine. Neoznačene poveznice ostaju u cjelovitom registru. |
| [Urednički plan](podaci/plan.json) | Podloga za generiranje pojedinačnih planova. |
| [Obnova i lokalna pretraga](Obnova.md) | Šifrirani dijelovi na [GitHub Releases](https://github.com/Maturiraj/podaci/releases/tag/matura-2027-v1), provjera, izdvajanje i izrada SQLite baze. |


## Od poglavlja do ispitne knjižice

[Radni list sa svih 809 poglavlja](podaci/Recenzija.csv) spaja do tri stranice kataloga i tri različita roka po poglavlju. Svaki pojedini plan ima svoj manji list u [mapi za recenziju](recenzija). Uz ishod upiši točnu stranicu, oznaku zadatka i ime recenzenta tek nakon provjere izvornika.

U [indeksu hrvatskog, matematike i engleskog za 2026.](podaci/Zadaci-2026.csv) naći ćeš 514 orijentira za dva roka. Stranica može označavati početak skupine pitanja. Za druge predmete ne postoji potpuna ručna veza pojedinačnih zadataka s lekcijama.

Python je pronašao [moguće stranice ispita](podaci/Tragovi-ispita.csv) za 422 poglavlja. Riječ iz naslova može se pojaviti u nepovezanom kontekstu ili u prijevodu. Za skenove, slike i snimke nužan je dodatni pregled.

[Provjereni dijelovi sigurnosne kopije](podaci/Kopija.csv) · [Dohvat s GitHuba po izvoru](podaci/Dohvat-GitHub.csv)
