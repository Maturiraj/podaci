# Povijesni rokovi sedam dodatnih izbornih predmeta

Pregled je zaseban od [prvog povijesnog izvatka](../Izborni/README.md). Uključuje Logiku, Filozofiju, Politiku i gospodarstvo, Vjeronauk, Etiku, Likovnu umjetnost i Glazbenu umjetnost. Razdoblje obuhvaća prvi i drugi rok od 2010. do 2026. Lokalni indeks sadrži 236 predmetnih rokova. Za Glazbenu umjetnost nedostaju dva zapisa o rokovima, 2013. II. i 2015. II. U još dva evidentirana roka, 2023. I. i 2024. I., u lokalnoj arhivi nema potvrđenih hrvatskih PDF knjižica. [Rokovi](Rokovi.csv) · [Praznine](Praznine.csv)

## Rezultat

| Predmet | Knjižice | Čestice | Strojni ishod | Samo poglavlje | Okvir eseja | Pisani trag slušanja | Bez prijedloga |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LOG | 34 | 1.768 | 778 | 37 | 0 | 0 | 953 |
| FIL | 64 | 906 | 0 | 29 | 34 | 0 | 843 |
| PIG | 34 | 1.940 | 322 | 58 | 0 | 0 | 1.560 |
| VJE | 34 | 1.248 | 408 | 35 | 0 | 0 | 805 |
| ETI | 64 | 914 | 27 | 9 | 34 | 0 | 844 |
| LIU | 64 | 2.220 | 349 | 18 | 10 | 0 | 1.843 |
| GLU | 60 | 1.518 | 38 | 23 | 0 | 900 | 557 |
| **Ukupno** | 354 | 10.514 | 1.922 | 209 | 78 | 900 | 7.405 |

Obrađena su 234 roka s dostupnim knjižicama. Od 494 kataloške ili dodatne stavke za 191 postoje strojni kandidati, a za 303 ovaj izvadak još nema poveznicu. Dodatna skupina nije bila u ručnom pilotu.

## Kako čitati rezultate

- [Čestice](Cestice.csv) navode predmet, godinu, rok, broj, fizičku stranicu PDF-a, naziv knjižice, SHA-256 i službeni paket. Oznaka K1 ili K2 označava zasebnu knjižicu. Decimalna oznaka upućuje na otisnuti podzadatak. Kod novijih objedinjenih knjižica Likovne umjetnosti oznaka A čuva ponovno pokrenutu numeraciju analize likovnoga primjera.
- Oznaka E1 označava zasebnu sastavnicu eseja. To je interna oznaka, jer esej u pregledanim knjižicama nema broj pojedinačne testne čestice. Obrazloženja i numerirane smjernice u sastavnici ne ulaze kao zasebni zadatci. Zbroj zadataka u knjizi može uključivati jednu takvu sastavnicu. Stariji eseji i noviji oblici pisane analize označeni su odvojeno.
- [Veze](Veze.csv) razlikuju strojne prijedloge ishoda, strojne prijedloge samo poglavlja, okvire eseja, pisane tragove slušanja i čestice bez prijedloga. Okvir pisanja veže se s poglavljem za pripremu eseja. Njime se ne potvrđuju pojedinačni kriteriji aktualne rubrike u povijesnom roku. Strojni prijedlozi koriste sadržajne riječi i radnje iz pitanja te zahtijevaju predmetnu potvrdu. [Knjižice](Knjizice.csv) · [Ishodi](Ishodi.csv)
- Za Glazbenu umjetnost korištene su isključivo dostupne lokalne PDF knjižice. Oznaka „Samo pisani trag slušanja” čuva lokaciju pitanja, a ishod i poglavlje ostavlja praznima. Zvučni primjeri nisu dohvaćeni ni obrađeni. Za Likovnu umjetnost strojni signal proizlazi iz teksta pitanja. Povezivanje s konkretnim djelom ili vizualnom analizom traži provjeru reprodukcije.
- Oznaka „Bez veze u izvatku” opisuje dostupne veze u ovoj obradi. Ne utvrđuje je li se ishod pojavio u ispitima. Tablice čuvaju metapodatke i analitička obrazloženja bez formulacija pitanja, priloga i ključeva.

## Obnova

Iz korijena repozitorija pokreni obradu s lokalnom arhivom i instaliranim PyMuPDF-om. Druga naredba provjerava identifikatore, stranice, PDF otiske i veze prema planu i katalogu. Zasebna skupina čuva postojeći izvadak *Izborni*.

```sh
python alati/izborni_rokovi.py ../izvori-skripti --skupina Dodatni
python alati/izborni_rokovi_provjera.py --skupina Dodatni
```

