# Povijesni rokovi osam izbornih predmeta

Pregled obuhvaća prvi i drugi rok od 2010. do 2026. za sociologiju, kemiju, fiziku, biologiju, informatiku, povijest, geografiju i psihologiju. U lokalnoj arhivi pronađene su hrvatske knjižice za svaki od 272 evidentirana predmetna roka. Razdvojene su starije knjižice čija numeracija počinje iznova ili se nastavlja iz prve knjižice. Rezultat je radna poveznica između izvornoga mjesta pitanja i aktualnoga kataloga, namijenjena predmetnoj recenziji. [Rokovi](Rokovi.csv) · [Knjižice](Knjizice.csv)

| Predmet | Knjižice | Čestice | Ručne pilot-veze | Strojni ishod | Samo poglavlje | Bez prijedloga |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SOC | 34 | 1.594 | 4 | 423 | 147 | 1.020 |
| KEM | 64 | 2.661 | 5 | 1.357 | 60 | 1.239 |
| FIZ | 64 | 1.219 | 5 | 355 | 60 | 799 |
| BIO | 64 | 2.946 | 4 | 372 | 82 | 2.488 |
| INF | 34 | 1.280 | 5 | 99 | 46 | 1.130 |
| POV | 34 | 2.626 | 3 | 282 | 112 | 2.229 |
| GEO | 58 | 2.545 | 4 | 825 | 45 | 1.671 |
| PSI | 34 | 1.592 | 5 | 264 | 44 | 1.279 |
| **Ukupno** | **386** | **16.463** | **35** | **3.977** | **596** | **11.855** |

U osam drugih knjižica Geografije od 2018. do 2021. potvrđeni su brojevi 91 i 92. Prvotno je ograničenje preskakalo tih 16 čestica.

Svih 401 čestica iz pilota za ovih osam predmeta podudara se po identifikatoru, fizičkoj stranici i SHA-256 knjižice. Sadržajno pravilo na 35 ručno povezanih pilot-čestica predložilo je pojedinačan ishod u 11 slučajeva. U pet se podudaralo s ručnim pilotom. Zato strojni prijedlozi služe kao kandidati za predmetni pregled. Obrnuti indeks ima 991 katalošku ili dodatnu stavku. Za 34 postoji ručni uzorak, za 410 samo strojni prijedlozi, a za 547 ovaj izvadak još nema poveznicu.

Pregledom Kemije u [popis je naknadno dodana 31 čestica](../../analiza/Dopune-cestica.csv) koju je strojno izdvajanje preskočilo. Tablica gore opisuje polazni izvadak, a Kemija sada ima 2.692 čestice. Nakon ponovnoga izdvajanja pokreni `python alati/dopuna_cestica.py`.

## Datoteke

- [Čestice](Cestice.csv) navode predmet, godinu, rok, broj otisnut u knjižici, fizičku stranicu PDF-a, naziv knjižice, SHA-256 i službeni paket. Oznaka K1 ili K2 označava zasebnu knjižicu. Decimalna oznaka broji pojedini podzadatak, a redak nadređenog zadatka ne broji se dvaput.
- [Veze](Veze.csv) čuvaju ručne pilot-prijedloge tamo gdje se podudaraju čestica, stranica i otisak izdanja. Ostale veze predstavljaju strojne prijedloge ishoda, strojne prijedloge samo poglavlja ili zapis da nema dovoljno razlikovnoga sadržajnog signala. Pušten je najviše jedan strojni prijedlog po čestici.
- [Ishodi](Ishodi.csv) prikazuju aktualne kataloge i dodatne stavke iz osam predmetnih planova. Obrnuti indeks navodi odvojene brojeve ručnih i strojnih veza te najviše pet primjera. „Bez veze u izvatku” opisuje ovaj postupak. Za recenziju tih područja preostaje pregledati nepovezane čestice i po potrebi pripremiti autorski primjer.
- [Praznine](Praznine.csv) navode eksplicitne prekide u numeraciji ili nepotvrđene sastavnice kad su uočeni. Broj zadataka i broj čestica različite su mjere. Prvi sumira skupine i samostalne zadatke, a drugi broji zasebno numerirane podzadatke.

## Kako su nastale oznake

Postupak kandidata bira iz lokalnog PDF indeksa prema predmetu, nazivu knjižice i naslovnici te izostavlja uočene prijevode i zasebne obrasce. Svaki odabrani PDF provjerava otiskom SHA-256 i brojem stranica. Oznake se čitaju prostornim redoslijedom stranice nakon uvodnih uputa. Tako se razdvajaju ugrađeni listovi za odgovore od istoga niza otisnutog uz pitanja. Kad se vide najmanje dva uzastopna podzadatka bez zasebno čitljive nadređene oznake, izdvajaju se stvarno otisnuti podzadatci. Skenirane oznake na dvjema stranicama knjižice biologije 2016. I. roka potvrđene su lokalnim OCR-om i vezane uz otisak te datoteke. Za njih je u izvatku naveden samo identifikator i izvor.

Strojne veze uspoređuju traženu radnju, tematske pojmove i parove pojmova u izvatku pitanja s opisima ishoda i naslovima poglavlja. Prednost imaju izrazi iz pitanja, s manjim doprinosom ponuđenih odgovora. Ako se dva ishoda podjednako dobro podudaraju, pojedinačna veza ostaje prazna. Zasebni primjeri pokusa i dodatci ostaju vidljivi u indeksu ishoda. Povezivanje svakog pokusa zahtijeva sadržajnu provjeru njegova stvarnog postupka.

Izvadak pohranjuje metapodatke i analitička obrazloženja. Cjelovite zadatke, grafove, karte, ilustracije, programske isječke i rješenja treba otvoriti u službenoj knjižici prije prihvaćanja veze. Usporedba s [pilotom](../../pilot/README.md) provjerava oznake i fizičke stranice modernoga obrasca. Starije formate treba uzorkovati prema predmetu i razdoblju. Dvije inačice istog hrvatskog roka koje se razlikuju u PDF-u mogu zahtijevati dodatni pregled cijele knjižice. Rezultati opisuju obrađeni arhivski izvadak i aktualnu radnu matricu.

## Obnova

Iz korijena repozitorija pokreni sljedeće uz lokalnu arhivu i instaliran PyMuPDF. Druga naredba provjerava izdvojene ID-eve, granice stranica, PDF indeks, službene pakete, katalog, planove i usporedbu s pilotom.

```sh
python alati/izborni_rokovi.py ../izvori-skripti
python alati/izborni_rokovi_provjera.py
```
