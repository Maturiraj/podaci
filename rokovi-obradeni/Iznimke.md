# Odluke o bodovanju i oznake podzadataka

[Odluke i ispravci](Odluke-bodovanje.csv) obuhvaćaju 35 različitih PDF-ova pronađenih pretragom naziva u lokalnoj arhivi. Među njima je i ispravak ključa iz Geografije. Jedna odluka može vrijediti za više čestica. Moguće su dodatne odluke objavljene pod drukčijim imenom, u naknadnoj vijesti ili izvan dostupnih paketa.

Samo kandidati s provjerenim opsegom mogu se razmatrati za povijesnu simulaciju. Za 11 hrvatskih čestica postoje [pojedinačne odluke](../analiza/HRV/pregled/Bodovi.csv). Za četiri dodatne pregledane su i odgovarajuće stranice knjižica. Ostalih 27 prijedloga povezanih po broju treba potvrditi prema zadatku i ključu. Dva dokumenta odnose se na cijelu inačicu ili na uvjete provedbe. Ništa iz ove tablice ne mijenja automatski bodove u aplikaciji.

- U Matematici A 2023. treba prepoznati da se volumen mjeri kubnim jedinicama. Računanje s točnim brojem i pogrešnom jedinicom nije dobar ogledni odgovor.
- U Matematici B 2025. upisani krug ne može imati veću površinu od trokuta. Učenik prije računanja treba provjeriti jesu li podatci međusobno mogući.
- U Politici i gospodarstvu 2023. formulacija netočno pripisuje tijelo Vladi. Potrebno je objasniti institucionalnu odgovornost. Dokument je objavljen odvojeno od knjižice uz istu objavu NCVVO-a.
- U Geografiji 2012. odluka za zadatak 28 vrijedi isključivo za četvrti par. Prva tri para ne nasljeđuju iznimku.

## Kako su pronađeni podzadatci

[Povezivanje](Povezivanje.csv) je dopunski popis. Od 582 skupine potječe 1967 mogućih podzadataka. Broj nije pribrojen ukupnom broju zapisa. U glavnom indeksu njihovi su roditelji već zastupljeni. Numeracija četiriju parova iz navedenog primjera Geografije pregledana je uz izvornu stranicu. Ostale oznake su prijedlozi. Za novu zbirku treba ih provjeriti u kontekstu i pridružiti im ishod svakoga para.

Skripta `python alati/povezivanje.py` koristi tekstni sloj, numeraciju od jedan i slovne oznake na istoj stranici u skupinama Izborni i Dodatni. Zadaci sa slikama, nastavkom na drugoj stranici ili drugom vrstom oznake mogu izostati. Lokalna predmemorija sadržava identifikatore i reference bez prijepisa. Nakon promjene izvora prvo obnovi tu tablicu, zatim pokreni `python alati/obnovi_pregled.py`.

[Zasebne knjižice Hrvatskoga](HRV/Polazni-tekstovi.csv) povezuju oznaku obrasca, razinu, otisak testa i otisak polaznih tekstova za svih dvanaest izdanja iz 2010. i 2011. Izvor potvrđuje naslovnica. Naziv datoteke može sadržavati drukčiji broj knjižice.

## Izvori za provjeru

[Popis mogućih ključeva](Kandidati-kljuceva.csv) povezuje svaku knjižicu s datotekama iz istog paketa. Naziv nije dokaz da je list ispunjen ili da odgovara razini. Pri pregledu potvrdi oznaku obrasca, broj zadatka, stranicu i moguću odluku o bodovanju.

Za BIO 2010-I K2 i FIZ 2013-II K1 zamijenjene su talijanske knjižice hrvatskima. Kod BIO su na skenu provjerene oznake 41.1–56.4, bez prijenosa prijedloga ishoda iz druge inačice. Kod ENG su u oba roka 2017.–2021. na obje razine posljednje skupine čitanja tražile samostalan upis riječi.

[Provjeru snimki](Snimke.csv) obnavlja `python alati/provjeri_snimke.py` uz FFmpeg. Program provjerava otisak pri svakom pokretanju i sprema lokalnu potvrdu uspješnog dekodiranja po otisku. Vrijeme završetka nije trajanje ispita. Provjera ne potvrđuje razumljivost, cjelovitost govora ni ispravnost dodjele pojedinog zapisa.
