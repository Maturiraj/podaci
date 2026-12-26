# Engleski jezik A i B · rokovi 2010.–2026.

Obrada obuhvaća **74 razinska ispita** iz redovnih paketa NCVVO-a. Za svaku razinu uključena su 34 ljetna i jesenska roka te tri zimska roka od 2010. do 2012. U 185 izvornih PDF-ova pronađeno je **4.329 čestica**, s 4.477 prijedloga veza prema planovima za 2026./2027. U lokalnoj arhivi postoje audiozapisi za svaki uključeni razinski rok. Evidentirano je 510 datoteka, pri čemu se identične datoteke unutar istog roka broje jednom.

| Plan | Rokova | Čitanje | Slušanje | Pisanje | Ukupno | Audio datoteke |
|---|---:|---:|---:|---:|---:|---:|
| ENG-A | 37 | 1.480 | 925 | 37 | 2.442 | 255 |
| ENG-B | 37 | 1.110 | 740 | 37 | 1.887 | 255 |

## Razlike važne za pripremu

Brojevi pitanja ostaju isti unutar razine, ali se zadaci s istom oznakom razlikuju prema godini. Primjeri u tablici upućuju na početak skupine ili uputu za pisanje u [Cestice.csv](Cestice.csv). Svaka knjiga i stranica povezane su s konkretnim službenim paketom i SHA-256 izvora.

| Sastavnica i oznake | Razlika u uputi | Kako koristiti u pripremi |
|---|---|---|
| A Čitanje, R33–R40 | Od 2010. do 2016. upis bez ponuđenih riječi, od 2017. dopunjavanje ponuđenim riječima. | Prvo uvježbati dodatne ponuđene riječi u formatu iz 2026./2027., a starije rokove označiti kao samostalni upis. Poglavlje A10 opisuje razliku u tekstu, pa je treba prenijeti i u navigaciju i ključ za pretraživanje. [A10](../../../skripte/app/skripte/data/eng/visa/poglavlje10.js:414) |
| B Čitanje, R11–R15 | Od 2010. do 2016. dopuna obrasca, od 2017. do 2021. upis kratkog odgovora, od 2022. višestruki izbor. | Starije zadatke koristiti za izdvajanje podataka, a ogled za 2026./2027. oblikovati s tri mogućnosti po pitanju. [B09](../../../skripte/app/skripte/data/eng/niza/poglavlje09.js:1378) |
| B Čitanje, R26–R30 | Od 2010. do 2016. dopunjavanje bez ponuđenih riječi, od 2017. dopunjavanje ponuđenim riječima. | Držati odvojene filtre i u simulaciji koristiti zajednički popis ponuđenih riječi. |
| B Pisanje, W1 | 40–60 riječi od 2010. do 2013., 50–70 od 2014. do 2021., 70–100 u 2022. i 80–100 od 2023. | Uz povijesni primjer čuvati njegov izvorni raspon. Bodovanje za pripremu 2026./2027. vezati uz aktualnu uputu i kriterije. [B10](../../../skripte/app/skripte/data/eng/niza/poglavlje10.js:1224) |
| A Pisanje, W1 | U svih 37 zadaća navodi se 200–250 riječi. | U rubrici A14 ispraviti zapis o eseju kraćem od 70 riječi. Cijeli esej tada dobiva nula bodova. [A14](../../../skripte/app/skripte/data/eng/visa/poglavlje14.js:657) · [Katalog, str. 20–21](https://www.ncvvo.hr/wp-content/uploads/2026/09/ENG-2027.pdf#page=20) |
| A i B Slušanje | Povijesne knjižice čuvaju četiri skupine i posebne audiozapise. Na A se u trećoj skupini povezuju odgovori s govornicima ili drugim referentima razgovora. | Vježbe provoditi dvaput uz snimku, a transkript prikazati nakon predaje. Za A predloženo je zasebno poglavlje N1. Na B u oglednom višestrukom izboru ograničiti broj opcija na tri. [A17](../../../skripte/app/skripte/data/eng/visa/poglavlje17.js:840) · [B11](../../../skripte/app/skripte/data/eng/niza/poglavlje11.js:1699) |

## Datoteke i snaga dokaza

- [Ispiti.csv](Ispiti.csv) daje sažetak po razinskom roku i stvarnu duljinu pisanog zadatka u riječima. [Paketi.csv](Paketi.csv) bilježi odabrane pakete, prijevode i ostale priloge. U 2010. I. i 2011. I. dijelovi istog roka spojeni su iz odvojeno objavljenih paketa. Prilozi POP za 2012. I. koriste se za zvuk.
- [Cestice.csv](Cestice.csv) prepoznaje brojeve iz tiskanih raspona *Questions* i pamti fizičku stranicu početka skupine. ID poput `ENG-A-2026-I-R33` znači pitanje 33 iz čitanja. `L` znači slušanje, a `W1` jedini zadatak pisanja tog roka. Ako pisanje u knjižici ima oznaku *Task 6* ili *Task 7*, ona je u stupcu `Skupina`. [Formati.csv](Formati.csv) sažima iste podatke po skupini.
- [Veze.csv](Veze.csv) daje prijedlog prema uputi i formatu skupine ili zadatka pisanja. Dvije čestice u istoj skupini mogu zahtijevati različite užje radnje. Za čitanje u paru višestrukih izbora pojedinačno treba odrediti traži li se glavna misao, pojedinost ili zaključak iz implicitne poruke. Za oba ispita pisanja navedene su veze prema relevantnim kriterijima sadašnjeg kataloga, uz očuvanu stvarnu povijesnu duljinu zadatka.
- [Ishodi.csv](Ishodi.csv) prikazuje obrnutu vezu prema svih 56 stavki kataloga u analizi. Veze u ovom prolazu ima 15 stavki. Za preostalu 41 stavku provjeriti pojedinačne čestice, upute, snimke ili konkretne vježbe. Praznina u toj tablici ne dokazuje da ishod nikad nije bio ispitivan. Uže ishode poput otkrivanja implicitne poruke i uređivanja teksta treba potvrditi na razini dokaza koji ih razlikuje od susjednih ishoda. [Katalog NCVVO-a](https://www.ncvvo.hr/wp-content/uploads/2026/09/ENG-2027.pdf)
- [Audio.csv](Audio.csv) povezuje razinski rok s nazivom i SHA-256 arhivskog zapisa. Potvrđena je prisutnost datoteke i podudaranje s indeksom. Vremenski odsječci, izgovoreni sadržaj i veza zapisa s pojedinim pitanjem čekaju provjeru snimke.

## Ponovna obrada

Iz korijena repozitorija pokrenuti `python alati/eng_rokovi.py ../izvori-skripti`. Potrebni su PyMuPDF i lokalna arhiva s mapama `indeks/` i `objekti/`. Provjera obuhvaća SHA-256 i veličinu PDF-ova i audiodatoteka, sva 74 očekivana razinska roka, slijed skupina i numeracije, broj čestica po sastavnici, postojeća poglavlja i jedinstvenost oznaka i veza. Izvedenice sadrže metapodatke i analitičke oznake. Tekst pitanja, odgovori, ključevi i snimke ostaju u službenim paketima.
