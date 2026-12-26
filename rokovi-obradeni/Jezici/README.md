# Povijesni rokovi stranih jezika

Obrada obuhvaća dostupne redovne knjižice francuskoga, njemačkoga, španjolskoga i talijanskoga jezika na višoj i osnovnoj razini. U lokalno arhiviranim izvorima za razdoblje 2010.–2026. pronađeno je **219 razinskih rokova sa sve tri sastavnice**. Popis s točnim godinama i oznakama rokova nalazi se u [Ispiti.csv](Ispiti.csv).

| Plan | Rokovi | Čitanje | Slušanje | Pisanje | Audio datoteke |
| --- | ---: | ---: | ---: | ---: | ---: |
| FRA-A | 28 | 980 | 700 | 28 | 189 |
| FRA-B | 14 | 420 | 280 | 14 | 79 |
| NJEM-A | 36 | 1.440 | 900 | 36 | 254 |
| NJEM-B | 37 | 1.110 | 740 | 37 | 251 |
| SPA-A | 31 | 1.085 | 775 | 31 | 218 |
| SPA-B | 11 | 330 | 220 | 11 | 53 |
| TAL-A | 33 | 1.155 | 825 | 33 | 234 |
| TAL-B | 29 | 870 | 580 | 29 | 198 |
| **Ukupno** | **219** | **7.390** | **5.020** | **219** | **1.476** |

## Čestice i izvori

- [Cestice.csv](Cestice.csv) sadrži 12.629 čestica. Uz česticu su zabilježeni plan, razinski rok, sastavnica, broj, skupina, prepoznati oblik, fizička PDF stranica sa sidrom, izvorni član paketa, SHA-256 i URL NCVVO-a. Za čitanje i slušanje stranica vodi do upute skupine. Za pisanje vodi do upute s rasponom riječi. Na primjer, `TAL-B-2022-II-W1` može se provjeriti u izvornom paketu `TALB22jesen.zip` i stranici navedenoj u retku.
- [Veze.csv](Veze.csv) sadrži po jednu vezu na ishod i poglavlje za svaku česticu. Ishodi su iz važećih kataloga evidentiranih u repozitoriju, a poglavlja iz postojećih planova. Za čitanje se razlikuju umetanje rečenica, dopunjavanje prema kontekstu i ostalo razumijevanje pročitanoga. Pisanje je povezano s kriterijem sadržaja kao početnom točkom. Poveznicu određuje uputa skupine ili sastavnice. Za točno razgraničenje užih ishoda čitanja i slušanja potreban je pojedinačni stručni pregled.
- [Paketi.csv](Paketi.csv) bilježi pregledane pakete s izvornim URL-ovima i stanjem obrade, a [Audio.csv](Audio.csv) bilježi putanje, veličine i SHA-256 članova zvučnih zapisa. U svim izdvojenim rokovima postoji barem jedna audio datoteka. Evidencija zvuka temelji se na članovima paketa. Reprodukcija, pripadnost pojedinoj čestici i vremenske oznake nisu provjereni.

## Razlike među rokovima i ograničenja

U svim izdvojenim rokovima pojavljuje se po jedan zadatak pisanja. FRA-A ima 150–180 riječi, FRA-B 60–80, a NJEM-A 200–250. U opaženim rokovima NJEM-B prelazi sa 60–80 na 80–100 u 2022. I, a SPA-A sa 130–150 na 150–180 u 2022. I. Za SPA-B opaženo je 50–70 riječi do 2017. I i 60–80 od 2023. I. U međurazdoblju nema usporedive knjižice u obrađenom korpusu. TAL-A ima 120–150 riječi do 2016. II, zatim 130–150 do 2021. II i 150–180 od 2022. I. TAL-B ima 50–70 do 2021. I i 60–80 od 2022. I. Točan raspon za svaki rok dostupan je u [Ispiti.csv](Ispiti.csv).

U [Bez-knjizice.csv](Bez-knjizice.csv) evidentirano je 12 razinskih rokova FRA-B i SPA-B za koje ulazni indeks sadržava poveznicu na pragove, a nema paket s knjižicom. [Za-pregled.csv](Za-pregled.csv) navodi 13 dodatnih kandidata bez strojno prepoznate upute. Među njima su skenirani ostali prilozi i listovi za odgovore. Za svaku od tih kombinacija roka i razine sve tri sastavnice potvrđene su zasebnim prepoznatim PDF izvorima. Godine ili razine kojih nema u indeksu ostaju izvan procjene. Izvedenice sadržavaju metapodatke i analitičke veze.

Paket talijanskoga `3d646502a72bed399a02` u ulazu je upisan pod TAL-A za 2022. II. Naziv paketa `TALB22jesen.zip`, oznake `TAL B IK-1` i `TAL B IK-2` te naslovnice potvrđuju TAL-B. U izlazu je klasificiran kao TAL-B za 2022. II uz zabilježeni ulazni plan.

## Ponovljiva obrada

Iz korijena repozitorija pokrenite sljedeće uz lokalnu arhivu `izvori-skripti` i instaliran `pdftotext`.

```sh
python alati/jezici_rokovi.py ../izvori-skripti
python alati/jezici_rokovi_provjera.py
```

Provjera obuhvaća jedinstvenost čestica, vezu čestice s planom i izvorom, pripadnost ishoda i poglavlja planu, broj čestica po sastavnici, evidenciju zvučnih datoteka i razvrstavanje paketa TAL-B za 2022. II.