## Numeracija i dodatna provjera izvora

U jedinstvenim knjižicama Filozofije 2025. i 2026. opće upute dolaze tek na stranici 9. Prva četiri zadatka u sva četiri roka preindeksirana su na stranice 10 i 11. Obrasci ocjenjivača na početku knjižice nisu pitanja. Ocjenjivački obrazac za esej služi za provjeru kategorija, a nije zaseban ključ ili cjelovita ljestvica s opisivačima.

U Vjeronauku [168 podzadataka](VJE-podzadatci.csv) pripada skupinama 13–15 iz 14 knjižica od 2010. do 2016. Oznaka iza točke identificira pojedinu vezu. Broj 1.248 iz gornje tablice uključuje 42 skupine. Pri brojanju pojedinačnih zadataka povezivanja umjesto tih 42 skupine uzimaju se 168 veza. Ostale oblike zadataka još treba provjeriti prema raspodjeli bodova. U zadatku 15 na prvom roku 2013. potrebne su i slike simbola. [Provjera](../../alati/povezivanje_podzadatci.py) traži četiri otisnute oznake u knjižici te za ocijenjene veze provjerava izvore i odgovarajuće oznake kataloga.

U Filozofiji [328 podzadataka povezivanja](FIL-podzadatci.csv) pripada 82 skupinama. U oba roka od 2010. do 2016. u prvoj su knjižici to skupine 1–3, od 2017. do 2021. skupine 15 i 16, a od 2022. do 2026. skupine 11 i 12. Provjera zahtijeva redoslijed oznake skupine i četiriju podbrojeva na izvornoj stranici. Broj 906 u pregledu uključuje skupine. Podbrojevi se ne pribrajaju skupinama pri bodovanju. Zasebne prosudbe otvorenih zadataka nalaze se u tablici u nastavku. Za eseje stupac PDF stranica u izvornom popisu upućuje na temu. Za puni raspon ulomaka i smjernica koristiti pojedinačni zapis u [prosudbama](../Prosudbe.csv).

[Pregled eseja](../../analiza/FIL/Eseji.csv) odvaja razrađeno bodovanje drugog roka 2011. od 28 obrazaca bez potpunih opisivača i pet paketa bez priloga za esej (drugi rok 2012. i oba roka 2013. i 2014.). Oznaka Pisanje u pojedinačnim prosudbama potvrđuje pregled upute. Stupac Pisanje bez ljestvice u zbirnoj tablici uključuje i nepotpune obrasce.

[Otvoreni zadatci](../../analiza/FIL/Otvoreni-zadatci.csv) imaju 284 numerirana polja u 102 zadatka i osam zajedničkih odgovora bez zasebno otisnutih podbrojeva. U prvom sadržajnom pregledu 243 veze su potvrđene, 39 je djelomičnih, 8 otvorenih i 2 povijesne iznimke. U slučaju više dopuštenih redoslijeda primjeri u ključu nisu obvezan redoslijed odgovora. Za drugi rok 2015. P5 u prvoj knjižici (str. 6) traži prirodno stanje, dok ključ (str. 1) obrađuje umjetnost. Taj nesklad isključuje uporabu izvornog ključa za automatsko bodovanje tog zadatka do razrješenja.

U Logici [16 skrivenih oznaka](../../analiza/LOG/Izuzeta-polja.csv) iz tekstnog sloja PDF-a nije vidljivo na prikazu četvrte stranice. U svakoj su od tih knjižica vidljive tri tvrdnje prvog zadatka. Oznaka 1.4 u donjem desnom dijelu obrasca izuzeta je iz ukupnog broja, veza i pregleda.

U neovisnoj provjeri 20 knjižica Logike od 2010. do 2019. uspoređeno je 1.031 registriranih oznaka, uključujući 956 podbrojeva. Zadatak 19 ima dva nenumerirana stupca i zajedničku bodovnu skalu. To su dvije sastavnice za provjeru unutar jednog zadatka. U drugom roku 2010. jedina su dva zasebno numerirana dijela 20. zadatka u tom razdoblju. Primjer u uputama iz 2019. nije dodatni zadatak.

[Provjera ponovnog dohvata](../../alati/provjeri_rokove.py) uspoređuje javno dostupne pakete s arhivskim otiscima. Broji se svaki ID paketa jednom. Podudaranje otiska potvrđuje da se sadržaj nije promijenio, ali ne jamči da su prilozi potpuni. Šest nedostupnih poveznica za Logiku odnosi se na pragove iz razdoblja 2010.–2015. U [popisu](../../analiza/LOG/Ponovni-dohvat.csv) su ponovno provjerene i HTTPS adrese.
